from __future__ import annotations

import hashlib
import os
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime

import httpx
from protego import Protego


class HttpError(RuntimeError):
    def __init__(self, status: int):
        self.status = status
        super().__init__(f"HTTP {status}")


class ResponseTooLarge(RuntimeError):
    """Decoded stream exceeded the size limit."""


class RobotsDisallowed(RuntimeError):
    """Robots denied access or could not be read."""


class CrawlDelayTooLong(RuntimeError):
    """Publisher requires more than a minute between requests."""


class SourceDeadlineExceeded(RuntimeError):
    """Source time budget exhausted.

    Not a TimeoutError: the alarm can fire inside a socket read, where httpcore would turn a
    socket timeout into a retryable ReadTimeout.
    """


@dataclass(frozen=True)
class Page:
    url: str
    final_url: str
    status: int
    content_type: str
    body: bytes
    sha256: str
    retrieved_at: datetime


LIMIT = 20_000_000


class PoliteClient:
    def __init__(
        self,
        transport: httpx.BaseTransport | None = None,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
        budget_seconds: float = 180,
    ):
        self.agent = os.environ.get("COLLECTOR_USER_AGENT", "price-index-collector/1.0")
        self.token = self.agent.partition("/")[0]
        self.client = httpx.Client(
            transport=transport, timeout=30, headers={"User-Agent": self.agent}, trust_env=False
        )
        self.clock = clock
        self.sleep = sleep
        self.cooldown: dict[str, float] = {}
        self.rules: dict[str, Protego | None] = {}
        self.last: dict[str, float] = {}
        self.delays: dict[str, float] = {}
        self.start_source(budget_seconds)

    def close(self) -> None:
        self.client.close()

    def start_source(self, budget_seconds: float = 180) -> None:
        if not 0 < budget_seconds <= 600:
            raise ValueError("budget_seconds")
        self.deadline = self.clock() + budget_seconds
        self.client.cookies.clear()

    def check(self) -> None:
        if self.clock() >= self.deadline:
            raise SourceDeadlineExceeded

    def wait(self, seconds: float) -> None:
        if self.clock() + seconds >= self.deadline:
            raise SourceDeadlineExceeded
        if seconds > 0:
            self.sleep(seconds)
        self.check()

    def robots(self, url: httpx.URL) -> float:
        address = url.copy_with(path="/robots.txt", query=None, fragment=None)
        key = str(address)
        if url.host and self.cooldown.get(url.host, 0) > self.clock():
            raise RobotsDisallowed
        if key not in self.rules:
            try:
                page = self.request(address, LIMIT, robots=True)
                self.rules[key] = Protego.parse(page.body.decode("utf-8-sig", errors="replace"))
            except HttpError as exc:
                if exc.status == 429:  # temporary: ask again once the cooldown has passed
                    raise RobotsDisallowed from exc
                permissive = 400 <= exc.status < 500 and exc.status not in (401, 403)
                self.rules[key] = Protego.parse("") if permissive else None
            except (httpx.HTTPError, ResponseTooLarge, ValueError) as exc:
                self.rules[key] = None
                raise RobotsDisallowed from exc
        rules = self.rules.get(key)
        if rules is None or not rules.can_fetch(str(url), self.token):
            raise RobotsDisallowed
        delay = max(2, rules.crawl_delay(self.token) or 0)
        if delay > 60:
            raise CrawlDelayTooLong
        if url.host:
            self.delays[url.host] = float(delay)
        return float(delay)

    def get(self, url: str, *, params: Mapping[str, str] | None = None) -> Page:
        return self.request(httpx.URL(url).copy_merge_params(params or {}), LIMIT)

    def get_filtered_lines(self, url: str, keep: Callable[[bytes], bool], max_bytes: int) -> Page:
        return self.request(httpx.URL(url), max_bytes, keep)

    def request(
        self,
        url: httpx.URL,
        limit: int,
        keep: Callable[[bytes], bool] | None = None,
        *,
        robots: bool = False,
    ) -> Page:
        original = str(url)
        for hop in range(6):
            if url.scheme not in ("http", "https") or not url.host or url.userinfo:
                raise ValueError("invalid address")
            self.check()
            delay = self.delays.get(url.host, 2.0) if robots else self.robots(url)
            for attempt in range(3):
                self.wait(self.last.get(url.host, -float("inf")) + delay - self.clock())
                self.last[url.host] = self.clock()
                try:
                    with self.client.stream(
                        "GET", url, timeout=min(30, self.deadline - self.clock())
                    ) as response:
                        self.check()
                        status = response.status_code
                        if response.has_redirect_location:
                            if hop == 5:
                                raise HttpError(status)
                            url = url.join(response.headers["location"])
                            break
                        if status == 200:
                            return self.read(response, original, limit, keep)
                        if status == 429:
                            self.cooldown[url.host] = self.clock() + max(
                                2**attempt, retry_after(response.headers.get("retry-after", ""))
                            )
                        if status not in (429, 500, 502, 503, 529) or attempt == 2:
                            raise HttpError(status)
                        pause = max(
                            2**attempt, retry_after(response.headers.get("retry-after", ""))
                        )
                        if pause > 60:
                            raise HttpError(status)
                except (httpx.TimeoutException, httpx.NetworkError):
                    if attempt == 2:
                        raise
                    pause = 2**attempt
                self.wait(pause)
        raise ValueError("redirect limit")

    def read(
        self,
        response: httpx.Response,
        original: str,
        limit: int,
        keep: Callable[[bytes], bool] | None,
    ) -> Page:
        digest = hashlib.sha256()
        body = bytearray()
        pending = bytearray()
        total = 0
        for chunk in response.iter_bytes():
            self.check()
            total += len(chunk)
            if total > limit:
                raise ResponseTooLarge
            digest.update(chunk)
            if keep is None:
                body.extend(chunk)
                continue
            pieces = chunk.split(b"\n")
            for piece in pieces[:-1]:
                pending.extend(piece)
                if keep(bytes(pending)):
                    body.extend(pending + b"\n")
                pending.clear()
            pending.extend(pieces[-1])
            if len(pending) > LIMIT or len(body) > LIMIT:
                raise ResponseTooLarge
        if pending and keep and keep(bytes(pending)):
            body.extend(pending)
        if keep and len(body) > LIMIT:
            raise ResponseTooLarge
        self.check()
        return Page(
            original,
            str(response.url),
            200,
            response.headers.get("content-type", ""),
            bytes(body),
            digest.hexdigest(),
            datetime.now(UTC),
        )


def retry_after(value: str) -> float:
    try:
        if not value:
            return 0
        if value.isdecimal():
            return float(value)
        stamp = parsedate_to_datetime(value)
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=UTC)
        return (stamp - datetime.now(UTC)).total_seconds()
    except (ValueError, TypeError, OverflowError, AttributeError):
        return 0
