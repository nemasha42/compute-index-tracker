"""Every parser, on invented data."""

from __future__ import annotations

import json

from cit_inputs.sources import (
    aws,
    azure,
    fsdl,
    gpuhunt,
    hf,
    hlynge,
    markets,
    medienor,
    skypilot,
    toolshed,
    wayback,
)

AT = "2025-01-02T00:00:00Z"


def test_skypilot() -> None:
    files = {"catalogs/v5/aws/vms.csv": "old", "catalogs/v8/aws/vms.csv": "new",
             "catalogs/v8/aws/images.csv": "no"}
    assert skypilot.latest_files(files) == {"aws": "new"}
    text = ("InstanceType,AcceleratorName,AcceleratorCount,Price,SpotPrice,Region\n"
            "big,H100,8,16,8,r1\nx_COMMUNITY,A100,1,1.5,,r2\nc,V100,1,1,1,r1\n")
    assert skypilot.parse(text) == [
        ("H100", "8", "r1", "on_demand", 2.0), ("H100", "8", "r1", "spot", 1.0),
        ("A100", "1", "r2", "on_demand_community", 1.5)]


def test_fsdl() -> None:
    text = "Cloud,GPU Type,GPUs,On-demand,Per-GPU,Spot\nLambda,H100,8,$16,,$4\n"
    rows = fsdl.parse(text, "2025-01-01", AT)
    assert [(r.provider, r.term, r.usd_per_gpu_hour) for r in rows] == [
        ("lambda", "on_demand", 2.0), ("lambda", "spot", 0.5)]


def test_medienor() -> None:
    back = medienor.parse_backfill(
        "date,gpu,source,market,price,url\n2025-01-01,h100,RunPod,on-demand,2.5,u\n", AT)
    assert (back[0].provider, back[0].term, back[0].source) == (
        "runpod", "on_demand", medienor.WAYBACK)
    live = medienor.parse_live(
        "ts,gpu,source,market,min,median,n\n"
        "2025-01-01T01:00:00Z,H100,vast,spot,1,2,3\n"
        "2025-01-01T02:00:00Z,H100,vast,spot,1,3,3\n", AT)
    assert [(r.provider, r.usd_per_gpu_hour) for r in live] == [("vast.ai", 3.0)]


def test_hlynge() -> None:
    vast = hlynge.parse_vast([{"snapshot_utc": "2025-01-01T00:00", "gpu_name": "H100 SXM",
                               "gpu_ram_gb": 80, "price_per_gpu_hr": 2, "num_gpus": 4,
                               "country": "US"}], AT)
    assert (vast[0].gpu_count, vast[0].available) == ("4", "1")
    pod = hlynge.parse_runpod([{"snapshot_utc": "2025-01-01", "gpu_name": "H200",
                                "secure_price": 4, "community_price": 0}], AT)
    assert [(r.term, r.usd_per_gpu_hour) for r in pod] == [("on_demand", 4.0)]


def test_toolshed_skips_bad_lines() -> None:
    line = json.dumps({"collected_at": "2025-01-01T00:00",
                       "cheapest": {"Lambda Labs": {"H100": 2.0}}})
    assert [r.provider for r in toolshed.parse(f"{line}\nnot json", AT)] == ["lambda"]


def test_aws() -> None:
    columns = ["SKU", "Instance Type", "Operating System", "Tenancy", "Pre Installed S/W",
               "CapacityStatus", "TermType", "PurchaseOption", "LeaseContractLength",
               "OfferingClass", "Unit", "PricePerUnit"]
    base = ["s", "p5.48xlarge", "Linux", "Shared", "NA", "Used"]
    lines = [columns, [*base, "OnDemand", "", "", "", "Hrs", "80"],
             [*base, "Reserved", "All Upfront", "1yr", "standard", "Quantity", "350400"],
             [*base, "Reserved", "All Upfront", "1yr", "standard", "Hrs", "0"]]
    text = "\n".join(",".join(f'"{v}"' for v in line) for line in lines)
    rows = aws.parse(text, "2025-01-01", "us-east-1", AT)
    assert [(r.term, r.usd_per_gpu_hour) for r in rows] == [
        ("on_demand", 10.0), ("reserved_1y_standard_allupfront", 5.0)]
    assert aws.wanted(text.splitlines()[1])
    versions = {"a": "2023-12-01", "b": "2024-01-05", "c": "2024-02-01", "d": "2024-04-02",
                "e": "2024-05-01"}
    assert [v for _, v in aws.quarterly(versions, "2024-01-01")] == ["b", "d", "e"]


def test_azure() -> None:
    base = {"armSkuName": "Standard_ND96isr_H100_v5", "currencyCode": "USD",
            "armRegionName": "eastus", "productName": "ND", "skuName": "ND96"}
    items = [{**base, "type": "Consumption", "retailPrice": 80,
              "savingsPlan": [{"term": "1 Year", "retailPrice": 64}]},
             {**base, "type": "Reservation", "retailPrice": 350400,
              "reservationTerm": "1 Year"},
             {**base, "type": "Consumption", "retailPrice": 1, "skuName": "x Low Priority"}]
    rows = azure.parse(items, "2025-01-01", AT)
    assert [(r.term, r.usd_per_gpu_hour) for r in rows] == [
        ("on_demand", 10.0), ("savings_plan_1y", 8.0), ("reserved_1y", 5.0)]


