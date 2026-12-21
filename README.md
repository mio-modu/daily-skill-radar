# Daily Skill Radar

**Don't just find skills. Audit, learn, and measure them.**

Dashboard + AI recommendation + learning effects for AI agent skills — found, vetted, learned, and measured before you trust them. For everyone who uses AI, not only for AI staff.

[한국어 README](README.ko.md)

> 매일 찾아 검사하고 기록하는 AI 스킬 레이더 — 설치 전에 거르는 법

## See it in 30 seconds

Pure Python 3.10+ standard library — no dependencies, nothing to install.

```bash
python -m radar.cli --store examples/radar.example.json board
python -m radar.cli --store examples/radar.example.json recommend "video qa"
python -m radar.cli --store examples/radar.example.json dashboard --out dashboard.html
python -m unittest discover -s tests   # 10 tests
```

The dashboard is one static HTML file: status board at the top
(five statuses that always add up to the total), AI recommendation,
learning records, skills worth watching, and the learning-effects board.
Every card answers "Why this judgment?" — the reason is recorded, not
just the result. Unvetted skills cannot be learned or recommended;
the code enforces it, not just this README.

## Two things, side by side

| Dashboard | AI Recommendation |
|---|---|
| The status board sits at the top: what was found, vetted, learned, or set aside — in four lanes, updated daily. On mobile, the status board and the start of AI recommendation share the first screen. | Describe what you want to do; get matching skills from the vetted records, with fit score, reasons, vetting status, cautions, and a first test. |

Finding skills is easy. Knowing which ones are safe and useful is not. This project records the judgment, not just the list.

## Getting started takes two answers

1. **What time should it run every day?** — once a day, at your chosen time, it finds and vets new skills.
2. **Which tools do you learn with?** — pick the common ones, or type in your own.

The second is not a connect button. It is a memo of the tools you use. Learning itself is simple: give the skill link to your code session and say "learn this", or drop the file into your skill folder. To use it later, just say the skill's name.

## The four lanes

1. **Optimized for me** — actually applied to real work, with results (or "unverified").
2. **Worth sharing** — procedures and gates other people can save and reuse.
3. **Watch list** — rising candidates, not yet vetted. Not vetted = do not install.
4. **Maximum attention** — what the leaderboards and community are watching now, with source and date.

Every record carries a familiar status **and why it was judged that way**. A "How to read these labels" glossary on the dashboard explains the five statuses and four lanes first, and each card answers "Why this judgment?" with that item's actual reason.

- **Fully learned** — the whole skill was studied and applied.
- **Partially learned (core only)** — only the essential principles were taken; it can be upgraded to fully learned later.
- **Under review** — still being checked and judged.
- **On hold** — parked for now, with the condition for revisiting it.
- **Decided not to use** — excluded, with the reason kept on record.

The status board shows all five statuses, so they always add up to the total. Nothing is hidden.

Each recommendation card has two buttons — **Learn fully** and **Learn the core only** — so learning is one tap, and the status board updates immediately. Finishing shows “Today's learning is complete” (or “Today's partial learning is complete” for core-only).

## Screen order

Status board → AI recommendation → learning records → skills worth watching → learning effects. Sections start collapsed, showing only the title and key summary until tapped open. The **Start today's learning** button is visible on the status board without expanding anything. Learning records show the first 8, with the rest behind "Show more", and the always-open "Skills worth watching" section right above the effects board lets you decide full vs. core-only learning on the spot.

## Vetting order (never skipped)

Leaderboard → original source → stars → code inspection → version pinning.

- Install counts are a popularity signal, not proof of safety or quality.
- No installation before code inspection and version (commit) pinning.
- No automatic global installs.
- Search results alone never justify a recommendation.
- Learning is a human decision; the agent presents candidates and evidence.

## How recommendation works

Input: what you want to do. Output: up to 5 matches **from vetted records only** — never invented skills, excluded records never recommended. Each match shows fit score, why it fits, lane, vetting status, cautions, a first test for today, and source. Gaps ("no vetted record covers this yet") are stated honestly.

## Learning effects

Learning is not the finish line. After real work, the effects board records the before/after side by side: what changed, the verdict (it worked / helped a little / did not help / not known yet), and the evidence. Tools used can be multi-selected (for example Muse + Claude Code + another assistant), so effects are credited to the actual combination, not a single tool. Unverified effects are labeled unverified — never dressed up as results.

## Status

Early. Records are accumulating daily; counts and dates in this repository are real numbers only. No revenue or results are promised.

## License

MIT — see [LICENSE](LICENSE).

## Run the code

Pure Python 3.10+ standard library — no dependencies.

```bash
python -m radar.cli init --time 07:55 --tools "Muse,Claude Code"
python -m radar.cli add --name ffmpeg-qa --summary "Probe shorts video" \
  --lane optimized --status partially_learned \
  --reason "core checklist applied to real work" --tags video,qa \
  --gates leaderboard,source,stars,code_inspection,version_pinned
python -m radar.cli board
python -m radar.cli recommend "video qa for shorts"
python -m radar.cli learn ffmpeg-qa --core-only
python -m radar.cli effect ffmpeg-qa --task "shorts QA" \
  --before "manual rewatch" --after "probe report" \
  --verdict worked --evidence "ending-repeat defect caught before upload"
python -m radar.cli dashboard --out dashboard.html
python -m unittest discover -s tests
```

Layout: `radar/models.py` (records, lanes, statuses, effects),
`radar/store.py` (JSON store + status board), `radar/recommend.py`
(vetted-only recommendation), `radar/dashboard.py` (static dashboard),
`radar/cli.py` (command line). Rules are enforced in code: a record
without a judgment reason is rejected, an unvetted skill cannot be
learned or recommended, and an effect verdict needs evidence.
