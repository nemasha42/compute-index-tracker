from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from cit.history import check_history


@pytest.mark.parametrize(
    "case",
    [
        "linear",
        "merge",
        "modify",
        "delete",
        "restore",
        "rename",
        "merge_edit",
        "merge_drops_side",
        "merge_drops_main",
        "shallow",
        "rewrite",
    ],
)
def test_history(tmp_path: Path, case: str) -> None:
    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=tmp_path, check=True, capture_output=True, text=True
        ).stdout.strip()

    git("init", "-b", "main")
    git("config", "user.name", "Ledger tests")
    git("config", "user.email", "ledger@gpu.test")
    folder = tmp_path / "data/ledger"
    folder.mkdir(parents=True)
    path = folder / "first"
    path.write_text("original")

    def commit(message: str) -> None:
        git("add", "data")
        git("commit", "-m", message)

    commit("first")
    before = git("rev-parse", "HEAD")
    if case.startswith("merge"):
        git("checkout", "-b", "side")
        (folder / "side").touch()
        commit("side")
        git("checkout", "main")
    (folder / "second").touch()
    commit("second")
    if case.startswith("merge"):
        # A setting that changes what `git log -m` reports must not change the check.
        git("config", "log.diffMerges", "first-parent")
        git("merge", "--no-commit", "side")
        if case == "merge_edit":
            path.write_text("edited")
        elif case == "merge_drops_side":
            git("rm", "-f", "data/ledger/side")
        elif case == "merge_drops_main":
            git("rm", "-f", "data/ledger/second")
        commit("merge")
    elif case == "shallow":
        clone = tmp_path / "clone"
        git("clone", "--depth=1", tmp_path.as_uri(), str(clone))
        assert check_history(clone, "data/ledger", None)
        return
    elif case == "rewrite":
        before = git("rev-parse", "HEAD")
        git("reset", "--hard", "HEAD^")
    elif case != "linear":
        if case == "delete":
            path.unlink()
        elif case == "rename":
            path.rename(folder / "renamed")
        else:
            path.write_text("edited")
        commit(case)
        if case == "restore":
            path.write_text("original")
            commit("restore")
    assert bool(check_history(tmp_path, "data/ledger", before)) == (case not in ("linear", "merge"))
