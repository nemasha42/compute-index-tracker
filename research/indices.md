# Compute price indices: inventory

All facts retrieved 2026-12-28 from the URLs shown. 'Not found' means we looked and saw nothing. Terms verdicts are a plain reading, not legal advice. Methodology summaries are in `research/methodology/`.

## Summary

| id | Latest value seen | Terms verdict |
|---|---|---|
| silicondata-gpu | not reproduced (publisher terms) | prohibited |
| silicondata-token | not reproduced (publisher terms) | prohibited |
| silicondata-ram | not reproduced (publisher terms) | prohibited |
| ornn-ocpi | not reproduced (publisher terms) | prohibited |
| ornn-token | not reproduced (publisher terms) | prohibited |
| computedesk-gx | not reproduced (publisher terms) | unclear |
| platts-us-gpu | not reproduced (publisher terms) | prohibited |
| semianalysis-composite | not reproduced (publisher terms) | prohibited |
| semianalysis-h100-1y | not reproduced (publisher terms) | prohibited |
| nativx-coil | no value published | unclear |
| sici-injective | not shown | unclear |
| 06ai-gpu | not reproduced (no licence found) | unclear |
| gpurentalprices-grpi | 2026-12-28: 113.0 | allowed |
| spheron-sgpi | STALE: last fixing 2026-12-11: H100 on-demand 5.77; B300 on-demand 11.9027 | allowed |
| getdeploying-gpu | not reproduced (publisher terms) | prohibited |
| babbage | 2026-12-28: BI-G 1110.6; H100 1472.5; B200 1400.6; BI-T 1034.6 | allowed |
| computingpower-median | not reproduced (publisher terms) | prohibited |
| priceofcompute | not found | unclear |
| aimultiple-gpu | not reproduced (publisher terms) | prohibited |
| rillor-rci | no value visible | unclear |
| benchlm-token | 2026-12: frontier 21.3 (USD 8.00 blended); mid 41.7; budget 61.2 | allowed |
| mpw-llm | 2026-12-28: 4.84 | allowed |
| gradually-llm | not reproduced (licence covers the chart only) | unclear |
| stci | frozen 2026-03-06; value not recorded | allowed |

## What can be collected automatically

- Allowed: gpurentalprices-grpi (CC BY 4.0), spheron-sgpi (CC BY 4.0, stale), mpw-llm (with attribution), stci (MIT, frozen).
- Allowed with a limit: benchlm-token (non-commercial only), babbage (data dated through 2026-12-31 only).
- Terms silent or unclear, orchestrator decides: 06ai-gpu, gradually-llm, sici-injective and rillor-rci (the last two show no values). computedesk-gx is unclear but leans prohibited: do not collect without permission.
- Do not collect: Silicon Data, Ornn, SemiAnalysis, Platts, AIMultiple, ComputingPower, GetDeploying HTML.
- No index that a futures contract settles on can be collected. Silicon Data (CME GPU1 and GPU2) and Ornn (ICE HPR and BKL, Kalshi, Polymarket) prohibit it. Compute Desk (Nodal, Architect AX, American Innovation Exchange, PM MTF) is unclear, leaning no. NATIVX COIL publishes no values. See `contracts.md`.

## Detail

### Silicon Data GPU Rental Index series (`silicondata-gpu`)

- Publisher: Silicon Data
- Measures: Rental price of a GPU hour, neocloud and hyperscaler series
- Unit: USD/GPU-hour
- Frequency: daily
- Coverage: H100, H200, A100, B200, B300, MI300X (hyperscaler series for H100, A100)
- Public page: Silicon Data, "GPU Rental Index Methodology" page, retrieved 2026-12-28 (no link: publisher terms)
- Delivery: static HTML tables
- robots.txt: allows all
- Terms verdict: prohibited
- Terms page: Silicon Data, "Terms of Use" page, retrieved 2026-12-28 (no link: publisher terms)
- Relevant terms: No copying, distributing, posting or linking without written consent; no storage of content in a database or retrieval system without consent; personal non-commercial download only. Collect: no. Republish: no.
- History: about 30 days public; full history paid (17 series)
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect. Trap: the FAQ 'current price' text on product pages is stale and differs from the tables. Bloomberg SDH100RT, SDA100RT, SDB200RT.
- Retrieved: 2026-12-28

### Silicon Data LLM Token Expenditure Index (`silicondata-token`)

