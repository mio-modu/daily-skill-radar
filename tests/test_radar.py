import json
import tempfile
import unittest
from pathlib import Path

from radar import Effect, RadarStore, SkillRecord, recommend
from radar.cli import main
from radar.dashboard import render_dashboard

GATES = ["leaderboard", "source", "stars", "code_inspection", "version_pinned"]


def make_store(tmp: str) -> RadarStore:
    store = RadarStore(Path(tmp) / "radar.json")
    store.configure("07:55", ["Muse", "Claude Code"])
    store.add(SkillRecord(
        name="ffmpeg-qa", summary="Probe and check shorts video endings",
        lane="optimized", status="partially_learned",
        reason="Core checklist applied; full automation not yet",
        tags=["video", "qa", "shorts"], gates_passed=GATES,
        first_test="Run the checklist on one finished short",
    ))
    store.add(SkillRecord(
        name="shiny-new-skill", summary="Trending video skill, not inspected",
        lane="watch", status="under_review",
        reason="Leaderboard only; code not inspected yet",
        tags=["video"], gates_passed=["leaderboard", "stars"],
    ))
    store.add(SkillRecord(
        name="rejected-skill", summary="Video tool that failed inspection",
        lane="watch", status="not_using",
        reason="Code inspection found unsafe install script",
        tags=["video"], gates_passed=GATES,
    ))
    return store


class RadarTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = make_store(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_board_counts_add_up(self):
        board = self.store.status_board()
        self.assertEqual(board["total"], 3)
        self.assertEqual(sum(board["by_status"].values()), 3)
        self.assertEqual(len(board["by_status"]), 5)

    def test_reason_is_required(self):
        with self.assertRaises(ValueError):
            SkillRecord(name="x", summary="y", lane="watch",
                        status="under_review", reason="  ")

    def test_unvetted_cannot_be_learned_or_recommended(self):
        with self.assertRaises(ValueError):
            self.store.learn("shiny-new-skill", fully=True)
        result = recommend(self.store, "video qa for shorts")
        ids = [r["id"] for r in result["recommendations"]]
        self.assertEqual(ids, ["ffmpeg-qa"])  # unvetted + rejected excluded
        self.assertGreater(result["recommendations"][0]["score"], 0)

    def test_gap_is_stated_honestly(self):
        result = recommend(self.store, "underwater basket weaving")
        self.assertEqual(result["recommendations"], [])
        self.assertIn("gap", result)

    def test_learn_core_then_full(self):
        self.store.learn("ffmpeg-qa", fully=False)
        self.assertEqual(self.store.get("ffmpeg-qa").status.value, "partially_learned")
        self.store.learn("ffmpeg-qa", fully=True)
        self.assertEqual(self.store.get("ffmpeg-qa").status.value, "fully_learned")

    def test_effect_needs_evidence(self):
        with self.assertRaises(ValueError):
            Effect(skill_id="ffmpeg-qa", task="t", before="b", after="a",
                   verdict="worked")
        effect = self.store.add_effect(Effect(
            skill_id="ffmpeg-qa", task="shorts QA", before="manual rewatch",
            after="probe report", verdict="worked",
            evidence="ending-repeat defect caught before upload",
        ))
        self.assertTrue(effect.verified)
        self.assertEqual(effect.tools, ["Muse", "Claude Code"])

    def test_round_trip_and_dashboard(self):
        self.store.save()
        loaded = RadarStore(Path(self.tmp.name) / "radar.json")
        self.assertEqual(loaded.status_board()["total"], 3)
        page = render_dashboard(loaded)
        self.assertIn("Start today's learning", page)
        self.assertIn("Why this judgment?", page)
        self.assertIn("ffmpeg-qa", page)

    def test_korean_name_keeps_hangul_id(self):
        record = SkillRecord(
            name="썸네일 먼저", summary="유튜브 썸네일", lane="watch",
            status="under_review", reason="한국어 이름도 등록돼야 한다",
        )
        self.assertEqual(record.id, "썸네일-먼저")
        numbered = SkillRecord(
            name="유튜브 세팅 10가지", summary="세팅", lane="watch",
            status="under_review", reason="숫자만 남으면 안 된다",
        )
        self.assertEqual(numbered.id, "유튜브-세팅-10가지")

    def test_korean_particle_goal_matches(self):
        self.store.add(SkillRecord(
            name="직원 핸드오프", summary="직원에게 일을 넘기는 절차",
            lane="optimized", status="partially_learned",
            reason="실제 업무에 적용", tags=["직원"], gates_passed=GATES,
        ))
        for goal in ("직원", "직원에게 넘기기", "직원에게 일 넘기고 싶어"):
            ids = [r["id"] for r in recommend(self.store, goal)["recommendations"]]
            self.assertIn("직원-핸드오프", ids, goal)

    def test_cli_end_to_end(self):
        store_path = str(Path(self.tmp.name) / "cli.json")
        self.assertEqual(main(["--store", store_path, "init",
                               "--time", "08:00", "--tools", "Muse"]), 0)
        self.assertEqual(main([
            "--store", store_path, "add", "--name", "demo-skill",
            "--summary", "Demo", "--lane", "watch", "--status", "under_review",
            "--reason", "checking", "--gates", ",".join(GATES),
            "--tags", "demo",
        ]), 0)
        self.assertEqual(main(["--store", store_path, "learn", "demo-skill",
                               "--core-only"]), 0)
        data = json.loads(Path(store_path).read_text(encoding="utf-8"))
        self.assertEqual(data["records"][0]["status"], "partially_learned")
        self.assertEqual(main(["--store", store_path, "board"]), 0)


if __name__ == "__main__":
    unittest.main()
