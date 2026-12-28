from __future__ import annotations

import re
from dataclasses import dataclass, field, fields
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation, localcontext
from types import UnionType
from typing import Any, Literal, Self, Union, get_args, get_origin, get_type_hints


class SchemaError(ValueError):
    """Invalid ledger field."""


type Unit = Literal["usd_per_gpu_hour", "index_points", "other"]
type ProviderType = Literal["hyperscaler", "neocloud", "marketplace", "other"]
type Region = Literal["us", "eu", "uk", "ca", "apac", "me", "latam", "africa", "global", "unknown"]
type Point = Literal["latest", "history"]
type RunKind = Literal["scheduled", "manual", "correction"]
type ServiceType = Literal["vm", "serverless_gpu", "marketplace_offer", "other"]
RUN = r"[0-9]{8}T[0-9]{6}Z"
ID = rf"(iv|pr|do|dc|ss|co)-({RUN})-[0-9]{{5}}"


def run_time(value: str) -> datetime:
    if not re.fullmatch(RUN, value):
        raise SchemaError("run_id")
    try:
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
    except ValueError as exc:
        raise SchemaError("run_id") from exc


def encode(value: Any) -> Any:
    if isinstance(value, Model):
        return value.to_json()
    if isinstance(value, datetime):
        if value.utcoffset() is None:
            raise SchemaError("naive datetime")
        return value.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    if isinstance(value, (date, Decimal)):
        return str(value)
    if isinstance(value, list):
        return [encode(item) for item in value]
    if isinstance(value, dict):
        return {key: encode(item) for key, item in value.items()}
    return value


def decode(kind: Any, value: Any, key: str) -> Any:
    if hasattr(kind, "__value__"):
        kind = kind.__value__
    origin, args = get_origin(kind), get_args(kind)
    if origin in (UnionType, Union):
        if get_origin(args[1]) is Literal and value in get_args(args[1]):
            return value
        if value is None:
            return None
        return decode(args[0], value, key)
    if origin is Literal:
        if value in args:
            return value
    elif origin is list and isinstance(value, list):
        return [decode(args[0], item, key) for item in value]
    elif origin is dict and isinstance(value, dict):
        return {decode(str, k, key): decode(args[1], v, key) for k, v in value.items()}
    elif kind is Any:
        return value
    elif isinstance(kind, type) and issubclass(kind, Model):
        return kind.from_json(value)
    elif kind in (date, datetime, Decimal) and isinstance(value, str):
        try:
            parsed = kind(value) if kind is Decimal else kind.fromisoformat(value)
            if (
                kind is Decimal
                and parsed.is_finite()
                or kind is not Decimal
                and encode(parsed) == value
            ):
                return parsed
        except (ValueError, InvalidOperation) as exc:
            raise SchemaError(key) from exc
    elif type(value) is kind:
        if key.endswith("sha256") and not re.fullmatch("[a-f0-9]{64}", value):
            raise SchemaError(key)
        if key.endswith("record_id") and not re.fullmatch(ID, value):
            raise SchemaError(key)
        return value
    raise SchemaError(key)


@dataclass(frozen=True, kw_only=True)
class Model:
    def to_json(self) -> dict[str, Any]:
        return {f.name: encode(getattr(self, f.name)) for f in fields(self)}

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> Self:
        hints = get_type_hints(cls)
        if not isinstance(data, dict):
            raise SchemaError(cls.__name__)
        data = dict(data)
        for item in fields(cls):
            if item.kw_only and item.default is None:
                data.setdefault(item.name, None)
        if diff := data.keys() ^ hints.keys():
            raise SchemaError(f"{cls.__name__} missing or unknown {diff}")
        obj = cls(**{k: decode(hints[k], v, k) for k, v in data.items()})
        obj.validate()
        return obj

    def validate(self) -> None:
        """Check constraints beyond field types."""
        for f in fields(self):
            if f.name.endswith("_id") and getattr(self, f.name) == "":
                raise SchemaError(f.name)


