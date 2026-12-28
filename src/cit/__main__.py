from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .history import check_history
from .models import Correction
from .store import Ledger, RunBundle


def main() -> int:
    parser = argparse.ArgumentParser(prog="cit")
    commands = parser.add_subparsers(required=True, dest="command")
    collect = commands.add_parser("collect")
    collect.add_argument("--dry-run", action="store_true")
    collect.add_argument("--only", nargs="+")
    collect.add_argument("--run-kind", choices=["scheduled", "manual"], default="manual")
    commands.add_parser("capture-documents").add_argument("--id")
    commands.add_parser("verify")
    commands.add_parser("check-history").add_argument("--before")
    regression = commands.add_parser("regress")
    regression.add_argument("--ledger", type=Path, default=Path("data/ledger"))
    reports = regression.add_mutually_exclusive_group()
    reports.add_argument("--report", type=Path, default=Path("REPORT.md"))
    reports.add_argument("--no-report", action="store_true")
    regression.add_argument("--json", type=Path, default=Path("_site/data/regression.json"))
    correct = commands.add_parser("correct")
    correct.add_argument("--target", required=True)
    correct.add_argument("--action", choices=["void", "replace"], required=True)
    correct.add_argument("--set", action="append", default=[])
    correct.add_argument("--reason", required=True)
    root = Path("data/ledger")
    ledger = Ledger(root)
    commands.add_parser("build-site").add_argument("--out", type=Path, required=True)
    check = commands.add_parser("check-site")
    check.add_argument("--url", required=True)
    check.add_argument("--expect-run", required=True)
    args = parser.parse_args()
    if args.command in ("build-site", "check-site"):
        from .sitebuild import build_site, check_site

        try:
            if args.command == "build-site":
                build_site(ledger, args.out)
            else:
                check_site(args.url, args.expect_run)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        return 0
    if args.command in ("collect", "capture-documents"):
        from .collect import command

        try:
            if args.command == "capture-documents":
                return command(root, capture_docs=True, doc_id=args.id)
            return command(root, dry_run=args.dry_run, only=args.only, run_kind=args.run_kind)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    if args.command == "regress":
        from .registry import load_registry
        from .regression import regress

        try:
            regress(
                Ledger(args.ledger),
                load_registry(Path("config")),
                None if args.no_report else args.report,
                args.json,
            )
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        return 0
    if args.command == "correct":
        try:
            values: dict[str, Any] = {}
            for pair in args.set:
                key, value = pair.split("=", 1)
                if key in ("gpu_count", "term_months"):
                    values[key] = None if value == "null" else int(value)
                else:
                    values[key] = value
            from .registry import load_registry

            ledger = Ledger(root, registry=load_registry(Path("config")))
            now = datetime.now(UTC).replace(microsecond=0)
            row = Correction(
                target_record_id=args.target,
                action=args.action,
                replacement=values or None,
                reason=args.reason,
                created_at=now,
            )
            print(
                ledger.write_run(
                    RunBundle(
                        now.strftime("%Y%m%dT%H%M%SZ"), "correction", now, now, corrections=[row]
                    )
                )
            )
        except (ValueError, OSError, ArithmeticError) as exc:
            parser.error(str(exc))
        return 0
    if args.command == "verify":
        from .registry import load_registry

        ledger = Ledger(root, registry=load_registry(Path("config")))
    problems = (
        ledger.verify()
        if args.command == "verify"
        else check_history(Path.cwd(), str(root), args.before)
    )
    for problem in problems:
        print(problem)
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())
