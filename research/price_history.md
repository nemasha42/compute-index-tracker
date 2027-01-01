# Raw GPU rental price history: what was collected

Retrieval date for every source and page below: 2026-12-29.

Table: `private/raw/prices.csv` (private, not committed, about 167 MB). Downloads: `private/raw/<source>/`.
Run again with `.venv/bin/python -m cit_inputs.collect`. Running again only adds rows that are new.

Totals: 2,014,732 rows, 93 provider names, H100, H200, B200, B300 and A100, 2021-03-05 to 2026-12-29.

| Model | First price held | Providers 2024 | 2025 | 2026 |
|---|---|---|---|---|
| A100 | 2021-03-05 | 20 | 27 | 68 |
| H100 | 2023-01-19 | 18 | 29 | 80 |
| H200 | 2024-10-05 | 4 | 16 | 58 |
| B200 | 2025-04-05 | none | 11 | 54 |
| B300 | 2025-11-12 | none | 2 | 51 |

## Read this before using the numbers

- Most breadth is recent. Daily data for 2024 and 2025 rests mainly on the SkyPilot catalog (list prices).
  Marketplace offer data starts in 2026.
- Sources overlap and copy the same provider pages. Filter or prioritise by `source`; do not average all rows.
- A missing day is missing. Nothing was filled in.
- `usd_per_gpu_hour` for whole machines is the machine price divided by GPU count, so it includes CPU and memory.
- Values are kept as published, including odd ones: SkyPilot shows 0.01 for some Mithril rows, hlynge 0.007 for
  one Vast.ai H200 row, CLORE 0.026 for one H200 server, and some Azure spot prices equal the on-demand price.
  Screen outliers before building an index.
- `term`: `on_demand`, `spot`, `reserved_*`, `savings_plan_*`, `term_<days>d` (commitment length),
  `community` or `_community` (lower-grade marketplace tier), `marketplace`, `serverless`, `reserved_from`
  ("from" price for a reservation of unstated length), `on_demand_infiniband`.
- `available` is not one unit: `true`/`false`, a count of offers or free GPUs, a stock word, or empty (not published).
- `observed_date` is the source's date. For `azure_retail` it is the collection day. For `fsdl` it is the commit
  date ("as listed then or earlier"). For `aws_pricelist` it is the date the price list version took effect.
- `region` is in the source's own wording and is not harmonised across sources.

## Sources

"Days" is the number of distinct dates held.

| source | What it is | From | To | Days | Rows | Main gaps |
|---|---|---|---|---|---|---|
| skypilot | Daily list prices by region, 25 providers, from repository history | 2024-01-01 | 2026-12-29 | 1094 | 1,509,823 | no gap between held dates |
| hf_afhubbard | Twice-daily snapshots by region, 14 providers | 2026-01-12 | 2026-12-29 | 258 | 400,677 | 2026-03-09 to 05-07; 11-08 to 12-03 |
| hf_united_compute | Daily per offer, 55 providers, no region | 2026-11-19 | 2026-12-28 | 40 | 32,402 | none |
| hf_united_compute_offers | Current offers by region | 2026-11-23 | 2026-12-29 | 31 | 2,015 | dates are last-check dates, not a series |
| hf_gpurentalprices | Daily snapshot, 45 providers; prices carried over from failed fetches are dropped | 2026-09-20 | 2026-12-29 | 90 | 18,324 | gaps of 1 to 2 days |
| hf_tanod | AWS, Azure, GCP by region | 2026-10-13 | 2026-12-29 | 77 | 12,394 | 2026-12-19 |
| hf_tanod_akash | Akash median and free GPUs | 2026-10-17 | 2026-12-29 | 73 | 256 | 2026-12-19 |
| medienor | Hourly readings, last per day, includes commitment terms | 2026-11-02 | 2026-12-29 | 58 | 10,150 | none |
| medienor_wayback | Same repository's archive backfill, 8 providers | 2021-03-05 | 2026-11-02 | 268 | 1,258 | sparse; longest 109 days (2022) |
| hlynge | Vast.ai offers (median by country and size) and RunPod | 2026-04-11 | 2026-12-29 | 261 | 8,440 | two single days; RunPod part stops 2026-11-04 |
| toolshed | Cheapest price per provider, 6 providers | 2026-07-23 | 2026-12-29 | 157 | 5,478 | three single days |
| hf_lantern | Daily list prices, 24 providers | 2026-10-27 | 2026-12-29 | 59 | 5,038 | 11-07, 11-08, 12-12, 12-22, 12-23 |
| hf_kingy | 15 providers | 2026-11-28 | 2026-12-22 | 23 | 1,516 | 12-17, 12-19; nothing after 12-22 |
| hf_computemarketprice | Quotes by seller, 11 sellers | 2026-10-29 | 2026-11-17 | 20 | 892 | ends 2026-11-17 |
| fsdl | Hand-kept price table, 18 providers | 2024-02-08 | 2026-12-03 | 15 | 1,374 | 2024-05-20 to 2025-02-24; 2025-07-14 to 2026-04-17 |
| wayback | Monthly archived price pages: Verda (DataCrunch), Nebius, Fluidstack, Voltage Park | 2024-06-15 | 2026-06-10 | 28 | 611 | see below |
| aws_pricelist | AWS price list, us-east-1 and us-west-2, one version a quarter plus latest; on-demand and reserved | 2024-01-01 | 2026-12-01 | 13 | 1,095 | quarterly by design; changes inside a quarter are dated late |
| azure_retail | Azure list prices by region: on-demand, spot, reserved, savings plan | 2026-12-29 | 2026-12-29 | 1 | 1,226 | no history offered |
| gpuhunt | dstack catalogs, 8 providers by region | 2026-12-29 | 2026-12-29 | 1 | 1,742 | only the current version is reachable |
| clore_api | CLORE live marketplace | 2026-12-29 | 2026-12-29 | 1 | 16 | history starts today |
| akash_api | Akash live prices | 2026-12-29 | 2026-12-29 | 1 | 5 | history starts today |

