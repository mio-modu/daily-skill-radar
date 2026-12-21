---
name: daily-skill-radar
description: Find AI agent skills daily, vet them (leaderboard, source, stars, code inspection, version pinning), record them in four lanes on a dashboard with familiar learning states (fully learned / partially learned core-only / under review / on hold / decided not to use) and a stated reason for every judgment, recommend vetted skills for a stated goal, and record before/after learning effects from real work. Never install before inspection; never recommend from search results alone.
---

# Daily Skill Radar

1. Find candidates (leaderboards, community attention).
2. Vet in order: leaderboard → original source → stars → code inspection → version pinning. During code inspection run `python -m radar.cli scan <path>` and record the security gates: network_access, file_permissions, secrets_access, dependencies_license, prompt_injection, and optionally external_scanner (a free scanner such as SkillSpector or VirusTotal skill scan — supplement only). A clean scan is not proof of safety.
3. Classify into four lanes: Verified (적용 기록) / Playbooks (공유 가치) / Watchlist (검토 후보) / Trending (업계 주목).
4. Record with a familiar status (fully learned / partially learned core-only / under review / on hold / decided not to use) and always state why that judgment was made; the dashboard shows all five statuses so counts add up to the total, with a glossary of the judgment criteria. Real numbers with dates and sources; unknown = unverified.
5. Recommend only from vetted records; state gaps honestly. Each recommendation offers two learning choices: learn fully, or learn the core only (upgradeable later).
6. After real work, record the learning effect: before/after, verdict (it worked / helped a little / did not help / not known yet), evidence, and the tools used (multi-select).
7. Learning is a human decision. No automatic global installs.
8. Daily discovery runs through the agent's scheduler (or cron) at the user's chosen time; the CLI itself has no daemon. Say so plainly — never present a memo as a live connection.
