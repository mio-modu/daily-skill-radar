"""Static dashboard rendering: status board first, then AI recommendation,
learning records, watchlist (검토 후보), and the effects board. Sections
start collapsed; the status board and 'Start today's learning' are visible
without tapping. The recommendation section is real: pass a goal
(``dashboard --goal "..."``) and it renders the same vetted-only
recommendations the CLI returns; without a goal it says so and shows the
command, instead of showing a decorative button.
"""

from __future__ import annotations

import html

from .models import Lane, Status
from .recommend import recommend
from .store import RadarStore

STATUS_LABELS = {
    Status.FULLY_LEARNED: ("Fully learned", "전체 학습 완료"),
    Status.PARTIALLY_LEARNED: ("Partially learned (core only)", "핵심만 학습"),
    Status.UNDER_REVIEW: ("Under review", "검토 중"),
    Status.ON_HOLD: ("On hold", "보류"),
    Status.NOT_USING: ("Decided not to use", "안 쓰기로 함"),
}
LANE_LABELS = {
    Lane.VERIFIED: ("Verified", "적용 기록"),
    Lane.PLAYBOOKS: ("Playbooks", "공유 가치"),
    Lane.WATCHLIST: ("Watchlist", "검토 후보"),
    Lane.TRENDING: ("Trending", "업계 주목"),
}

_CSS = """
body{background:#0d0c0a;color:#f3ead8;font-family:system-ui,sans-serif;margin:0;padding:24px}
h1{font-size:32px;line-height:1.15}.accent{color:#f0a04b}
.board{display:flex;gap:12px;flex-wrap:wrap}.stat{border:1px solid #3a352c;border-radius:12px;padding:12px 16px}
.stat b{font-size:28px;display:block}details{border-top:1px solid #3a352c;padding:12px 0}
summary{cursor:pointer;font-size:18px}.card{border:1px solid #3a352c;border-radius:12px;padding:12px;margin:8px 0}
.why{color:#cbbfa5}.btn{background:#f0a04b;color:#191510;border:0;border-radius:999px;padding:10px 18px;font-weight:700}
"""


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def render_dashboard(store: RadarStore, goal: str | None = None) -> str:
    board = store.status_board()
    stats = "".join(
        f'<div class="stat"><b>{board["by_status"][s.value]}</b>'
        f"{_esc(STATUS_LABELS[s][0])} · {_esc(STATUS_LABELS[s][1])}</div>"
        for s in Status
    )
    glossary = "".join(
        f"<li><b>{_esc(STATUS_LABELS[s][0])}</b> — judged so when the record's "
        f"reason says so; every card answers “Why this judgment?”</li>"
        for s in Status
    )
    def _record_card(r) -> str:
        return (
            f'<div class="card"><b>{_esc(r.name)}</b> '
            f"[{_esc(LANE_LABELS[r.lane][0])} · {_esc(LANE_LABELS[r.lane][1])} · {_esc(STATUS_LABELS[r.status][0])}]"
            f"<p>{_esc(r.summary)}</p>"
            f'<p class="why">Why this judgment? {_esc(r.reason)}</p></div>'
        )

    all_records = list(store.records.values())
    records = "".join(_record_card(r) for r in all_records[:8]) or "<p>No records yet.</p>"
    if len(all_records) > 8:
        rest = "".join(_record_card(r) for r in all_records[8:])
        records += (
            f"<details><summary>Show more · 더 보기 ({len(all_records) - 8})</summary>"
            f"{rest}</details>"
        )
    if goal:
        result = recommend(store, goal)
        cards = []
        for rec in result["recommendations"]:
            cautions = "".join(
                f'<p class="why">Caution · 주의: {_esc(c)}</p>' for c in rec["cautions"]
            )
            cards.append(
                f'<div class="card"><b>{_esc(rec["name"])}</b> fit {rec["score"]}'
                f"<p>{_esc('; '.join(rec['reasons']))}</p>{cautions}"
                f'<p class="why">First test · 첫 테스트: {_esc(rec["first_test"] or "not set")}</p>'
                f'<p class="why">Learn fully: <code>python -m radar.cli learn {_esc(rec["id"])}</code> · '
                f'Learn the core only: <code>python -m radar.cli learn {_esc(rec["id"])} --core-only</code></p></div>'
            )
        recommendation = (
            f'<p>Goal · 하고 싶은 일: “{_esc(goal)}”</p>'
            + ("".join(cards) or f'<p>{_esc(result.get("gap", ""))}</p>')
        )
    else:
        vetted = sum(1 for r in store.records.values() if r.recommendable)
        recommendation = (
            f"<p>No goal yet · 아직 목표가 없습니다. {vetted} vetted record(s) can be "
            "recommended; unvetted skills never are.</p>"
            '<p class="why">Generate this section for a goal: '
            '<code>python -m radar.cli dashboard --goal "video qa for shorts" --out dashboard.html</code></p>'
        )
    watch = "".join(
        f"<li>{_esc(r.name)}</li>" for r in store.watchlist()
    ) or "<li>Nothing on the watchlist. 검토 후보가 없습니다.</li>"
    effects = "".join(
        f'<div class="card"><b>{_esc(e.task)}</b> [{_esc(e.verdict.value)}]'
        f"<p>Before: {_esc(e.before)}<br>After: {_esc(e.after)}</p>"
        f'<p class="why">Evidence: {_esc(e.evidence or "unverified")}</p></div>'
        for e in store.effects
    ) or "<p>No effects recorded yet.</p>"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Daily Skill Radar</title><style>{_CSS}</style></head><body>
<p class="accent">DAILY SKILL RADAR</p>
<h1>Skills, vetted and measured — <span class="accent">{board["total"]}</span> on the board.</h1>
<section><h2>01 Status board</h2><div class="board">{stats}</div>
<p><button class="btn">Start today's learning</button>
Runs daily at {_esc(store.settings["daily_time"])} ·
tools memo: {_esc(", ".join(store.settings["tools"]) or "not set")}</p>
<details><summary>How to read these labels · 표현 읽는 법</summary><ul>{glossary}</ul>
<ul><li><b>Verified · 적용 기록</b> — applied to real work, effects measured.</li>
<li><b>Playbooks · 공유 가치</b> — procedures others can save and reuse.</li>
<li><b>Watchlist · 검토 후보</b> — candidates not yet vetted. Not vetted = do not install.</li>
<li><b>Trending · 업계 주목</b> — what leaderboards and the community watch now; attention is not safety.</li></ul></details>
</section>
<section><h2>02 AI recommendation</h2>{recommendation}</section>
<details><summary>03 Learning records · 학습 기록 ({board["total"]})</summary>{records}</details>
<section><h2>04 Watchlist · 검토 후보</h2><ul>{watch}</ul></section>
<details><summary>05 Learning effects ({board["effects"]}, {board["verified_effects"]} verified)</summary>{effects}</details>
</body></html>
"""