@dataclass(frozen=True, kw_only=True)
class Record(Model):
    record_id: str = ""
    run_id: str = ""

    def validate(self) -> None:
        super().validate()
        run_time(self.run_id)
        if not self.record_id.startswith(f"{PREFIX[type(self)]}-{self.run_id}-"):
            raise SchemaError("record_id / run_id")


@dataclass(frozen=True, kw_only=True)
class Observation(Record):
    source_id: str
    point_kind: Point
    observed_at: datetime
    source_url: str
    response_sha256: str
    parser_version: str


@dataclass(frozen=True, kw_only=True)
class IndexValue(Observation):
    index_id: str
    value_text: str
    value: Decimal
    unit: Unit
    unit_text: str | None
    as_of: date
    as_of_text: str | None
    quality: str | None = field(default=None, kw_only=True)
    provider_count: int | None = field(default=None, kw_only=True)
    as_of_basis: Literal["shown", "retrieval_date"]

    def validate(self) -> None:
        super().validate()
        if self.as_of_basis == "retrieval_date" and self.as_of != self.observed_at.date():
            raise SchemaError("as_of")


def usd_per_gpu_hour(
    price: Decimal, currency: str, unit: str, gpu_count: int, term_months: int | None
) -> Decimal | None:
    if unit == "instance_unknown" and gpu_count >= 1 and term_months is None:
        return None
    scope, _, period = unit.partition("_")
    if scope not in ("gpu", "instance") or period not in (
        "second",
        "minute",
        "hour",
        "month",
        "term",
    ):
        raise SchemaError("price_unit")
    if gpu_count < 1:
        raise SchemaError("gpu_count")
    divisor = gpu_count if scope == "instance" else 1
    if period == "term":
        if term_months is None or term_months < 1:
            raise SchemaError("term_months")
        divisor *= term_months
    if period in ("month", "term"):
        divisor *= 730
    if currency != "USD":
        return None
    with localcontext() as ctx:
        ctx.prec = max(
            28, len(price.as_tuple().digits) + len(str(divisor)) + 12, price.adjusted() + 12
        )
        return (price * {"second": 3600, "minute": 60}.get(period, 1) / divisor).quantize(
            Decimal("0.000001"), rounding=ROUND_HALF_EVEN
        )


@dataclass(frozen=True, kw_only=True)
class Price(Observation):
    provider_id: str
    provider_type: ProviderType
    service_type: ServiceType
    gpu_model: str
    gpu_model_text: str
    gpu_count: int
    price_date: date
    statistic: Literal["posted", "min", "max", "median", "mean"]
    region: Region
    region_text: str | None
    commitment: Literal["on_demand", "spot", "reserved", "unknown"]
    term_months: int | None
    commitment_text: str | None
    price_text: str
    price: Decimal
    currency: str
    price_unit: str
    usd_per_gpu_hour: Decimal | None
    normalisation: str
    offer_gpus: int | None
    available: bool | None
    machine_shape: str | None = field(default=None, kw_only=True)

    def validate(self) -> None:
        super().validate()
        if self.point_kind == "latest" and self.price_date != run_time(self.run_id).date():
            raise SchemaError("price_date")
        if (self.commitment == "reserved") != (self.term_months is not None) or (
            self.term_months is not None and self.term_months < 1
        ):
            raise SchemaError("term_months")
        if not re.fullmatch("[A-Z]{3}", self.currency):
            raise SchemaError("currency")
        if self.usd_per_gpu_hour != usd_per_gpu_hour(
            self.price, self.currency, self.price_unit, self.gpu_count, self.term_months
        ):
            raise SchemaError("usd_per_gpu_hour")


@dataclass(frozen=True, kw_only=True)
class Section(Model):
    heading: str
    text_sha256: str
    char_count: int
    numbers: list[str]
    terms: dict[str, int]

    def validate(self) -> None:
        if len(self.heading) > 80:
            raise SchemaError("heading")
        if self.char_count < 0:
            raise SchemaError("char_count")
        if any(n <= 0 for n in self.terms.values()):
            raise SchemaError("terms")