Single-day sources build a series only if the collector is run repeatedly.

### Addresses and licences

| source | Address | Licence or terms |
|---|---|---|
| skypilot | https://github.com/skypilot-org/skypilot-catalog | no licence file found |
| fsdl | https://github.com/the-full-stack/website (docs/cloud-gpus/cloud-gpus.csv) | no licence file found |
| medienor, medienor_wayback | https://github.com/Medienor/gpu-price-tracker | no licence file found |
| hlynge | https://github.com/hlynge/compute-gpu-data | CC BY 4.0 |
| toolshed | https://github.com/toolshedlabs-hash/gpu-price-feed | MIT |
| hf_afhubbard | https://huggingface.co/datasets/afhubbard/gpu-prices | CC BY 4.0 |
| hf_united_compute | https://huggingface.co/datasets/united-compute/gpu-prices | CC BY 4.0 |
| hf_kingy | https://huggingface.co/datasets/kingy-ai/kingy-gpu-rental-prices | CC BY 4.0 |
| hf_computemarketprice | https://huggingface.co/datasets/computemarketprice/gpu-rental-prices | CC BY 4.0 |
| hf_gpurentalprices | https://huggingface.co/datasets/gpurentalprices/gpu-rental-prices | CC BY 4.0 |
| hf_tanod | https://huggingface.co/datasets/tanod/cloud-gpu-list-prices | CC BY 4.0 |
| hf_lantern | https://huggingface.co/datasets/lantern-works/gpu-cloud-prices | CC BY 4.0 |
| wayback | https://web.archive.org (pages nebius.com/prices, datacrunch.io/products, www.fluidstack.io/pricing, www.voltagepark.com/pricing) | pages belong to the providers |
| aws_pricelist | https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/index.json | public price list |
| azure_retail | https://prices.azure.com/api/retail/prices | public API |
| gpuhunt | https://dstack-gpu-pricing.s3.eu-west-1.amazonaws.com/v3/ (described at https://github.com/dstackai/gpuhunt) | licence of the data not checked |
| clore_api | https://api.clore.ai/v1/marketplace | https://clore.ai/terms returned not found |
| akash_api | https://console-api.akash.network/v1/gpu-prices | https://akash.network/terms returned not found |

Sources with no licence found stay private.

## Assumptions to check

- CLORE `on_demand_usd` is read as US dollars per server per day (divided by 24 and by GPU count). This is our
  reading of the response, not a documented fact.
- United Compute prices are per GPU-hour, as its dataset page states.
- GPU form factor (SXM, PCIe, NVL) and A100 memory size appear in the name only when the source says so, or,
  for Azure and AWS machine types, from our own mapping in the code.

## Not collected

- Vast.ai and RunPod directly: their terms forbid automated access
  (https://vast.ai/terms, https://www.runpod.io/legal/terms-of-service). A few test queries were sent to both before
  the terms were read; nothing from them is in the table. Their prices here come from other people's datasets.
- The computemarketprice.com website, which has charts back to 2022: its terms forbid scraping
  (https://computemarketprice.com/terms). Only its published dataset was used.
- Kaggle (needs an account) and paid or plan-limited histories. See `NEEDS_HUMAN.md`.
- gpuhunt: crusoe, daytona, digitalocean, hotaisle, jarvislabs, lium, massedcompute, seeweb and vultr catalogs
  were refused (HTTP 403).
- gpueconomy/cloud-gpu-price-index: an average rather than prices by provider.
- Archived pages in other layouts: 20 of 23 Nebius captures, 3 of 15 DataCrunch, 9 of 12 Fluidstack and 5 of 15
  Voltage Park captures gave no rows. The files are kept for a better parser. Vultr, TensorDock and Crusoe pages
  showed no readable price in a trial, and no other provider pages were tried. Archive coverage is far from complete.
- A separate search for a Zenodo AWS spot-price archive (2022 to 2024) was not done; it is a possible next source.
