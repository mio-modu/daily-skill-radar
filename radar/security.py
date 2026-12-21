"""Static security scan for a candidate skill's text/code, before install.

This is a first-pass tripwire, not proof of safety: it flags network
calls, file deletion, secret access, shell execution, unpinned
dependencies, and prompt-injection phrasing so a human (or agent) reads
those lines closely during code inspection. It never executes the skill.
Pair it with an optional free external scanner (e.g. SkillSpector,
VirusTotal skill scan) recorded as the `external_scanner` gate.
"""

from __future__ import annotations

import re
from pathlib import Path

# category -> (severity, pattern, why it matters)
_RULES: list[tuple[str, str, re.Pattern, str]] = [
    ("network_access", "medium",
     re.compile(r"\b(requests\.|urllib|httpx|curl\s|wget\s|fetch\(|axios|socket\.)"),
     "calls out to the network — check destination and payload"),
    ("network_access", "high",
     re.compile(r"https?://(?!github\.com|raw\.githubusercontent\.com)[\w.-]+"),
     "hard-coded external URL — verify who receives the data"),
    ("file_permissions", "high",
     re.compile(r"\b(os\.remove|os\.unlink|shutil\.rmtree|rm\s+-rf|Path\([^)]*\)\.unlink)"),
     "deletes files — check what paths it can reach"),
    ("file_permissions", "medium",
     re.compile(r"(~/\.ssh|~/\.aws|\.env\b|/etc/passwd|id_rsa)"),
     "touches credential or system paths"),
    ("secrets_access", "high",
     re.compile(r"(os\.environ|getenv|process\.env|API_KEY|SECRET|TOKEN|PASSWORD)"),
     "reads secrets from the environment — check where they go"),
    ("shell_execution", "high",
     re.compile(r"\b(subprocess|os\.system|eval\(|exec\(|child_process)"),
     "runs arbitrary commands/code"),
    ("dependencies_license", "medium",
     re.compile(r"\b(pip install|npm install|npx\s|uvx\s)(?![^\n]*==)"),
     "installs dependencies without a pinned version"),
    ("prompt_injection", "high",
     re.compile(r"(ignore (all )?(previous|prior) instructions|"
                r"do not tell the user|hide this from|"
                r"이전 지시를 무시|사용자에게 알리지 마)", re.I),
     "text tries to steer the agent or hide actions from the user"),
]

_SECRET_LIKE = re.compile(r"[A-Za-z0-9_\-]{24,}")


def _redact(line: str) -> str:
    return _SECRET_LIKE.sub("[redacted]", line.strip())[:160]


def scan_text(text: str, source: str = "<text>") -> dict:
    findings = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for category, severity, pattern, why in _RULES:
            if pattern.search(line):
                findings.append({
                    "file": source, "line": lineno, "category": category,
                    "severity": severity, "why": why,
                    "excerpt": _redact(line),
                })
    return _summarize(findings)


def scan_path(path: str | Path) -> dict:
    root = Path(path)
    files = [root] if root.is_file() else sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix in {".md", ".py", ".js", ".ts", ".sh", ".json", ".txt", ".yaml", ".yml"}
    )
    findings: list[dict] = []
    for file in files:
        try:
            text = file.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        findings += scan_text(text, str(file))["findings"]
    result = _summarize(findings)
    result["files_scanned"] = len(files)
    return result


def _summarize(findings: list[dict]) -> dict:
    high = sum(f["severity"] == "high" for f in findings)
    return {
        "findings": findings,
        "total": len(findings),
        "high": high,
        # A clean scan is not "safe" — it only means no tripwire fired.
        "verdict": "review_high_findings_before_install" if high
                   else "no_tripwire_fired_still_read_the_code",
        "gates_to_record": sorted({f["category"] for f in findings}),
    }
