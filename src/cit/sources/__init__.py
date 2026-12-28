from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal
from typing import Any, Literal, cast

from ..http import Page, PoliteClient
from ..models import IndexValue, Price, ServiceType, usd_per_gpu_hour
from ..normalise import ParseError, UnknownGpu, gpu_model, parse_money, region
from ..registry import Registry, Source


def fetch_all(client: PoliteClient, cfg: Source) -> list[Page]:
    return [client.get(url) for url in cfg.urls]


@dataclass
class ParseResult:
    rows: list[Price | IndexValue] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)
    ignored: int = 0
    parser_version: str = "1"

    def price(
        self,
        cfg: Source,
        reg: Registry,
        page: Page,
        model: str,
        text: str,
        *,
        service: ServiceType,
        unit: str = "gpu_hour",
        count: int = 1,
        plan: str = "on_demand",
        months: int | None = None,
        stat: str = "posted",
        location: str | None = None,
        provider: str | None = None,
        available: bool | None = None,
        amount: str | None = None,
        shape: str | None = None,
        label: str | None = None,
    ) -> None:
        try:
            gpu = gpu_model(model, reg)
            money = parse_money(amount if amount is not None else text)
            company = reg.providers[provider or cfg.provider_id or ""]
            if money.amount <= 0 or money.amount.adjusted() > 12 or money.amount.adjusted() < -12:
                raise ParseError("invalid amount")
            rate = usd_per_gpu_hour(money.amount, money.currency, unit, count, months)
            self.rows.append(
                Price(
                    source_id=cfg.id,
                    point_kind="latest",
                    observed_at=page.retrieved_at,
                    source_url=page.final_url,
                    response_sha256=page.sha256,
                    parser_version=self.parser_version,
                    provider_id=company.id,
                    provider_type=company.type,
                    service_type=service,
                    gpu_model=gpu,
                    gpu_model_text=model,
                    machine_shape=shape,
                    gpu_count=count,
                    price_date=page.retrieved_at.date(),
                    statistic=cast(Literal["posted", "min"], stat),
                    region=region(location or ""),
                    region_text=location,
                    commitment=cast(Literal["on_demand", "spot", "reserved", "unknown"], plan),
                    term_months=months,
                    commitment_text=label,
                    price_text=text,
                    price=money.amount,
                    currency=money.currency,
                    price_unit=unit,
                    usd_per_gpu_hour=rate,
                    normalisation=f"{unit} to USD/GPU-hour, count {count}"
                    if rate is not None
                    else "period or exchange rate unavailable",
                    offer_gpus=count if unit.startswith("instance") else None,
                    available=available,
                )
            )
        except UnknownGpu:
            self.ignored += 1
        except (ParseError, ArithmeticError, ValueError) as exc:
            self.skipped.append(
                f"unreadable offer: {type(exc).__name__} ({model[:40]!r}, {text[:30]!r})"
            )


def representable(value: Decimal, unit: str) -> bool:
    if unit == "usd_per_gpu_hour":
        return Decimal("0.01") <= value <= 200
    return Decimal("0.000001") <= value <= 1_000_000


def levels(
    pages: Sequence[Page],
    cfg: Source,
    reg: Registry,
    points: Sequence[tuple[str, str, str]],
    result: ParseResult | None = None,
) -> ParseResult:
    out = result if result is not None else ParseResult()
    latest: dict[str, date] = {}
    values: list[IndexValue] = []
    page = pages[0]
    for ident, stamp, text in points:
        try:
            index = reg.indices[ident]
            day = date.fromisoformat(stamp + "-01" if len(stamp) == 7 else stamp)
            if not isinstance(text, str):
                raise ParseError("value")
            value = Decimal(text)
            if not value.is_finite() or abs(value.adjusted()) > 100:
                raise ParseError("value")
            if not representable(value, index.unit):
                raise ParseError("out of range")
            values.append(
                IndexValue(
                    source_id=cfg.id,
                    point_kind="history",
                    observed_at=page.retrieved_at,
                    source_url=page.final_url,
                    response_sha256=page.sha256,
                    parser_version=out.parser_version,
                    index_id=ident,
                    value_text=text,
                    value=value,
                    unit=index.unit,
                    unit_text={
                        "usd_per_gpu_hour": "USD/GPU-hour",
                        "other": "USD/Mtok",
                        "index_points": "index",
                    }[index.unit],
                    as_of=day,
                    as_of_text=stamp,
                    as_of_basis="shown",
                )
            )
            latest[ident] = max(latest.get(ident, day), day)
        except (ArithmeticError, ValueError, TypeError, KeyError) as exc:
            out.skipped.append("unreadable fixing: " + type(exc).__name__)

    for row in values:
        out.rows.append(
            replace(row, point_kind="latest") if row.as_of == latest[row.index_id] else row
        )
    return out


def records(data: Any, key: str) -> list[dict[str, Any]]:
    if not isinstance(data, dict) or not isinstance(data.get(key), list):
        raise ParseError("missing array")
    return [item if isinstance(item, dict) else {} for item in data[key]]
