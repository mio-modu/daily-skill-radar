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


_PROSE_SUFFIX = {".md", ".txt", ".rst"}
_COMMENT_START = re.compile(r"^\s*(#|//|--|\*|<!--)")
_NET_VERB = re.compile(r"\b(requests\.|urllib|httpx|curl\s|wget\s|fetch\(|axios|socket\.)")
_TEMP_TARGET = re.compile(r"(mktemp|\$TMP|\$TMPDIR|/tmp/|\$\{TMP)")
_DEMOTE = {"high": "low", "medium": "low", "low": "low"}


def _triage(category: str, severity: str, line: str, source: str,
            in_code_block: bool = False) -> tuple[str, str]:
    """Cut the noise that makes a scanner stop meaning anything.

    A usage example in a comment, a doc link in prose, and `rm -rf` on a
    temp dir are not the same risk as an exfil call. They are still
    reported, at a lower severity, with the reason recorded.
    """
    note = ""
    # Prompt injection is never demoted. Prose IS the attack surface for a
    # skill: SKILL.md is what the agent reads and obeys.
    if category == "prompt_injection":
        return severity, note
    # A fenced block inside a .md is commands to run, not documentation.
    if not in_code_block and (
            _COMMENT_START.search(line) or Path(source).suffix in _PROSE_SUFFIX):
        return _DEMOTE[severity], "in a comment or prose, not executed code"
    # A bare URL in code is worth a look; a URL a network call actually
    # hands data to is the thing that exfiltrates.
    if category == "network_access" and severity == "high" and not _NET_VERB.search(line):
        return "medium", "URL is hard-coded but no network call on this line"
    # `rm -rf` on a temp dir is the standard cleanup idiom.
    if category == "file_permissions" and severity == "high" and _TEMP_TARGET.search(line):
        return "medium", "target looks like a temp path, not user data"
    return severity, note


def scan_text(text: str, source: str = "<text>") -> dict:
    findings = []
    in_code_block = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("```"):
            in_code_block = not in_code_block
            continue
        for category, severity, pattern, why in _RULES:
            if pattern.search(line):
                level, note = _triage(category, severity, line, source, in_code_block)
                findings.append({
                    "file": source, "line": lineno, "category": category,
                    "severity": level, "why": why,
                    "downgraded": note or None,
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
        "medium": sum(f["severity"] == "medium" for f in findings),
        # Comments, doc links and temp-path cleanup land here. Reported,
        # not counted as risk — a scanner that fires on every clean skill
        # teaches the reader to ignore it, which is worse than no scanner.
        "low": sum(f["severity"] == "low" for f in findings),
        # A clean scan is not "safe" — it only means no tripwire fired.
        "verdict": "review_high_findings_before_install" if high
                   else "no_tripwire_fired_still_read_the_code",
        "gates_to_record": sorted({f["category"] for f in findings}),
    }