def test_clore_and_akash() -> None:
    clore = markets.parse_clore({"servers": [{
        "specs": {"gpu": "2x NVIDIA H100", "gpuram": 80, "net": {"cc": "SE"}},
        "rented": True, "price": {"usd": {"on_demand_usd": 96}}}]}, "2025-01-01", AT)
    assert (clore[0].usd_per_gpu_hour, clore[0].available, clore[0].gpu_count) == (2.0, "0", "2")
    akash = markets.parse_akash({"models": [{
        "model": "a100", "ram": "80Gi", "interface": "SXM4",
        "availability": {"total": 8, "available": 0}, "price": {"med": 1.2}}]},
        "2025-01-01", AT)
    assert (akash[0].gpu_model, akash[0].available) == ("A100-80GB-SXM", "0")


def test_gpuhunt() -> None:
    text = ("instance_name,location,price,gpu_count,gpu_name,gpu_memory,spot\n"
            "a,r,16,8,H100,80,False\nb,r,1,0,,,False\n")
    rows = gpuhunt.parse(text, "lambdalabs", "2025-01-01", AT)
    assert [(r.provider, r.usd_per_gpu_hour, r.term) for r in rows] == [
        ("lambda", 2.0, "on_demand")]


def test_wayback_pages() -> None:
    nebius = wayback.page_text(
        "<b>On demand</b><b>Reserve*</b><i>8 &times; H200 SXM</i><i>141</i><i>200</i>"
        "<i>16</i><i>$24.00</i><i>$16.00</i>")
    assert wayback.parse_nebius(nebius) == [
        ("H200-SXM", "8", "on_demand", 3.0), ("H200-SXM", "8", "reserved_from", 2.0)]
    crunch = ("x|On demand price|6-month price|2-year price|8B200.248V|B200 SXM6 180GB|8|248|"
              "2000|1440|1.8 TB/s|$32/h|$24/h|$16/h|")
    assert [q[3] for q in wayback.parse_datacrunch(crunch)] == [4.0, 3.0, 2.0]
    assert wayback.parse_fluidstack("|H200 SXM|$2.30|/ GPU / H|") == [
        ("H200-SXM", "", "on_demand", 2.3)]
    park = "H100|On-Demand, Ethernet|$1.99/hr|On-demand, 3200 Gbps Infiniband|$2.49/hr"
    assert [q[2] for q in wayback.parse_voltagepark(park)] == [
        "on_demand", "on_demand_infiniband"]
    for parser in (wayback.parse_nebius, wayback.parse_datacrunch, wayback.parse_voltagepark):
        assert parser("nothing here") == []


def test_hf_datasets() -> None:
    afh = hf.parse_afhubbard([{"timestamp": "2025-01-01T00:00", "provider": "Vast",
                               "gpu_type": "H100", "gpu_count": 2, "gpu_memory_gb": 80,
                               "region": "us", "price_per_hour": 4, "is_spot": False,
                               "available": True, "quality": "ok"}], AT)
    assert (afh[0].provider, afh[0].usd_per_gpu_hour) == ("vast.ai", 2.0)
    daily = hf.parse_united([{"date": "2025-01-01", "gpu_id": "h100", "gpu_count": 2,
                              "price_avg": None, "list_price_per_hour": 4,
                              "in_stock_share": 0.0, "provider_id": "runpod",
                              "pricing": "on-demand"}], AT)
    assert (daily[0].usd_per_gpu_hour, daily[0].available) == (4.0, "false")
    offers = hf.parse_united_offers([{"checked_at": "2025-01-01T00:00", "gpu_id": "h100",
                                      "gpu_count": 1, "price_per_hour": 2, "currency": "USD",
                                      "regions": '[{"id":"a"},{"id":"b"}]', "provider_id": "p",
                                      "pricing": "spot", "in_stock": True}], AT)
    assert [r.region for r in offers] == ["a", "b"]
    kingy = hf.parse_kingy(
        "snapshot_date,provider,gpu,variant,region,pricing_type,status,usd_per_gpu_hour,"
        "gpus_per_quote\n2025-01-01,Lambda,H100,HGX,global marketplace,On-demand,current,2,8\n",
        AT)
    assert (kingy[0].gpu_model, kingy[0].region) == ("H100-SXM", "")
    cmp = hf.parse_cmp("date,source,chip,region,price_usd_per_hour,offer_count\n"
                       "2025-01-01,RunPod,H100,multi,2,5\n", AT)
    assert (cmp[0].region, cmp[0].available) == ("", "5")
    grp = hf.parse_grp(json.dumps({"date": "2025-01-01", "providers": {"q": {"stale": True}},
                                   "offers": [
        {"provider": "q", "gpu": "b300", "usd_hr": 1, "kind": "on-demand"},
        {"provider": "p", "gpu": "b300", "usd_hr": 6, "kind": "on-demand"}]}), AT)
    assert (grp[0].gpu_model, grp[0].available) == ("B300", "")
    tanod = hf.parse_tanod(
        "snapshot_date,chip,gpu_mem_gb,provider,region,gpus,od_per_gpu_h,spot_per_gpu_h,"
        "source_status\n2025-01-01,H100,80,AWS,r,8,6,3,ok\n", AT)
    assert [r.term for r in tanod] == ["on_demand", "spot"]
    akash = hf.parse_tanod_akash(
        "snapshot_date,chip,median_usd_per_gpu_hour,gpus_available\n2025-01-01,h100,2,0\n", AT)
    assert akash[0].available == "0"
    lantern = hf.parse_lantern(
        "date,vendor,gpu_model,vram_gb,gpu_count,hourly_usd,pricing_type,status\n"
        "2025-01-01,aws,H100,80,1,6.5,on-demand,ranked\n", AT)
    assert lantern[0].usd_per_gpu_hour == 6.5
