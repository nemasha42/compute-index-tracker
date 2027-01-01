"""Polite HTTP with robots.txt, pacing, retries, and raw-file storage."""

from __future__ import annotations

import logging
import os
import subprocess
import time
import urllib.robotparser
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

import httpx

log = logging.getLogger(__name__)

USER_AGENT = "price-history-research/1.0"
RETRY_STATUS = frozenset({429, 500, 502, 503, 529})
ATTEMPTS = 3
PACE_SECONDS = 1.0


class FetchError(RuntimeError):
    """A request failed for good."""


class RobotsDisallowed(FetchError):
    """robots.txt does not allow this URL."""


def utc_stamp(epoch: float | None = None) -> str:
    moment = datetime.now(UTC) if epoch is None else datetime.fromtimestamp(epoch, UTC)
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


class Fetcher:
    def __init__(self, client: httpx.Client | None = None, pace: float = PACE_SECONDS,
                 backoff: float = 1.0) -> None:
        self.client = client or httpx.Client(
            headers={"User-Agent": USER_AGENT}, follow_redirects=True, timeout=120.0)
        self.pace = pace
        self.backoff = backoff
        self._last: dict[str, float] = {}
        self._robots: dict[str, urllib.robotparser.RobotFileParser] = {}

    def _wait(self, host: str) -> None:
        delay = self._last.get(host, 0.0) + self.pace - time.monotonic()
        if delay > 0:
            time.sleep(delay)
        self._last[host] = time.monotonic()

    def get(self, url: str, check_robots: bool = True) -> bytes:
        return self.request(url, check_robots).content

    def request(self, url: str, check_robots: bool = True) -> httpx.Response:
        """A successful response, after pacing and retries."""
        if check_robots and not self.allowed(url):
            raise RobotsDisallowed(url)
        host = urlsplit(url).netloc
        problem = ""
        for attempt in range(ATTEMPTS):
            self._wait(host)
            try:
                response = self.client.get(url)
            except httpx.TransportError as error:
                problem = f"{type(error).__name__}: {error}"
            else:
                if response.status_code == 200:
                    return response
                problem = f"HTTP {response.status_code}"
                if response.status_code not in RETRY_STATUS:
                    break
            if attempt + 1 < ATTEMPTS:
                log.warning("retrying %s after %s", url, problem)
                time.sleep(self.backoff * 2**attempt)
        raise FetchError(f"{url}: {problem}")

    def allowed(self, url: str) -> bool:
        parts = urlsplit(url)
        base = f"{parts.scheme}://{parts.netloc}"
        parser = self._robots.get(base)
        if parser is None:
            parser = urllib.robotparser.RobotFileParser()
            try:
                body = self.get(f"{base}/robots.txt", check_robots=False)
                text = body.decode("utf-8", "replace")
                parser.parse([] if text.lstrip().startswith("<") else text.splitlines())
            except FetchError as error:
                # A missing robots.txt means no restriction; say what happened.
                log.info("no robots.txt for %s (%s)", base, error)
                parser.parse([])
            self._robots[base] = parser
        return parser.can_fetch(USER_AGENT, url)

    def save(self, url: str, path: Path, refresh: bool = False) -> tuple[Path, str]:
        """Download url to path unless already held. Returns the path and retrieval time."""
        if refresh or not path.exists():
            body = self.get(url)
            path.parent.mkdir(parents=True, exist_ok=True)
            partial = path.with_name(path.name + ".part")
            partial.write_bytes(body)
            partial.replace(path)
            with (path.parent / "_urls.tsv").open("a") as handle:
                handle.write(f"{path.name}\t{url}\t{utc_stamp()}\n")
        return path, utc_stamp(path.stat().st_mtime)


class GitRepo:
    """A third-party clone that is only ever read with `git show`; its code never runs."""

    def __init__(self, url: str, path: Path) -> None:
        self.url = url
        self.path = path

    def _git(self, *args: str) -> str:
        command = ["git", "-C", str(self.path), "-c", "core.hooksPath=/dev/null", *args]
        result = subprocess.run(command, capture_output=True, text=True, check=False,
                                env={**os.environ, "TZ": "UTC"})
        if result.returncode != 0:
            raise FetchError(f"git {args[0]} failed: {result.stderr.strip()[:300]}")
        return result.stdout

    def sync(self) -> None:
        if (self.path / ".git").is_dir():
            self._git("fetch", "--quiet", "origin")
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        result = subprocess.run(
            ["git", "clone", "--quiet", "--no-checkout", self.url, str(self.path)],
            capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise FetchError(f"git clone failed: {result.stderr.strip()[:300]}")

    def daily_commits(self, since: str, paths: tuple[str, ...] = ()) -> list[tuple[str, str]]:
        """(date, commit) for the last commit of each UTC day, oldest first."""
        out = self._git("log", "origin/HEAD", "--date=format-local:%Y-%m-%d",
                        "--format=%cd %H", f"--since={since}T00:00:00Z", "--", *paths)
        latest: dict[str, str] = {}
        for line in out.splitlines():
            day, commit = line.split()
            latest.setdefault(day, commit)
        return sorted(latest.items())

    def files(self, commit: str, prefix: str) -> dict[str, str]:
        """path -> blob id for files under prefix."""
        out = self._git("ls-tree", "-r", commit, "--", prefix)
        found: dict[str, str] = {}
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            found[path] = meta.split()[2]
        return found

    def show(self, spec: str) -> str:
        return self._git("show", spec)

    def blob(self, blob_id: str) -> bytes:
        command = ["git", "-C", str(self.path), "cat-file", "blob", blob_id]
        result = subprocess.run(command, capture_output=True, check=False)
        if result.returncode != 0:
            raise FetchError(f"git cat-file failed: {result.stderr[:300]!r}")
        return result.stdout

    def fetched_at(self) -> str:
        marker = self.path / ".git" / "FETCH_HEAD"
        target = marker if marker.exists() else self.path / ".git" / "HEAD"
        return utc_stamp(target.stat().st_mtime)