- Publisher: Silicon Data
- Measures: Usage-weighted price paid per million tokens
- Unit: USD/Mtok
- Frequency: daily
- Coverage: not GPU-specific
- Public page: Silicon Data, "LLM Token Expenditure Index (SDLLMTK)" page, retrieved 2026-12-28 (no link: publisher terms)
- Delivery: static HTML
- robots.txt: allows all
- Terms verdict: prohibited
- Terms page: Silicon Data, "Terms of Use" page, retrieved 2026-12-28 (no link: publisher terms)
- Relevant terms: No copying, distributing, posting or linking without written consent; no storage of content in a database or retrieval system without consent; personal non-commercial download only. Collect: no. Republish: no.
- History: about 30 days public
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect.
- Retrieved: 2026-12-28

### Silicon Data RAM Index (`silicondata-ram`)

- Publisher: Silicon Data
- Measures: Wholesale spot price of GDDR6 (component cost)
- Unit: USD/GB
- Frequency: daily 16:00 UTC
- Coverage: GDDR6 memory
- Public page: Silicon Data, "GDDR6 Spot Price Index | RAM Index" page, retrieved 2026-12-28 (no link: publisher terms)
- Delivery: static HTML
- robots.txt: allows all
- Terms verdict: prohibited
- Terms page: Silicon Data, "Terms of Use" page, retrieved 2026-12-28 (no link: publisher terms)
- Relevant terms: No copying, distributing, posting or linking without written consent; no storage of content in a database or retrieval system without consent; personal non-commercial download only. Collect: no. Republish: no.
- History: about 30 days public
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect.
- Retrieved: 2026-12-28

### Ornn Compute Price Index (OCPI) (`ornn-ocpi`)

- Publisher: Ornn Data LLC
- Measures: Executed on-demand GPU rental price
- Unit: USD/GPU-hour
- Frequency: hourly; daily settlement 12:00 AM ET
- Coverage: H100, H200, B200, B300, A100 SXM4, RTX PRO 6000, GB200, GB300
- Public URL: https://data.ornn.com/
- Delivery: JavaScript app and API
- robots.txt: allows / and some /api/public-index paths; other /api/ disallowed
- Terms verdict: prohibited
- Terms URL: https://data.ornn.com/terms
- Relevant terms: Section 3 bans scraping, systematic collection, historical datasets, publishing on a website or dashboard and derivative indices; robots other than search indexing are banned. Section 6A allows only limited non-systematic quoting of one value for a date with a link and 'Source: Ornn Data LLC'. Collect: no. Republish: no, beyond that narrow quotation.
- History: free tier: latest plus 3 months (not used)
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect. ICE futures, Kalshi and Polymarket contracts reference it. Bloomberg ORNNH100, ORNNB200.
- Retrieved: 2026-12-28

### Ornn Token Price Index (OTPI) (`ornn-token`)

- Publisher: Ornn Data LLC
- Measures: Blended paid-inference token price per lab
- Unit: USD/Mtok
- Frequency: daily
- Coverage: not GPU-specific
- Public URL: https://data.ornn.com/
- Delivery: JavaScript app
- robots.txt: as for OCPI
- Terms verdict: prohibited
- Terms URL: https://data.ornn.com/terms
- Relevant terms: Section 3 bans scraping, systematic collection, historical datasets, publishing on a website or dashboard and derivative indices; robots other than search indexing are banned. Section 6A allows only limited non-systematic quoting of one value for a date with a link and 'Source: Ornn Data LLC'. Collect: no. Republish: no, beyond that narrow quotation.
- History: not found
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect. Bloomberg ORNNTOKA, ORNNTOKO.
- Retrieved: 2026-12-28

### Compute Desk / GX US GPU Rental indices (DESKH100, H200, B200, B300) (`computedesk-gx`)

- Publisher: Compute Desk (owner), General Index (administrator)
- Measures: US 1-year reserved GPU rental price
- Unit: USD/GPU-hour
- Frequency: US business days, 16:30 New York
- Coverage: H100, H200, B200, B300
- Public URL: https://www.computedesk.com/indexes/h100
- Delivery: static HTML with 90-day charts
- robots.txt: allows (sitemap only)
- Terms verdict: unclear
- Terms URL: https://www.general-index.com/terms-conditions
- Relevant terms: Compute Desk has no terms page. General Index terms limit GX data to personal non-commercial use and ban copying, downloading, creating indices, reverse-engineering and analysing GX data. Even private analysis therefore needs a licence that covers it. Collect: unclear, leaning no. Republish: no without permission.
- History: 90 days shown; series start 2024-04-01 (H100) to 2025-11-03 (B300)
- Latest seen: not reproduced (publisher terms)
- Collection notes: Per-GPU pages at /indexes/<h100|h200|b200|b300>. Treat as not collectable until permission is given.
- Retrieved: 2026-12-28