@dataclass(frozen=True, kw_only=True)
class Document(Record):
    doc_id: str
    doc_kind: Literal["methodology", "terms", "contract_spec"]
    url: str
    retrieved_at: datetime
    http_status: int
    content_type: str | None
    byte_length: int | None
    raw_sha256: str | None
    text_sha256: str | None
    extractor_version: str | None
    same_as: str | None
    sections: list[Section] | None

    def validate(self) -> None:
        super().validate()
        for key in (
            "content_type",
            "byte_length",
            "raw_sha256",
            "text_sha256",
            "extractor_version",
        ):
            if (getattr(self, key) is None) != (self.http_status in (404, 410)):
                raise SchemaError(key)
        if self.same_as is not None and not re.fullmatch(ID, self.same_as):
            raise SchemaError("same_as")
        if (self.sections is None) != (self.same_as is not None):
            raise SchemaError("sections")


@dataclass(frozen=True, kw_only=True)
class SectionChange(Model):
    op: str
    heading: str
    old_sha256: str | None
    new_sha256: str | None
    old_chars: int | None
    new_chars: int | None
    numbers_removed: list[str]
    numbers_added: list[str]
    terms_delta: dict[str, int]

    def validate(self) -> None:
        if len(self.heading) > 80:
            raise SchemaError("heading")


@dataclass(frozen=True, kw_only=True)
class DocumentChange(Record):
    doc_id: str
    change_type: Literal["first_seen", "changed", "unavailable", "available_again", "rebaselined"]
    previous_record_id: str | None
    new_record_id: str
    sections: list[SectionChange]
    summary: str


@dataclass(frozen=True, kw_only=True)
class SourceStatus(Record):
    source_id: str
    status: Literal["ok", "partial", "failed", "skipped_terms", "skipped_robots", "disabled"]
    error_class: str | None
    message: str | None
    http_status: int | None
    rows: int
    notes: list[str]
    started_at: datetime
    finished_at: datetime

    def validate(self) -> None:
        super().validate()
        if self.message is not None and len(self.message) > 300:
            raise SchemaError("message")
        if self.rows < 0:
            raise SchemaError("rows")


EDITABLE = {
    "iv": {"value", "unit", "as_of"},
    "pr": {
        "gpu_model",
        "gpu_count",
        "region",
        "commitment",
        "term_months",
        "price",
        "currency",
        "price_unit",
        "usd_per_gpu_hour",
        "service_type",
    },
}


@dataclass(frozen=True, kw_only=True)
class Correction(Record):
    target_record_id: str
    action: Literal["void", "replace"]
    replacement: dict[str, Any] | None
    reason: str
    created_at: datetime

    def validate(self) -> None:
        super().validate()
        if not self.reason.strip():
            raise SchemaError("reason")
        prefix = self.target_record_id[:2]
        if prefix not in EDITABLE:
            raise SchemaError("target_record_id not correctable")
        if self.action == "void":
            if self.replacement is not None:
                raise SchemaError("replacement")
            return
        if not self.replacement:
            raise SchemaError("replacement")
        hints = get_type_hints(IndexValue if prefix == "iv" else Price)
        for key, value in self.replacement.items():
            if key not in EDITABLE[prefix]:
                raise SchemaError(key)
            decode(hints[key], value, key)

    def apply(self, row: Record) -> Record | None:
        if self.action == "void":
            return None
        data = row.to_json()
        data.update(encode(self.replacement))
        if isinstance(row, Price) and "usd_per_gpu_hour" not in (self.replacement or {}):
            data["usd_per_gpu_hour"] = encode(
                usd_per_gpu_hour(
                    decode(Decimal, data["price"], "price"),
                    data["currency"],
                    data["price_unit"],
                    data["gpu_count"],
                    data["term_months"],
                )
            )
        return type(row).from_json(data)


PREFIX: dict[type[Record], str] = {
    IndexValue: "iv",
    Price: "pr",
    Document: "do",
    DocumentChange: "dc",
    SourceStatus: "ss",
    Correction: "co",
}
