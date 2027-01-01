# Executed GPU rental prices (question 17), collected 2026-12-29

No raw values here. Data: `private/values/rentals.csv` and `private/raw/`. Rebuild: `src/executed_rentals.py`.

## Result in one line
Akash is the only source found with dated, executed H100 SXM rentals from 2026-08-01 that needs no account. It is small, and it does not track Ornn (EXPERIMENTS.md E14).

## Sources

| Source | Executed? | Coverage held | H100 transactions per day | Status |
|---|---|---|---|---|
| Akash on-chain leases (public node akash-api.polkachu.com) | Yes: on-chain lease with rate and open/close block | 2026-08-01 to 12-29; H100 SXM on 139 of 151 days; also B300 SXM (28 days), H200 SXM (14 days); no B200 | Median 9 new leases per day, at least 5 on 108 days. Lasting 1 hour or more: median 2, at least 5 on 47 days | Collected |
| SF Compute order book, `/preview/v2/orderbook/fills` | Yes: each fill has time, nodes, price | None | Unknown | Needs an account token; only the last 30 days of fills (NEEDS_HUMAN.md) |
| 500.farm Vast.ai exporter (`gpu-stats`, `offers`) | Not transactions: machines rented now, with count and price median/10th/90th percentile; H100 SXM and B200 included | One snapshot, 2026-12-29 | Stock, not a flow (over 100 H100 SXM shown rented) | Saved; no history endpoint found. Collect hourly from now |
| Clore.ai marketplace API | Partly: has a `rented` flag; price is the current ask, not the agreed one | One snapshot, 2026-12-29 | 1 to 2 rented H100 servers, none SXM by name; no B200 | Saved |
| Nosana job API | Yes (on-chain jobs, fixed market price) | No recent H100 jobs: latest page is from 2025-12 (premium) and 2026-06 (community) | 0 seen in the window | Not used. Page order (newest first) inferred from the cursor |
| gpurentalprices.com SF Compute page | No: last public price | 07-20 to 09-24 | none | Not collected; public prices ended |
| GitHub / Hugging Face snapshot sets | Listings or stock, not transactions | see price_history.md | none | No rented-state history found by search |

## How the Akash rows were built
- Providers reporting H100, H200, B200 or B300 in the Akash console provider list (44); all their leases; kept those opened on or after 2026-08-01.
- GPU model from the order; if the order accepts any model, from the provider's single model. Mixed or unclear cases dropped.
- SXM or PCIe from the order, else from the provider's report.
- Rate: lease price per block, converted with block time, divided by GPU count. It includes CPU, memory and disk.
- All kept leases were priced in dollar-pegged units, so the AKT/USD file (CoinGecko, saved) was not needed.
- `quantity_basis` gives hours open. Filter on it: most H100 leases closed within an hour (about 700 of 2,300 lasted longer).
- Trial-credit orders would be labelled `akash_trial`; none matched a target GPU.

## Cautions
- Thin and concentrated: the five largest tenants placed over half of all orders looked up.
- A few rates are near zero (test or junk leases). Trim before averaging.
- Rates cluster tightly, which may reflect provider price settings more than market clearing.
- Block times before 2026-09-06 are extrapolated (the node has pruned older headers), so those days can be off by a little.
- Leases of providers that dropped out of the console provider list would be missed.
- The same lease is counted once, on its opening day; running stock can be rebuilt from hours open, but leases opened before 08-01 are excluded.

## Routes that failed
- rest.cosmos.directory: bot challenge; not pursued.
- api.akashnet.net: keeps too little block history (leases query works).
- Akash console `/v1/leases`: needs authorisation.
- SF Compute API: bearer token required. Public site showed no price history; its robots file disallows `/api`, which was not requested.
- Web search found no other public transaction feed (io.net, Aethir, Render, Spheron, Hyperbolic).
- web.archive.org: not queried (embargo to 2027-01-05).

## Next
1. SF Compute token (time-limited: the 30-day window rolls).
2. Snapshot 500.farm hourly and Clore with it.
3. Done for all leases (E14, rejected).