### Platts US GPU Compute price assessments (`platts-us-gpu`)

- Publisher: S&P Global Energy
- Measures: Assessed US GPU rental and per-output-token prices
- Unit: USD/GPU-hour; USD/M output tokens
- Frequency: daily 13:30 CT
- Coverage: H100, H200, B200, B300 SXM
- Public URL: https://press.spglobal.com/2026-12-01-S-P-Global-Energy-launches-Platts-US-GPU-Compute-price-assessments-to-improve-market-transparency
- Delivery: values are subscriber-only; only a press release is public
- robots.txt: spglobal.com returns 403 for robots.txt
- Terms verdict: prohibited
- Terms URL: not found
- Relevant terms: Subscription product (Platts Market Data). No public values to collect or republish.
- History: subscribers only; launched 2026-12-01
- Latest seen: not reproduced (publisher terms)
- Collection notes: Nothing to parse.
- Retrieved: 2026-12-28

### SemiAnalysis GPU Spot-Contract Composite Indices (`semianalysis-composite`)

- Publisher: SemiAnalysis
- Measures: Blended spot and contract GPU rental price
- Unit: USD/GPU-hour
- Frequency: hourly
- Coverage: H100, A100, B200
- Public URL: https://gpu-index.semianalysis.com/
- Delivery: JavaScript-loaded values
- robots.txt: no robots.txt (404)
- Terms verdict: prohibited
- Terms URL: https://semianalysis.com/terms-and-conditions/
- Relevant terms: Terms ban systematic or automated collection and reproduction. Collect: no. Republish: no.
- History: not found
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect. Bloomberg SAH100SC.
- Retrieved: 2026-12-28

### SemiAnalysis H100 1-year contract price index (`semianalysis-h100-1y`)

- Publisher: SemiAnalysis
- Measures: Survey-based 1-year H100 contract price (25th-75th percentile)
- Unit: USD/GPU-hour
- Frequency: monthly
- Coverage: H100
- Public URL: https://gpu-index.semianalysis.com/
- Delivery: JavaScript and reports
- robots.txt: no robots.txt (404)
- Terms verdict: prohibited
- Terms URL: https://semianalysis.com/terms-and-conditions/
- Relevant terms: Terms ban systematic or automated collection and reproduction. Collect: no. Republish: no.
- History: launched 2026-04-02
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect.
- Retrieved: 2026-12-28

### NATIVX COIL (`nativx-coil`)

- Publisher: NATIVX with ICE
- Measures: Energy-normalised compute and connectivity
- Unit: COIL (1 COIL reported as 20 kWh attested IT energy)
- Frequency: not found
- Coverage: not GPU-specific
- Public URL: https://s2.q4cdn.com/154085107/files/doc_news/ICE-and-NATIVX-to-Launch-Energy-Normalized-Compute-Futures-Contracts-2026.pdf
- Delivery: announcement only
- robots.txt: nativx.com is a parked domain (403)
- Terms verdict: unclear
- Terms URL: not found
- Relevant terms: No index page or terms found.
- History: none
- Latest seen: no value published
- Collection notes: Announced 2026-07-01; futures planned subject to regulation. ir.theice.com returns 403.
- Retrieved: 2026-12-28

### Super Intelligence Compute Index (SICI) (`sici-injective`)

- Publisher: Injective / LO:TECH
- Measures: Fixed-weight GPU basket, rebased to 100
- Unit: index (100 = 2026-07-22)
- Frequency: hourly; daily fixing 19:00 UTC
- Coverage: H100 40%, B200 25%, H200 15%, A100 10%, RTX 4090 10%
- Public URL: https://injective.com/blog/super-intelligence-compute-index
- Delivery: announcement page; values not shown
- robots.txt: allows
- Terms verdict: unclear
- Terms URL: https://injective.com/terms-of-use
- Relevant terms: No scraping clause found. Silent on republishing.
- History: not public
- Latest seen: not shown
- Collection notes: Live since 2026-10-26.
- Retrieved: 2026-12-28

