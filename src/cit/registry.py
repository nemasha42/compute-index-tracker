from __future__ import annotations

import tomllib
from dataclasses import MISSING, dataclass, fields
from datetime import date
from pathlib import Path
from typing import Any, Literal, get_type_hints

from .models import IndexValue, Model, Price, ProviderType, Region, SchemaError, Unit, decode


class ConfigError(ValueError):
    """Configuration problems across all tables."""


AGES = {"daily": 3, "weekly": 8, "monthly": 35}


@dataclass(frozen=True, kw_only=True)
class Index(Model):
    id: str
    name: str
    publisher: str
    gpu_family: str
    unit: Unit
    frequency: Literal["daily", "weekly", "monthly"]
    max_age_days: int
    fit_region: Region | Literal["any"] = "any"
    input_type: Literal["transactions", "list_prices", "mixed", "undisclosed"]
    region: Region | Literal["any"]
    commitment_key: str = "on_demand"
    homepage_url: str
    source_id: str | None = None
    not_collected_reason: str | None = None
    summary: str


@dataclass(frozen=True, kw_only=True)
class Source(Model):
    id: str
    kind: Literal["index", "price"]
    urls: list[str]
    provider_id: str | None = None
    terms_url: str
    terms_status: Literal["permits", "silent", "prohibits", "unreviewed"]
    terms_checked_on: date | None = None
    terms_note: str
    enabled: bool
    needs_browser: bool
    min_rows: int
    budget_seconds: int = 180
    drop_providers: list[str] | None = None
    allowed_providers: list[str] | None = None


@dataclass(frozen=True, kw_only=True)
class Provider(Model):
    id: str
    name: str
    type: ProviderType
    homepage_url: str


@dataclass(frozen=True, kw_only=True)
class GPU(Model):
    id: str
    family: str
    name: str
    vram_gb: int | None
    aliases: list[str]


@dataclass(frozen=True)
class Registry:
    indices: dict[str, Index]
    sources: dict[str, Source]
    providers: dict[str, Provider]
    gpu_models: dict[str, GPU]

    def validate_correction(self, row: IndexValue | Price) -> None:
        """Check the registry references that a correction can change.

        Source and provider policy is deliberately not re-checked: it changes over time and must
        not make rows that were valid when collected unverifiable.
        """
        if isinstance(row, IndexValue):
            index = self.indices.get(row.index_id)
            if index is None:
                raise SchemaError("index_id")
            if row.unit != index.unit:
                raise SchemaError("unit")
        elif row.gpu_model not in self.gpu_models:
            raise SchemaError("gpu_model")

    def validate_observation(self, row: IndexValue | Price) -> None:
        source = self.sources.get(row.source_id)
        if source is None:
            raise SchemaError("source_id")
        if isinstance(row, IndexValue):
            index = self.indices.get(row.index_id)
            if index is None or index.source_id != source.id:
                raise SchemaError("index_id")
            if row.unit != index.unit:
                raise SchemaError("unit")
        else:
            allowed = source.allowed_providers
            if row.provider_id in (source.drop_providers or []) or (
                row.provider_id != source.provider_id
                if allowed is None
                else row.provider_id not in allowed
            ):
                raise SchemaError("provider_id")
            if (
                row.provider_id not in self.providers
                or self.providers[row.provider_id].type != row.provider_type
            ):
                raise SchemaError("provider_type")
            if row.gpu_model not in self.gpu_models:
                raise SchemaError("gpu_model")


def load_registry(config_dir: Path) -> Registry:
    errors: list[str] = []

    def load[T: Model](filename: str, key: str, cls: type[T]) -> dict[str, T]:
        result: dict[str, T] = {}
        try:
            data = tomllib.loads((config_dir / (filename + ".toml")).read_text(encoding="utf8"))
        except (OSError, ValueError) as exc:
            errors.append(f"{filename}: {exc}")
            return result
        if set(data) - {key}:
            errors.append(f"{filename}: unknown tables {set(data) - {key}}")
        rows = data.get(key, [])
        if not isinstance(rows, list):
            errors.append(f"{filename}: expected [[{key}]]")
            return result
        hints = get_type_hints(cls)
        for n, row in enumerate(rows, 1):
            label = f"{filename}[{n}]"
            if not isinstance(row, dict):
                errors.append(label)
                continue
            if cls is Index and isinstance(row.get("frequency"), str):
                row.setdefault("max_age_days", AGES.get(row["frequency"], 0))
            values: dict[str, Any] = {}
            for extra in row.keys() - hints.keys():
                errors.append(f"{label}: {extra}")
            for f in fields(cls):
                try:
                    if f.name == "vram_gb" and f.name not in row:
                        values[f.name] = None
                    elif f.name in row:
                        values[f.name] = decode(hints[f.name], row[f.name], f.name)
                    elif f.default is MISSING:
                        raise SchemaError(f.name)
                except SchemaError as exc:
                    errors.append(f"{label}: {exc}")
            if any(f.default is MISSING and f.name not in values for f in fields(cls)):
                continue
            item = cls(**values)
            ident = values["id"]
            if not ident or ident in result:
                errors.append(f"{label}: invalid or duplicate id {ident}")
            result[ident] = item
        return result

    indices = load("indices", "index", Index)
    sources = load("sources", "source", Source)
    providers = load("providers", "provider", Provider)
    models = load("gpu_models", "gpu", GPU)
    families = {gpu.family for gpu in models.values()}
    for family in families:
        if family + "-unspecified" not in models:
            errors.append(f"{family}-unspecified missing")
    for index in indices.values():
        if index.gpu_family not in families:
            errors.append(f"{index.id}: gpu_family")
        if index.source_id is None:
            if not (index.not_collected_reason or "").strip():
                errors.append(f"{index.id}: not_collected_reason")
        elif index.source_id not in sources or sources[index.source_id].kind != "index":
            errors.append(f"{index.id}: source_id")
    for source in sources.values():
        if source.enabled and (not source.urls or not source.terms_note.strip()):
            errors.append(f"{source.id}: urls or terms_note")
        if source.min_rows < 1:
            errors.append(f"{source.id}: min_rows")
        if source.terms_status != "unreviewed" and source.terms_checked_on is None:
            errors.append(f"{source.id}: terms_checked_on")
        if (
            source.kind == "price"
            and source.provider_id not in providers
            or source.kind == "index"
            and source.provider_id is not None
        ):
            errors.append(f"{source.id}: provider_id")
        if not 1 <= source.budget_seconds <= 600:
            errors.append(f"{source.id}: budget_seconds")
        if set(source.allowed_providers or []) - providers.keys():
            errors.append(f"{source.id}: allowed_providers")
    if errors:
        raise ConfigError("\n".join(errors))
    return Registry(indices, sources, providers, models)
