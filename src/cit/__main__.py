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
    commands.add_parser("verify")
    commands.add_parser("check-history").add_argument("--before")
    correct = commands.add_parser("correct")
    correct.add_argument("--target", required=True)
    correct.add_argument("--action", choices=["void", "replace"], required=True)
    correct.add_argument("--set", action="append", default=[])
    correct.add_argument("--reason", required=True)
    root = Path("data/ledger")
    ledger = Ledger(root)
    args = parser.parse_args()
    if args.command == "correct":
        try:
            values: dict[str, Any] = {}
            for pair in args.set:
                key, value = pair.split("=", 1)
                if key in ("gpu_count", "term_months"):
                    values[key] = None if value == "null" else int(value)
                else:
                    values[key] = value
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