### 06.ai GPU Compute Price Index (`06ai-gpu`)

- Publisher: 06.ai
- Measures: Trimmed-mean GPU rental price by tenor
- Unit: USD/GPU-hour
- Frequency: 6 collections a day; daily fixing 16:00 UTC
- Coverage: H100, H200, B200, B300, GB200, A100, MI300X, L40S, RTX PRO 6000
- Public URL: https://06.ai/trackers/gpu-compute-price-index/
- Delivery: CSV downloads
- robots.txt: no robots.txt (404)
- Terms verdict: unclear
- Terms URL: not found
- Relevant terms: No licence or terms page found; CSV downloads are offered openly.
- History: daily fixings from 2026-10-26
- Latest seen: not reproduced (no licence found)
- Collection notes: https://06.ai/data/gpu-index-latest.csv and https://06.ai/data/gpu-index-daily.csv
- Retrieved: 2026-12-28

### GPU Rental Price Index (GRPI) (`gpurentalprices-grpi`)

- Publisher: gpurentalprices.com
- Measures: Matched-offer index of on-demand GPU rental prices
- Unit: index (100 = 2026-07-05)
- Frequency: daily
- Coverage: 37 GPUs including H100, H200, B200
- Public URL: https://gpurentalprices.com/gpu-price-index
- Delivery: CSV and JSON endpoints
- robots.txt: allows all (comment says data is CC BY 4.0)
- Terms verdict: allowed
- Terms URL: https://gpurentalprices.com/data
- Relevant terms: CC BY 4.0: collect and republish with attribution.
- History: daily from 2026-07-05
- Latest seen: 2026-12-28: 113.0
- Collection notes: https://gpurentalprices.com/gpu-price-index-monthly.csv, /api/price-index.json (about 21 MB, per-GPU daily medians), /api/grpi-constituents.json
- Retrieved: 2026-12-28

### Spheron GPU Price Index (SGPI) (`spheron-sgpi`)

- Publisher: Spheron (Beta360 Pte Ltd)
- Measures: Provider-weighted median on the Spheron marketplace, on-demand and spot
- Unit: USD/GPU-hour
- Frequency: daily 13:00 America/Los_Angeles
- Coverage: B300, B200, H200, H100, A100 80GB, RTX PRO 6000, RTX 5090
- Public URL: https://www.spheron.network/gpu-price-index/
- Delivery: CSV and JSON files
- robots.txt: allows these paths; disallows /api/
- Terms verdict: allowed
- Terms URL: https://www.spheron.network/gpu-price-index/
- Relevant terms: Index page states CC BY 4.0: collect and republish with attribution. The publisher runs the marketplace measured.
- History: from 2026-12
- Latest seen: STALE: last fixing 2026-12-11: H100 on-demand 5.77; B300 on-demand 11.9027
- Collection notes: https://www.spheron.network/gpu-price-index/data/index.csv and /data/latest.json
- Retrieved: 2026-12-28

### GetDeploying GPU price trends (`getdeploying-gpu`)

- Publisher: getdeploying.com
- Measures: Median of provider medians, on-demand
- Unit: USD/GPU-hour
- Frequency: weekly
- Coverage: 126 GPU models tracked; H100 and others
- Public URL: https://getdeploying.com/gpu-price-trends
- Delivery: static HTML
- robots.txt: allows this path; disallows /api/ and terms pages
- Terms verdict: prohibited
- Terms URL: https://getdeploying.com/terms
- Relevant terms: Terms ban scraping the site. Separate dataset files under /dataset are CC BY 4.0, but the licence grants no extra automated access. Collect HTML: no.
- History: weekly series
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not scrape. Dataset access needs permission.
- Retrieved: 2026-12-28

### Babbage Index (`babbage`)

- Publisher: babbageindex.com
- Measures: Basket of public list prices for GPUs and tokens
- Unit: index (1000 = 2026-05-10)
- Frequency: daily
- Coverage: H100, A100, B200, H200
- Public URL: https://www.babbageindex.com/
- Delivery: static HTML; history API disallowed
- robots.txt: allows pages; disallows /api/
- Terms verdict: allowed
- Terms URL: https://www.babbageindex.com/methodology
- Relevant terms: CC BY 4.0 for data dated through 2026-12-31 only. From 2027-01-01 treat as unclear.
- History: from 2026-05; history API not usable
- Latest seen: 2026-12-28: BI-G 1110.6; H100 1472.5; B200 1400.6; BI-T 1034.6
- Collection notes: Stop automated storage of values dated 2027-01-01 or later until the licence is re-read.
- Retrieved: 2026-12-28

