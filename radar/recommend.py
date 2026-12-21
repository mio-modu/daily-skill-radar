"""Recommendation from vetted records only.

Input: what you want to do. Output: up to 5 matches with fit score,
reasons, vetting status, cautions, and a first test. Skills are never
invented, excluded records are never recommended, and gaps are stated
honestly instead of filled with guesses.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .models import SkillRecord, Status
from .store import RadarStore

_TOKEN_RE = re.compile(r"[a-z0-9]+|[가-힣]+")
_STOP = {"the", "a", "an", "to", "for", "and", "with", "i", "want", "하고", "싶어", "싶다"}


def _tokens(text: str) -> set[str]:
    return {t for t in _TOKEN_RE.findall(text.lower()) if t not in _STOP and len(t) > 1}


@dataclass
class Recommendation:
    record: SkillRecord
    score: int  # 0-100 fit
    reasons: list[str]

    def to_dict(self) -> dict:
        return {
            "id": self.record.id,
            "name": self.record.name,
            "score": self.score,
            "reasons": self.reasons,
            "lane": self.record.lane.value,
            "status": self.record.status.value,
            "cautions": self.record.cautions,
            "first_test": self.record.first_test,
            "source": self.record.source,
            "learn_choices": ["fully", "core_only"],
        }


def _score(goal_tokens: set[str], record: SkillRecord) -> tuple[int, list[str]]:
    reasons: list[str] = []
    score = 0
    tag_hits = goal_tokens & set(record.tags)
    if tag_hits:
        score += min(60, 30 * len(tag_hits))
        reasons.append(f"tags match: {', '.join(sorted(tag_hits))}")
    text_hits = goal_tokens & _tokens(f"{record.name} {record.summary}")
    if text_hits:
        score += min(30, 10 * len(text_hits))
        reasons.append(f"summary mentions: {', '.join(sorted(text_hits))}")
    if score == 0:
        return 0, []  # status bonus alone never makes a recommendation
    if record.status is Status.FULLY_LEARNED:
        score += 10
        reasons.append("already fully learned and applied")
    elif record.status is Status.PARTIALLY_LEARNED:
        score += 5
        reasons.append("core already learned; can upgrade to full")
    return min(score, 100), reasons


def recommend(store: RadarStore, goal: str, limit: int = 5) -> dict:
    goal_tokens = _tokens(goal)
    scored = []
    for record in store.records.values():
        if not record.recommendable:
            continue  # unvetted or decided-not-to-use: never recommended
        score, reasons = _score(goal_tokens, record)
        if score > 0:
            scored.append(Recommendation(record, score, reasons))
    scored.sort(key=lambda r: (-r.score, r.record.name))
    top = scored[:limit]
    result = {"goal": goal, "recommendations": [r.to_dict() for r in top]}
    if not top:
        result["gap"] = "no vetted record covers this yet — vet a candidate first"
    return result
