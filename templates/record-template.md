# Record template

Copy the shape from `examples/radar.example.json`. Every record needs a `reason` — why this judgment was made. Unvetted (no `code_inspection` gate) means do not install and never recommended.

Lanes: `verified` (적용 기록) / `playbooks` (공유 가치) / `watchlist` (검토 후보) / `trending` (업계 주목).
Security gates to record after checking: `network_access`, `file_permissions`, `secrets_access`, `dependencies_license`, `prompt_injection`, and optionally `external_scanner` (a free scanner such as SkillSpector or VirusTotal skill scan — a supplement, never a substitute for reading the code). Run `python -m radar.cli scan <path>` first; it flags tripwires without executing anything.
