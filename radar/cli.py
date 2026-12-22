"""Command line interface.

  python -m radar.cli init --time 07:55 --tools "Muse,Claude Code"
  python -m radar.cli add --name ... --summary ... --lane watchlist \
      --status under_review --reason "..." --tags video,qa
  python -m radar.cli board
  python -m radar.cli recommend "make shorts QA faster"
  python -m radar.cli learn <id> --core-only
  python -m radar.cli effect <id> --task ... --before ... --after ... \
      --verdict worked --evidence "..."
  python -m radar.cli scan ./candidate-skill   # security tripwires, no execution
  python -m radar.cli dashboard --goal "video qa" --out dashboard.html
"""

from __future__ import annotations

import argparse
import json
import sys

from .dashboard import render_dashboard
from .models import Effect, Lane, SkillRecord, Status, Verdict
from .recommend import recommend
from .security import scan_path
from .store import RadarStore


def _split(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="daily-skill-radar")
    parser.add_argument("--store", default="radar.json", help="path to the JSON store")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="first-run settings: daily time + tools memo")
    init.add_argument("--time", default="07:55")
    init.add_argument("--tools", default="")

    add = sub.add_parser("add", help="record a skill with its judgment reason")
    add.add_argument("--name", required=True)
    add.add_argument("--summary", required=True)
    add.add_argument("--lane", choices=[lane.value for lane in Lane], required=True)
    add.add_argument("--status", choices=[s.value for s in Status], required=True)
    add.add_argument("--reason", required=True, help="why this judgment was made")
    add.add_argument("--source", default="")
    add.add_argument("--tags", default="")
    add.add_argument("--gates", default="", help="comma list of vetting gates passed")
    add.add_argument("--cautions", default="")
    add.add_argument("--first-test", default="")

    sub.add_parser("board", help="status board counts")

    rec = sub.add_parser("recommend", help="recommend vetted skills for a goal")
    rec.add_argument("goal")

    learn = sub.add_parser("learn", help="learn fully or core only")
    learn.add_argument("id")
    learn.add_argument("--core-only", action="store_true")

    effect = sub.add_parser("effect", help="record a before/after learning effect")
    effect.add_argument("id")
    effect.add_argument("--task", required=True)
    effect.add_argument("--before", required=True)
    effect.add_argument("--after", required=True)
    effect.add_argument("--verdict", choices=[v.value for v in Verdict], required=True)
    effect.add_argument("--evidence", default="")
    effect.add_argument("--tools", default="")

    scan = sub.add_parser("scan", help="static security scan of a skill file/folder (never executes it)")
    scan.add_argument("path")

    dash = sub.add_parser("dashboard", help="render the static dashboard")
    dash.add_argument("--out", default="dashboard.html")
    dash.add_argument("--goal", default=None,
                      help="render the AI recommendation section for this goal")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = RadarStore(args.store)
    try:
        if args.command == "init":
            store.configure(args.time, _split(args.tools))
            store.save()
            print(json.dumps(store.settings, ensure_ascii=False))
        elif args.command == "add":
            record = store.add(SkillRecord(
                name=args.name, summary=args.summary, lane=args.lane,
                status=args.status, reason=args.reason, source=args.source,
                tags=_split(args.tags), gates_passed=_split(args.gates),
                cautions=_split(args.cautions), first_test=args.first_test,
            ))
            store.save()
            print(json.dumps(record.to_dict(), ensure_ascii=False))
        elif args.command == "board":
            print(json.dumps(store.status_board(), ensure_ascii=False, indent=2))
        elif args.command == "recommend":
            print(json.dumps(recommend(store, args.goal), ensure_ascii=False, indent=2))
        elif args.command == "learn":
            record = store.learn(args.id, fully=not args.core_only)
            store.save()
            label = "partial" if args.core_only else "full"
            print(f"Today's {label} learning is complete: {record.name}")
        elif args.command == "effect":
            effect = store.add_effect(Effect(
                skill_id=args.id, task=args.task, before=args.before,
                after=args.after, verdict=args.verdict,
                evidence=args.evidence, tools=_split(args.tools),
            ))
            store.save()
            print(json.dumps(effect.to_dict(), ensure_ascii=False))
        elif args.command == "scan":
            result = scan_path(args.path)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 1 if result["high"] else 0
        elif args.command == "dashboard":
            with open(args.out, "w", encoding="utf-8") as fh:
                fh.write(render_dashboard(store, goal=args.goal))
            print(f"wrote {args.out}")
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
