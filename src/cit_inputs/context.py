"""What every source receives."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .net import Fetcher


@dataclass
class Context:
    raw: Path
    fetch: Fetcher
    since: str = "2024-01-01"

    def dir(self, source: str) -> Path:
        path = self.raw / source
        path.mkdir(parents=True, exist_ok=True)
        return path

    def today(self) -> str:
        return date.today().isoformat()