### ComputingPower.org median GPU prices (`computingpower-median`)

- Publisher: computingpower.org
- Measures: Median listed on-demand price
- Unit: USD/GPU-hour
- Frequency: irregular
- Coverage: H100, H200, B200, A100 80GB, B300
- Public URL: https://computingpower.org/
- Delivery: static HTML and JSON file
- robots.txt: allows
- Terms verdict: prohibited
- Terms URL: https://computingpower.org/terms
- Relevant terms: No scraping or systematic harvesting without written permission.
- History: not found
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect.
- Retrieved: 2026-12-28

### Price of Compute indices (`priceofcompute`)

- Publisher: priceofcompute.com
- Measures: not found
- Unit: not found
- Frequency: not found
- Coverage: not found
- Public URL: https://priceofcompute.com/indices
- Delivery: no response
- robots.txt: allows
- Terms verdict: unclear
- Terms URL: not found
- Relevant terms: Not read: pages timed out.
- History: not found
- Latest seen: not found
- Collection notes: Three timeouts on 2026-12-28.
- Retrieved: 2026-12-28

### AIMultiple Cloud GPU Rental Price Index (`aimultiple-gpu`)

- Publisher: AIMultiple
- Measures: Lowest listed price per model, median by generation
- Unit: USD/GPU-hour
- Frequency: monthly observations
- Coverage: 17 GPU models
- Public URL: https://aimultiple.com/gpu-index
- Delivery: HTML with charts
- robots.txt: allows
- Terms verdict: prohibited
- Terms URL: https://aimultiple.com/terms-of-service
- Relevant terms: Personal use only. Collect: no. Republish: no.
- History: monthly
- Latest seen: not reproduced (publisher terms)
- Collection notes: Do not collect.
- Retrieved: 2026-12-28

### Rillor Compute Index (RCI) (`rillor-rci`)

- Publisher: Rillor
- Measures: Rental price, availability, hardware price and rent-to-value series
- Unit: USD/GPU-hour; %; USD/system; ratio
- Frequency: fixed schedule, time not stated
- Coverage: multiple GPU classes
- Public URL: https://rillor.com/markets/compute-index
- Delivery: HTML; values not shown
- robots.txt: allows
- Terms verdict: unclear
- Terms URL: https://rillor.com/terms
- Relevant terms: No scraping or reuse clause found.
- History: not found
- Latest seen: no value visible
- Collection notes: Methodology v1.1; series withheld until publication rules are met.
- Retrieved: 2026-12-28

### BenchLM Token Price Index (`benchlm-token`)

- Publisher: BenchLM
- Measures: Median LLM list price by tier
- Unit: index (100 = 2023-03); USD/Mtok
- Frequency: monthly
- Coverage: not GPU-specific
- Public URL: https://benchlm.ai/token-price-index
- Delivery: JSON file
- robots.txt: allows /data/; disallows /api/
- Terms verdict: allowed
- Terms URL: https://benchlm.ai/terms
- Relevant terms: CC BY-NC 4.0: non-commercial collection and republication with attribution; commercial use needs a licence (Data Commercial, USD 149 a month).
- History: monthly from 2023-03 (46 months)
- Latest seen: 2026-12: frontier 21.3 (USD 8.00 blended); mid 41.7; budget 61.2
- Collection notes: https://benchlm.ai/data/price-index.json
- Retrieved: 2026-12-28

### ModelPriceWatch LLM Price Index (`mpw-llm`)

- Publisher: modelpricewatch.com
- Measures: Equal-weight mean of 10 flagship model list prices
- Unit: USD/Mtok
- Frequency: each site build
- Coverage: not GPU-specific
- Public URL: https://modelpricewatch.com/price-index/
- Delivery: HTML and JSON endpoint
- robots.txt: allows (content-signals)
- Terms verdict: allowed
- Terms URL: https://modelpricewatch.com/price-index/methodology/
- Relevant terms: Site invites citation with attribution and a link; dataset free and CORS-open.
- History: from 2026-02 (reconstructed before 2026-06-25)
- Latest seen: 2026-12-28: 4.84
- Collection notes: https://modelpricewatch.com/api/v1/price-index-levels.json (as-published, not restated)
- Retrieved: 2026-12-28

