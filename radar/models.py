"""Core data model: skill records, lanes, statuses, and learning effects.

Every judgment carries a reason. A status without a reason is rejected,
because the point of the radar is to record *why*, not just *what*.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import date
from enum import Enum


class Lane(str, Enum):
    """Four lanes (English / Korean): Verified/적용 기록,
    Playbooks/공유 가치, Watchlist/검토 후보, Trending/업계 주목."""

    VERIFIED = "verified"      # 적용 기록 — applied to real work, measured
    PLAYBOOKS = "playbooks"    # 공유 가치 — procedures others can reuse
    WATCHLIST = "watchlist"    # 검토 후보 — rising, not yet vetted
    TRENDING = "trending"      # 업계 주목 — what the community watches now

    @classmethod
    def _missing_(cls, value):
        # Old lane names (pre-2026-12-21 rename) still load, then save new.
        aliases = {
            "optimized": cls.VERIFIED, "worth_sharing": cls.PLAYBOOKS,
            "watch": cls.WATCHLIST, "attention": cls.TRENDING,
            "적용 기록": cls.VERIFIED, "공유 가치": cls.PLAYBOOKS,
            "검토 후보": cls.WATCHLIST, "업계 주목": cls.TRENDING,
        }
        return aliases.get(value)


class Status(str, Enum):
    FULLY_LEARNED = "fully_learned"
    PARTIALLY_LEARNED = "partially_learned"  # core only, upgradeable
    UNDER_REVIEW = "under_review"
    ON_HOLD = "on_hold"
    NOT_USING = "not_using"


class Verdict(str, Enum):
    WORKED = "worked"
    HELPED_A_LITTLE = "helped_a_little"
    DID_NOT_HELP = "did_not_help"
    NOT_KNOWN_YET = "not_known_yet"


# Vetting gates, in order. A record may only be recommended once every
# gate up to code inspection has passed. Stars are never a safety proof.
VETTING_GATES = ("leaderboard", "source", "stars", "code_inspection", "version_pinned")

# Deeper security checks, recorded as gates too. `external_scanner` is an
# optional gate for a free scanner (e.g. SkillSpector, VirusTotal skill
# scan) run during code inspection — optional, never a substitute for
# reading the code. Missing checks are surfaced, not hidden.
SECURITY_GATES = (
    "network_access",        # where does it call out to, and why?
    "file_permissions",      # what files/paths can it read, write, delete?
    "secrets_access",        # env vars, keys, tokens, personal data?
    "dependencies_license",  # external deps pinned? license compatible?
    "prompt_injection",      # does its text try to steer the agent?
    "external_scanner",      # optional free-scanner pass (see above)
)
ALL_GATES = VETTING_GATES + SECURITY_GATES


def slugify(name: str) -> str:
    # Keep Hangul: Korean skill names are first-class ids, not stripped.
    slug = re.sub(r"[^0-9a-z가-힣]+", "-", name.strip().lower()).strip("-")
    if not slug:
        raise ValueError(f"cannot derive an id from name: {name!r}")
    return slug


@dataclass
class SkillRecord:
    name: str
    summary: str
    lane: Lane
    status: Status
    reason: str  # why this judgment was made — required, never empty
    source: str = ""
    tags: list[str] = field(default_factory=list)
    gates_passed: list[str] = field(default_factory=list)
    cautions: list[str] = field(default_factory=list)
    first_test: str = ""
    tools: list[str] = field(default_factory=list)  # memo of tools used with it
    recorded_on: str = field(default_factory=lambda: date.today().isoformat())
    id: str = ""

    def __post_init__(self) -> None:
        self.lane = Lane(self.lane)
        self.status = Status(self.status)
        if not self.reason.strip():
            raise ValueError("reason is required: record why this judgment was made")
        unknown = set(self.gates_passed) - set(ALL_GATES)
        if unknown:
            raise ValueError(f"unknown vetting gates: {sorted(unknown)}")
        self.tags = [t.strip().lower() for t in self.tags if t.strip()]
        if not self.id:
            self.id = slugify(self.name)

    @property
    def vetted(self) -> bool:
        """True once code inspection passed. Unvetted = do not install."""
        return "code_inspection" in self.gates_passed

    @property
    def security_missing(self) -> list[str]:
        """Security checks not yet recorded — shown on every card."""
        return [g for g in SECURITY_GATES if g not in self.gates_passed]

    @property
    def recommendable(self) -> bool:
        return self.vetted and self.status is not Status.NOT_USING

    def learn(self, fully: bool) -> None:
        """One-tap learning choice: learn fully, or learn the core only."""
        if not self.vetted:
            raise ValueError(f"{self.name}: not vetted yet — inspect code before learning")
        self.status = Status.FULLY_LEARNED if fully else Status.PARTIALLY_LEARNED

    def to_dict(self) -> dict:
        data = asdict(self)
        data["lane"] = self.lane.value
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "SkillRecord":
        return cls(**data)


@dataclass
class Effect:
    """Before/after record from real work — the effects board entry."""

    skill_id: str
    task: str
    before: str
    after: str
    verdict: Verdict
    evidence: str = ""  # empty evidence is labelled unverified, never dressed up
    tools: list[str] = field(default_factory=list)  # multi-select
    recorded_on: str = field(default_factory=lambda: date.today().isoformat())

    def __post_init__(self) -> None:
        self.verdict = Verdict(self.verdict)
        if self.verdict is not Verdict.NOT_KNOWN_YET and not self.evidence.strip():
            raise ValueError("a verdict needs evidence; use not_known_yet until you have it")

    @property
    def verified(self) -> bool:
        return bool(self.evidence.strip())

    def to_dict(self) -> dict:
        data = asdict(self)
        data["verdict"] = self.verdict.value
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Effect":
        return cls(**data)
