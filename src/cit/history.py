from __future__ import annotations

import subprocess
from pathlib import Path

from .store import Violation


def check_history(repo: Path, ledger_path: str, before: str | None) -> list[Violation]:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=repo, capture_output=True, text=True, check=True
        ).stdout.strip()

    errors = []
    try:
        if git("rev-parse", "--is-shallow-repository") == "true":
            return [Violation(ledger_path, "shallow repository")]
        for command in (
            (
                "log",
                # Not "-m": that follows log.diffMerges, which can hide one parent's side.
                "--diff-merges=separate",
                "--no-renames",
                "--diff-filter=MDT",
                "--name-status",
                "--format=%H",
            ),
            ("diff", "--no-renames", "--diff-filter=MDT", "--name-status", "HEAD"),
        ):
            if output := git(*command, "--", ledger_path):
                errors.append(Violation(ledger_path, output))
        if before and before.strip("0"):
            git("merge-base", "--is-ancestor", before, "HEAD")
    except subprocess.CalledProcessError as exc:
        errors.append(
            Violation(ledger_path, f"{exc.cmd}: {exc.stderr or 'previous tip is not an ancestor'}")
        )
    return errors
