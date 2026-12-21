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
python -m unittest discover -s tests   # 19 tests
```

The dashboard is one static HTML file: status board at the top
(five statuses that always add up to the total), AI recommendation,
learning records, the watchlist (검토 후보), and the learning-effects board.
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

1. **Verified · 적용 기록** — actually applied to real work, effects measured (or "unverified").
2. **Playbooks · 공유 가치** — procedures and gates other people can save and reuse.
3. **Watchlist · 검토 후보** — rising candidates, not yet vetted. Not vetted = do not install.
4. **Trending · 업계 주목** — what the leaderboards and community are watching now, with source and date. Attention is not safety.

Every record carries a familiar status **and why it was judged that way**. A "How to read these labels" glossary on the dashboard explains the five statuses and four lanes first, and each card answers "Why this judgment?" with that item's actual reason.

- **Fully learned** — the whole skill was studied and applied.
- **Partially learned (core only)** — only the essential principles were taken; it can be upgraded to fully learned later.
- **Under review** — still being checked and judged.
- **On hold** — parked for now, with the condition for revisiting it.
- **Decided not to use** — excluded, with the reason kept on record.

The status board shows all five statuses, so they always add up to the total. Nothing is hidden.

Each recommendation card has two buttons — **Learn fully** and **Learn the core only** — so learning is one tap, and the status board updates immediately. Finishing shows “Today's learning is complete” (or “Today's partial learning is complete” for core-only).

## Screen order

Status board → AI recommendation → learning records → watchlist → learning effects. Sections start collapsed, showing only the title and key summary until tapped open. The **Start today's learning** button is visible on the status board without expanding anything. Learning records show the first 8, with the rest behind "Show more", and the always-open "Watchlist · 검토 후보" section right above the effects board lets you decide full vs. core-only learning on the spot.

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

## What "daily" actually means (honest automation)

The public code is a local CLI + static dashboard. It does **not** run a
background daemon by itself. The daily discovery is done by your agent's
scheduler (for example a Muse/Claude Code scheduled job, or cron) at
the time you set: it searches candidates, vets them in order, and records
judgments through this CLI. The dashboard is regenerated from those
records. If no scheduler is set, nothing runs daily — that is stated
plainly so nobody mistakes a memo for a connection.

## Security checks, deeper than stars

Code inspection records six security gates per skill:
`network_access` (where it calls out), `file_permissions` (what it can
read/write/delete), `secrets_access` (env vars, keys, personal data),
`dependencies_license` (pinned deps, compatible license),
`prompt_injection` (text that tries to steer the agent or hide actions),
and optionally `external_scanner` — a free scanner such as SkillSpector
or VirusTotal skill scan, as a supplement, never a substitute for
reading the code. Missing checks are printed on every recommendation
card, not hidden.

```bash
python -m radar.cli scan ./candidate-skill   # tripwires only, never executes it
```

A clean scan means "no tripwire fired", not "safe". High findings must
be reviewed before install.

Findings are triaged by severity, because a scanner that fires on every
clean skill teaches you to ignore it. A usage example in a comment, a doc
link in prose, and `rm -rf` on a temp directory are reported as `low`
with the reason they were downgraded. A URL a network call actually hands
data to, and prompt injection anywhere — prose included, since `SKILL.md`
is what the agent reads and obeys — stay `high`. Measured against this
repo's own skills: 0 high findings on clean skills, 6 on a planted
malicious sample. `scan` exits 1 when anything is high, so it can gate an
install script.

## Findability

Suggested GitHub description: "Don't just find AI agent skills. Audit,
learn, and measure them — vetted records, judgment reasons, before/after
effects." Suggested topics: `ai-agents`, `agent-skills`, `claude-code`,
`skill-vetting`, `security`, `dashboard`, `python`. If it helps you,
a star and honest feedback after actually using it mean more than a
star on sight.

## Status

Early. Records are accumulating daily; counts and dates in this repository are real numbers only. No revenue or results are promised.

## License

MIT — see [LICENSE](LICENSE).

## Run the code

Pure Python 3.10+ standard library — no dependencies.

```bash
python -m radar.cli init --time 07:55 --tools "Muse,Claude Code"
python -m radar.cli add --name ffmpeg-qa --summary "Probe shorts video" \
  --lane verified --status partially_learned \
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
`radar/cli.py` (command line), `radar/security.py` (static security scan). Rules are enforced in code: a record
without a judgment reason is rejected, an unvetted skill cannot be
learned or recommended, and an effect verdict needs evidence.