### gradually.ai LLM Price Index (`gradually-llm`)

- Publisher: gradually.ai
- Measures: Popularity-weighted LLM token price
- Unit: USD/Mtok
- Frequency: daily
- Coverage: not GPU-specific
- Public URL: https://www.gradually.ai/en/llm-price-index/
- Delivery: static HTML table
- robots.txt: allows page; disallows /api/
- Terms verdict: unclear
- Terms URL: not found
- Relevant terms: CC BY 4.0 is stated for the chart only; nothing covers the table data.
- History: from 2022-09 (reconstructed)
- Latest seen: not reproduced (licence covers the chart only)
- Collection notes: Table columns: date, index level, USD/Mtok, basis.
- Retrieved: 2026-12-28

### Standard Token Cost Index (STCI) (`stci`)

- Publisher: jeremylongshore (GitHub)
- Measures: Standard token cost
- Unit: not found
- Frequency: stopped
- Coverage: not GPU-specific
- Public URL: https://github.com/jeremylongshore/stci-standard-inference-token-cost-index
- Delivery: repository files
- robots.txt: GitHub repository; use git or raw files
- Terms verdict: allowed
- Terms URL: https://github.com/jeremylongshore/stci-standard-inference-token-cost-index
- Relevant terms: MIT licence.
- History: frozen at 2026-03-06
- Latest seen: frozen 2026-03-06; value not recorded
- Collection notes: Inactive; historical interest only.
- Retrieved: 2026-12-28

## Other items seen, not inventoried as indices

- Kalshi compute contracts and their implied forward curve (derived from Ornn); OKX GPU perpetual index (mix of Ornn, a Lighter oracle and its own price); Lighter H100 oracle. Source: https://www.coinperps.com/learn/gpu-compute-perps-explained. Not researched in depth.
- A third-party comparison: https://rillor.com/insights/gpu-rental-price-indexes-compared/report
- Flopper: no index found.
- CCIR (https://ccir.io/) also publishes daily GPU rental and term rates beside its GPU debt tracker. Found during the Phase 1 review; methodology and terms not yet captured.

## Research conduct notes

- Ornn pages and the methodology PDF were fetched before Ornn's terms were read, and those terms restrict automated access. No further Ornn requests were made after reading them.
- getdeploying.com/terms was fetched once although its robots.txt disallows that path.
- Silicon Data pages carry 'Ask AI for a summary' links with pre-written favourable prompts. They were treated as page content and ignored.

## Needs a human

1. Platts: buy or use an existing S&P Global subscription to see values. To read the method, open https://www.spglobal.com/content/dam/spglobal/ci/en/documents/platts/en/our-methodology/methodology-specifications/electric-power/us-gpu-compute-pricing.pdf in a browser and save it under methodology/platts-us-gpu/.
2. Silicon Data: ask in writing for consent or a data licence covering storage and republication.
3. Ornn: ask data@ornn.com for written consent. Decide whether to delete the local Ornn originals, and whether consent can be obtained to publish a methodology summary (full drafts are kept locally in logs/).
4. SemiAnalysis: ask for written permission.
5. Compute Desk and General Index: ask for permission to collect, analyse and republish DESK values. Also ask whether their customer licences cover analysis such as basis and hedge calculations.
6. AIMultiple and ComputingPower.org: ask for written permission if their values are wanted.
7. BenchLM: buy a commercial licence if the tracker is or becomes commercial.
8. Babbage: after 2026-12-31, re-read the licence or ask the publisher before storing newer data.
9. NATIVX COIL: open the ICE announcement at https://ir.theice.com/press/news-details/2026/ICE-and-NATIVX-to-Launch-Energy-Normalized-Compute-Futures-Contracts/default.aspx in a browser and ask ICE or NATIVX for the index methodology.
10. Price of Compute: check in a browser whether the site is up.
11. GetDeploying: ask how the CC BY 4.0 dataset files may be downloaded automatically.
12. GetDeploying: note that https://getdeploying.com/terms was fetched once on 2026-12-28 despite its robots.txt disallowing that path. The site must not be fetched again automatically.
13. Silicon Data: its terms also bar posting links without consent; decide whether the citation links here may stay.
