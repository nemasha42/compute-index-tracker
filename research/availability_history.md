# History of GPU stock status by provider: what exists

Searched 2026-12-29. Wanted: daily stock status with on-demand price, per neocloud, H100 / A100 / B200, from
2025-12-15 and at least before 2026-11-19.

## Answer

- Nothing found starts before 2026-08-08. Nothing reaches 2025-12-15.
- Before 2026-11-19, daily or finer stock with price exists for Hyperstack, Scaleway and DigitalOcean (gpu.compare).
- Lambda, Nebius and Verda have only monthly in-stock shares (GPU Finder), from August (Verda from October).
  Daily values need an API key.
- No open history found for Crusoe, Voltage Park, Vultr, Paperspace or Massed Compute stock.

## Sources with real stock history (downloaded under private/raw/)

| folder | source | dates held | own-hardware providers (H100/A100/B200) | grain | evidence stock varies | terms |
|---|---|---|---|---|---|---|
| hf_gpucompare_stock | https://huggingface.co/datasets/gpucompare/gpu-cloud-stock-and-prices-hourly | 2026-08-08 to 11-30 | Hyperstack (H100, A100, B200; from 08-10), Scaleway (H100), DigitalOcean (H100; stock inferred) | hourly, per instance type and region, with list price | daily in-stock share changed between consecutive days 111 times (Hyperstack H100), 109 (Hyperstack A100), 20 (Hyperstack B200), 111 (Scaleway H100), of at most 114 | operator's own layout CC BY 4.0; no rights over provider data |
| gpufinder | https://gpufinder.dev/research/gpu-cloud-availability-index/ (MONTH/data.csv and data.json) | months 2026-08 to 2026-11 | Lambda, Nebius, Hyperstack, Scaleway, Vultr, DigitalOcean; Verda from October; not every GPU for each | monthly share of hours fully in stock, per provider, GPU and GPU count; no price | shares differ by month and configuration | reuse under site terms; no open licence |
| gh_maxvoltage52 | https://github.com/MaxVoltage52/gpu-price-tracker (data/demand) | 2026-11-02 to 12-29 | Scaleway only (H100); the rest are marketplaces | several readings a day; prices are in the repo's data/prices, not downloaded | Scaleway H100 status changed 67 (SXM) and 110 (PCIe) times in 188 readings | licence not checked; keep private |
| hf_fastgpu | https://huggingface.co/datasets/fastgpu/cloud-gpu-prices | stock file 2026-08-31 to 12-27; price file from 10-30 | none by provider: the stock file is market-wide per GPU | daily | H100 SXM, A100 80GB and B200 rentable shares all vary | CC BY 4.0 |

Limits: gpu.compare covers four providers (Linode stops 08-19) and ends 11-30. GPU Finder counts "limited" stock as
not fully available, and its founder states he works at Nebius. GPU Finder monthly values cannot be turned into a
daily series. MaxVoltage52 gives only 17 days before 11-19.

## Routes that need the owner (not tried: account or payment)

| route | what it would add | link |
|---|---|---|
| GPU Finder free API key (history endpoint) | Probably daily or finer stock for Lambda, Nebius, Verda. Depth not verified; its pages show at most 2,160 listing-hours (summed over regions), so retention may be short. Ask soon. | https://gpufinder.dev/api |
| FastGPU Data plan (14-day free trial) | Every reading by provider and region with stock signal; start date not verified | https://fastgpu.co/pricing |
| GetDeploying paid plan | Availability fields since 2026-10-17; price history is not in the free trial | https://getdeploying.com/help/api.md |
| Lambda, Verda, Shadeform, Hyperstack API keys | Live stock only, from today forward | provider dashboards |

## Tried and not usable

- Price history without stock: cherielilili/gpu-pricing-tracker, rahilmittal1/gpu-price-history, SkyPilot and
  gpuhunt catalogs (already held or price only), MaxVoltage52 data/backfill (monthly archived list prices; may help
  the price series, not stock), Hugging Face computecomparison, corehu-cloud, ComputeEcon, everxcloud, brian8808.
- Starts too late: ishaantandon/gpu-price-tracker (2026-12-14, has Shadeform per-region availability),
  tokenwatt/gpu-cloud-prices (2 snapshots, October), kolta/cloud-gpu-prices (December).
- Aggregate only or no download: https://ccir.io/utilization (panel-wide availability; series not published),
  gpu.compare live pages (30-day shares only), gpus.llm-utils.org (old tool, no data file).
- GitHub repository and code search for committed Lambda or Verda availability logs: nothing found.
- Tracker sites: computeprices.com (not collected; no public stock history identified), gpuperhour.com (no history
  download identified), gpulist (nothing found).
- Kaggle: web search found no listing; the site itself was not searched.
- GPU Finder /api/ paths: not requested (its robots.txt disallows them for this kind of client).
- Web archive (CDX index) for public availability APIs (Vultr, Verda, Lambda, Voltage Park, Scaleway, TensorDock)
  and tracker pages: **not answered**. web.archive.org returned HTTP 429 "suspected abusive bot traffic" to these
  queries. Not worked around. Retry later, slowly.
- Common Crawl: one trial query used a collection name that does not exist; not searched.

## Forward collection (no history, no key)

https://api.vultr.com/v2/plans answers without a key (HTTP 200); its documented plan records list locations (not checked here). Whether that list tracks live
stock is not verified.
