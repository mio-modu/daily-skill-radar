"""JSON store for records, effects, and first-run settings.

Settings hold exactly two answers: what time it runs every day, and which
tools you learn with (a memo, not a connection).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from .models import Effect, Lane, SkillRecord, Status

_TIME_RE = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


class RadarStore:
    def __init__(self, path: str | Path = "radar.json") -> None:
        self.path = Path(path)
        self.records: dict[str, SkillRecord] = {}
        self.effects: list[Effect] = []
        self.settings: dict = {"daily_time": "07:55", "tools": []}
        if self.path.exists():
            self.load()

    # -- persistence -----------------------------------------------------
    def load(self) -> None:
        data = json.loads(self.path.read_text(encoding="utf-8"))
        self.records = {r.id: r for r in map(SkillRecord.from_dict, data.get("records", []))}
        self.effects = list(map(Effect.from_dict, data.get("effects", [])))
        self.settings.update(data.get("settings", {}))

    def save(self) -> None:
        data = {
            "settings": self.settings,
            "records": [r.to_dict() for r in self.records.values()],
            "effects": [e.to_dict() for e in self.effects],
        }
        self.path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    # -- settings --------------------------------------------------------
    def configure(self, daily_time: str, tools: list[str]) -> None:
        if not _TIME_RE.match(daily_time):
            raise ValueError(f"daily_time must be HH:MM, got {daily_time!r}")
        self.settings = {
            "daily_time": daily_time,
            "tools": [t.strip() for t in tools if t.strip()],
        }

    # -- records ---------------------------------------------------------
    def add(self, record: SkillRecord) -> SkillRecord:
        if record.id in self.records:
            raise ValueError(f"duplicate record id: {record.id}")
        if not record.tools:
            record.tools = list(self.settings["tools"])
        self.records[record.id] = record
        return record

    def get(self, record_id: str) -> SkillRecord:
        try:
            return self.records[record_id]
        except KeyError:
            raise KeyError(f"no record with id {record_id!r}") from None

    def learn(self, record_id: str, fully: bool) -> SkillRecord:
        record = self.get(record_id)
        record.learn(fully=fully)
        return record

    def add_effect(self, effect: Effect) -> Effect:
        self.get(effect.skill_id)  # effects must point at a real record
        if not effect.tools:
            effect.tools = list(self.settings["tools"])
        self.effects.append(effect)
        return effect

    # -- status board ----------------------------------------------------
    def status_board(self) -> dict:
        """All five statuses, always — so the counts add up to the total."""
        by_status = {s.value: 0 for s in Status}
        by_lane = {lane.value: 0 for lane in Lane}
        for record in self.records.values():
            by_status[record.status.value] += 1
            by_lane[record.lane.value] += 1
        return {
            "total": len(self.records),
            "by_status": by_status,
            "by_lane": by_lane,
            "effects": len(self.effects),
            "verified_effects": sum(e.verified for e in self.effects),
        }

    def watchlist(self, limit: int = 5) -> list[SkillRecord]:
        """Watchlist (검토 후보): titles first, details on tap."""
        watching = [
            r for r in self.records.values()
            if r.lane is Lane.WATCHLIST and r.status is Status.UNDER_REVIEW
        ]
        return sorted(watching, key=lambda r: r.recorded_on, reverse=True)[:limit]

    watch_list = watchlist  # pre-rename alias
