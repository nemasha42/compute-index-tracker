# Silicon Data GPU Rental Index: evidence on the calculation

Series: SDH100RT, SDA100RT, SDB200RT. Publisher: Silicon Data (Silicon Derivatives Inc.).
All retrievals 2026-12-29 unless stated. Statements are paraphrased; short quotes are marked.
Saved copies are under `private/documents/silicondata/` (hashes in the appendix). No index values appear here; they are in `private/values/`.

Terms note: the publisher's terms (https://www.silicondata.com/terms-of-use, saved as `sd_terms.html`) forbid copying, redistribution, reverse engineering and storing content "in a database or retrieval system" without written consent. The methodology PDF footer limits it to customer use. The owner should know this.

## 1. What is not public
- Provider names or the provider list: not public. The governance document says the list is confidential and available to regulators.
- Numeric adjustment factors, econometric model form and parameters: not public.
- Provider weights: not public (only the rules in section 4).
- Patent filings: not found (web search only).
- Hyperscaler, H200, B300 and MI300X have published values but less documentation than the three tickers.

## 2. Methodology document
Source: https://www.silicondata.com/documents/silicon-data-index-methodology.pdf and https://www.silicondata.com/products/silicon-index/methodology ("Updated August 27, 2026"). The PDF text is identical in Wayback captures of 2026-09-11, 2026-10-12 and 2026-12-09 (https://web.archive.org/web/20260911080447/https://www.silicondata.com/documents/silicon-data-index-methodology.pdf and the two later timestamps 20261012220248, 20261209012200). No earlier capture was found.
- More than 10,000 records a day from more than 40 providers.
- Unit price = total rental price / (number of GPUs x hours).
- Filtering: invalid records dropped; day-over-day anomalies reviewed by hand; outliers removed with historical bands that move over time.
- Basis adjustment factors: rental type (on-demand, reserved, spot), country, CPU (Intel, AMD, other), GPU variant (SXM, PCIe).
- Each provider's records are averaged; Index(t) = sum over providers of w_j(t) x P_j(t); w reflects "market relevance".
- Model recalibrated weekly. Validation by ranges for each provider and GPU variant. Material changes are announced.

## 3. Governance, methodology and control framework
Source: https://www.silicondata.com/documents/silicon-data-index-governance.pdf, dated December 15th, 2026 (`sd_governance.pdf`, SHA-256 ea7a98ca...).
- SDH100RT and SDB200RT cover neocloud providers only; hyperscalers excluded. Controls also cover A100, H200, B300 and MI300X.
- Publication 21:00 UTC in the overview; section 2 says 19:00 UTC (internal inconsistency).
- Inputs: executed transactions and executable listings. Excluded: static rate cards, aggregator feeds, promotional or trial prices, unverified hardware.
- AdjustedPrice = RawUnitPrice + BasisAdjustment (additive), from a deterministic econometric model against a U.S. on-demand reference configuration; adjusts tenor, hardware and geography. Recalibrated weekly, no manual override.
- Tier 1: mean per provider. Tier 2: weighted sum of providers.
- At least 5 providers. New provider needs 90 days of model history and Benchmark Oversight Committee approval.
- Weights static between reviews, "nearly equally" weighted, 20% cap, list and weights reset at least every 3 months.
- Fallback: current data, then carry forward up to 30 days, then model-derived; after 30 days the weight is redistributed equally.
- Screening on four measures per provider and GPU: price level, price change, record count, count change. Daily index moves above 5% are reviewed.
- No retroactive restatement, except foundational changes made before derivative open interest exists (or approved by the committee and exchanges).
- Material change: 14 days notice without open interest; with it, 90 days notice, 30 days comment, 60 days parallel running. Cessation: fewer than 5 providers for 30 days.
- Syntax Data is calculation agent for SDH100RT and SDB200RT. Records kept 5 years (minutes 7).
- The CEO, Carmen Li, is also CEO of Compute Exchange, which is excluded from production.

### 3a. An earlier version of the same document
A third-party repository holds a different, undated version (https://github.com/shivmuru/compute-futures-basis-risk, saved by another agent at `private/documents/shivmuru_repo/silicon-data-index-governance.pdf`, SHA-256 a400723d615063f82d3e60e17fd485b5a1fe356f6a608d70a924ce17aba1360e). Compared with it, the current version: adds the date and a board-level conflicts and information-barrier policy; says calculation "each day" where the earlier says each business day (overview wording differs in places); defines a material change without the earlier ">5% index impact" test and adds consultation; adds emergency and editorial change rules; allows restatement also when the committee and exchanges approve.

## 4. December 2025 method change
- Announcement 251203-1 (announced 2025-12-03, effective 12-04), https://docs.silicondata.com/products/gpu-index-announcements: SDH100RT lowered about 4-6%, SDA100RT raised about 35-40%; a "divisor adjustment" removed; pricing model improved for provider diversity; more providers; new weights; look-back for data gaps; history restated from 2024-09-01; a possible large jump on 2025-03-01 from provider expansion. 251203-2 launched SDB200RT.
- News release 2025-12-05, https://www.silicondata.com/news-room/silicon-data-announces-major-revision-to-a100-h100-rental-indices-launches-first-ever-b200-index-and-introduces-new-hyperscaler-rental-benchmarks: normalisation now covers interconnect type, cluster scale, geography and performance variance; added providers include hyperscalers, neoclouds, regional data centres and GPU platforms; comparisons normalised to on-demand contracts; hyperscaler A100 and H100 indices are portal only.
- Independent check of the restatement: SDH100RT headline values shown on the index page on 2025-10-01, 10-07, 10-15 and 11-14 (Wayback captures) and a press quote for 2025-05-27 are 4% to 7% above the current Bloomberg-export history for the same dates (`private/values/silicondata.csv` against `private/values/literature.csv`). Consistent with the announcement. No pre-revision SDA100RT values were found.
- Wording before the change (Wayback captures of https://www.silicondata.com/products/silicon-index, 2025-10-02): data from cloud providers, colocation markets, brokered cluster sales, private rental platforms and provider reputation; claims over 80% of the global H100 rental market; normalises machine specifications, rental terms, platform performance and geography to a "comparable spot price". By the 2026-04-06 capture the same text says on-demand.
- Since the change: in the dates compared, chart values in page captures from June to December 2026 agree with the Bloomberg export within 0.01 (no revision seen).
- BSIC (`private/documents/papers/bsic_settlement.pdf`, https://bsic.it) also records the restatement, citing the publisher's release.

## 5. Other announcements
Same announcements page.
- 261221-1 (announced 2026-12-21, effective 2027-01-05): H200 pipeline upgrade, history restated from 2026-01-13, +18% to +31%, because incomplete hardware attributes had lowered normalised prices; more providers. H200 values saved now are pre-restatement.
- 260911-1: B300 launched (effective 09-14, history from 2026-04-23). 260630-1: H200 launched (effective 07-15, history from 2026-05-04).

## 6. Documentation and API
- https://docs.silicondata.com/api-reference/gpu_index_api: POST /api/gpu-index/index; GPUs h100, a100, b200, mi300x, h200, b300; index_version neo or hs; history from 2024-09-01. The sample response does not match the current export for the same dates, so treat it as illustrative.
- OpenAPI (https://docs.silicondata.com/api-reference/openapi.json, `docs_openapi.json`): also limited/index (7 days), source-price, dashboard, download and partner provider-list endpoints. All need OAuth2; none called. No example provider values in the spec.
- Index pages embed about 30 days of chart data per series in the page HTML. Page text: standardised for rental term, cluster scale and interconnect.

## 7. Publisher blog and product pages
- https://www.silicondata.com/blog/building-a-robust-gpu-index (2026-03-12): 150,000 verified records a day, 40-50 countries, 50-100 platforms including hyperscalers and marketplaces; data from 2024-09-01; on-demand, spot and 1-60 month reserved; normalised to a standard configuration.
- https://www.silicondata.com/blog/gpu-rental-curves-credit-squeeze-b200-h100 (2026-11-26): executed transactions and executable listings of all contract types, adjusted to an on-demand U.S. equivalent.
- https://www.silicondata.com/blog/gpu-spot-prices-dynamic-pricing-price-discovery (2026-10-21): posted prices combined with transaction data from neocloud partners. A seller named in a spot comparison is not evidence of the index panel.
- https://www.silicondata.com/blog/the-gpu-forward-curve-pricing-the-curve-not-just-the-spot (2026-05-01): term-structure inputs 95% neocloud / 100% hyperscaler; specifications, interconnect and region normalised.
- https://www.silicondata.com/blog/hopper-ampere-gpu-rents-coreweave-repricing (2026-11-16): the Neo index tracks prices "posted by neocloud and other non-hyperscaler providers", not negotiated cluster contracts.
- https://www.silicondata.com/blog/h100-index-may-2026-two-tiers-two-regimes: SDH100RT is the neocloud index; the hyperscaler index is separate by design.
- https://www.silicondata.com/blog/h100-hyperscaler-index-april-2026: hyperscaler on-demand index.
- https://www.silicondata.com/products/silicon-index/... product pages and https://www.silicondata.com/products/index-datasets (Bloomberg tickers; hyperscaler and MI300X portal only); https://www.silicondata.com/products/gpu-pricing-dataset (indices computed from instance-level records).

### Contradictions between publisher statements
- Marketplaces: the 2026-10-20 letter says H100 and B200 inputs include GPU marketplaces, against "neocloud only" in the governance text.
- Listings: governance excludes static rate cards; the 2026-11-16 blog describes posted prices.
- Scope: governance says neocloud only; the March 2026 blog lists hyperscalers and marketplaces among platforms (it may describe the whole dataset); an A100 page captured 2026-08-13 (https://web.archive.org/web/20260813000706/https://www.silicondata.com/products/silicon-index/a100) calls SDA100RT a rate across neocloud and hyperscaler providers.
- Publication time: 21:00 against 19:00 UTC.

## 8. News releases
- 2025-05-20 launch (https://www.silicondata.com/news-room/silicon-data-launches-world-s-first-daily-gpu-rental-index-to-bring-transparency-to-the-ai-infrastructure-economy-copy): SDH100RT, 3.5 million pricing data points; adjusts GPU subtype, location and platform conditions; Kaiko distribution.
- 2025-10-08 dxFeed (news-room, `sd_news-room_*dxfeed*`): H100 and A100 on Refinitiv by end of July 2025.
- 2026-05-12 (https://www.silicondata.com/news-room/cme-group-and-silicon-data-partner-to-launch-first-compute-futures): CME futures based on the on-demand indices, pending review.
- 2026-12-01 IOSCO release (https://www.einpresswire.com/article/959895275/ , `press_iosco.html`): unmodified AT-C 205 opinion from a top-5 accounting firm on H100 and B200 administration as of 2026-09-30; Syntax Data; at least 5 providers, 20% cap, verified inputs, no manual overrides.

## 9. CFTC and NYMEX filings (GPU1, GPU2)
- Product record: https://www.cftc.gov/IndustryOversight/IndustryFilings/TradingOrganizationProducts/62544 (H100 future, pending, review extended to 2027-01-08). B200 record ID: not found.
- Submission 26-370 (2026-08-11), https://www.cftc.gov/filings/ptc/ptc08112615405.pdf and https://www.cftc.gov/filings/ptc/ptc08112615413.pdf: GPU1 rulebook chapter 1045, GPU2 chapter 1047; 730 GPU-hours; tick 0.01 = 7.30 USD; cash settled; 36 monthly contracts; planned start 2026-10-05. Floating price = arithmetic average of the Silicon Data on-demand settlement prices for each business day of the month. Rules 1045102.C and 1047102.C set "Geography: United States". Supplemental market information (Exhibit E) is confidential; no public deliverable analysis.
- Appendix B, https://www.cftc.gov/filings/ptc/ptc08112615406.xlsx: GPU1 reporting level 25, spot-month limit 7,500, single month 15,000, all months 22,500; GPU2 spot 5,500, 11,000, 16,500; deliverable-supply figures 5,475,000 and 4,015,000 units.
- 26-370S, https://www.cftc.gov/filings/ptc/ptc08112615408.pdf: confidentiality request.
- https://www.cftc.gov/filings/documents/2026/orgdcmnymexcompcontr260921.pdf: review extended to 2026-11-09 as "novel or complex"; request for comment 91 FR 54259 (2026-08-21), closed 10-20; see https://www.cftc.gov/PressRoom/PressReleases/9286-26.
- https://www.cftc.gov/filings/documents/2026/orgdcmnymexvolexten261105.pdf: NYMEX extends to 2027-01-08.
- Silicon Data comment letter CFTC-2026-1850-0064, dated 2026-10-20 (https://www.regulations.gov/comment/CFTC-2026-1850-0064; saved by the owner, read 2026-12-31). About its own H100 and B200 indices: once per business day; prices from neocloud providers **and GPU marketplaces**; more than 200 price records from 18-40 providers each day; per GPU-hour; multi-stage error and outlier filtering; basis-adjusted to a benchmark-equivalent contract before provider-level aggregation; weighted average across providers with weight caps; Syntax Data is calculation agent. Recommendations, not statements of its own rule: at least 5 independent providers, none above 20%; transactions plus verified executable listings, static rate cards and unverified aggregators excluded; geographic normalisation and stale-data fallbacks.
- CME advisory 26-274, CME press releases and launch-postponement notice: not retrieved (site blocks automated access).

## 10. Interviews, talks, press, job ads
- https://spectrum.ieee.org/gpu-prices (2025-05-28): more than 30 sources, 3.5 million data points, spot price; normalisation weighs participation, location, data source and other factors; no weights or provider names.
- https://transcripts.captivate.fm/transcript/4b4a11f7-c7e5-4826-84f1-09bfd845e4eb/index.html (undated; guest transcribed as "Carmen Lee"): CPU, RAM and location normalised to a base case; factor contributions estimated and recalibrated periodically; flops-based normalisation rejected.
- https://ai.engineer/talks/laQ8wMysnkk-buying-gpus-should-work-like-buying-stocks: forward rates derived from reservation prices; no index formula.
- https://www.fow.com/insights/silicon-datas-carmen-li-details-practicalities-of-gpu-futures-market (2026-06-17): paywalled after the teaser.
- https://runtimewire.com/article/carmen-li-compute-futures-market-silicon-data-compute-exchange (2026-06-15): no method detail.
- https://blog.barrack.ai/gpu-rental-price-indexes-ornn-silicon-data-december-2026/ (2026-12-19): third-party description; notes weights and executed-trade share are unpublished.
- Careers page (https://www.silicondata.com/careers): only a marketing lead role listed; no method detail.

## 11. Third-party analysis (read by another agent, see `research/literature.md`)
- No paper found reproduces the index.
- Fernandez-Fuertes and Gregoire (https://rubenfernandezfuertes.com/papers/2026/compute-futures) report share of unchanged days: SDA100RT 61.7%, SDH100RT 45.6%, SDB200RT 19.8%.
- Another agent's check of the export: since 2025-12-15, SDH100RT changed on 48 of 50 Mondays against about 27-33 of each other weekday, consistent with (not proof of) weekly recalibration.
- https://github.com/tenzing-lunn/compute-futures-research reports mostly Monday repricing and a 25% jump on 2025-03-01.

## Appendix: saved documents (SHA-256)
| file under private/documents/silicondata/ | SHA-256 | source URL |
|---|---|---|
| cftc_26-370.pdf | a09ce95bd1a5975bc92efddb11996d055ba7f257440fd0582664eb73d8a89876 | https://www.cftc.gov/filings/ptc/ptc08112615405.pdf |
| cftc_26-370S.pdf | 058694bfe47abe312c54ef9f5a72a429a28c79b3fe7b4a916b5152179c89deaf | https://www.cftc.gov/filings/ptc/ptc08112615408.pdf |
| cftc_26-370_appB.xlsx | 42c4ab3d4619eafedf330abd41ef4067b885dea14eb6faa4fdc387f0aa839dd5 | https://www.cftc.gov/filings/ptc/ptc08112615406.xlsx |
| cftc_ext260921.pdf | 9acabc4a2d92c1d804c042ca8c851a1647d02472059ac25d4781e5a6b9f61ff6 | https://www.cftc.gov/filings/documents/2026/orgdcmnymexcompcontr260921.pdf |
| cftc_ext261105.pdf | d764a898bc17ba1af2a4d1c0677b43c2c319916886df939f3ce6599a49513a34 | https://www.cftc.gov/filings/documents/2026/orgdcmnymexvolexten261105.pdf |
| cftc_ptc413.pdf | a09ce95bd1a5975bc92efddb11996d055ba7f257440fd0582664eb73d8a89876 | https://www.cftc.gov/filings/ptc/ptc08112615413.pdf |
| docs_api-key.md | 8b90c00c75971120ddd172fbdea201563b9f828c78c31253c7a27f2509f294b2 | https://docs.silicondata.com/products/api-key.md |
| docs_api-overview.md | 57aefdab258adb81fd7e331fb36ab9fcb01b74b1099e08656af7de2c196c67f0 | https://docs.silicondata.com/products/api-overview.md |
| docs_bulk-download.md | 0f797c8d51203358103ee9073661ad879e557b6629918538ad6ae657755ab4c1 | https://docs.silicondata.com/api-reference/bulk-download.md |
| docs_forward-curve.md | 420e1d5d2ce63688665910982aa9b390c280934589e834d16534e0115d63022f | https://docs.silicondata.com/api-reference/forward-curve.md |
| docs_gpu-index-announcements.md | 943d47d3ca8150d2bc5cf060c96dd76ec94ad5d21609212cc426bff3d482600a | https://docs.silicondata.com/products/gpu-index-announcements.md |
| docs_gpu-index.md | 49bcf83dee4afc23cf5a91c9de4af67b082ad023e0c96195821da89872494564 | https://docs.silicondata.com/products/gpu-index.md |
| docs_gpu_index_api.md | 75078b3fad430850a5a2a7b3914d3b3c2bb91251d2f2aebf197a233838eb6b9d | https://docs.silicondata.com/api-reference/gpu_index_api.md |
| docs_introduction.md | ac7172bd486f1d55290219c34bd868117e45d16679136341c17c687176562e99 | https://docs.silicondata.com/introduction.md |
| docs_mcp.md | cc1eb0a6790c3d4a78f01f555ce8bff2b75ca4dfae8ede97bfdc492087d9c9b6 | https://docs.silicondata.com/products/mcp.md |
| docs_openapi.json | 805e56f14eafcb2960573df469e89b38a96992bd0735affa12e4ac68492cbb20 | https://docs.silicondata.com/api/openapi.json |
| press_aiengineer_talk.html | 7192decdfda10473bf91702c24252d61bceebf313f7a302116c807c490286e29 | https://ai.engineer/talks/laQ8wMysnkk-buying-gpus-should-work-like-buying-stocks |
| press_barrack.html | 1589f7d57388fa35d82482462496051732d9d2cecb2e5577e7795db306bc5146 | https://blog.barrack.ai/gpu-rental-price-indexes-ornn-silicon-data-december-2026/ |
| press_captivate_transcript.html | 8186ca8cd5c0be6ebd729178d1462ab54505a28a6f1c9e49c40ab27c4843daab | https://transcripts.captivate.fm/transcript/4b4a11f7-c7e5-4826-84f1-09bfd845e4eb/index.html |
| press_ccir_comments.html | b064f8d6654c29e76cb536bb78160d0e7dee87108938a1245fdac8f01c70418b | https://ccir.io/research/compute-derivatives-summary-of-public-comments |
| press_ieee_spectrum.html | a8081b55756170b86cf8c8717adc723f14d9b873428cb5d92f8f1426a4fc1995 | https://spectrum.ieee.org/gpu-prices |
| press_iosco.html | be79ab67cdcc4ab1fa82c6f5da7bb6b4c50631fde17f40135cdec5d632fca05a | https://www.einpresswire.com/article/959895275/silicon-data-s-gpu-indices-complete-third-party-iosco-examination-with-clean-opinion |
| press_runtimewire.html | adc517da87ab8da8442cdec5ff26c6ea8982a25a260817c70ea4044182221a00 | https://runtimewire.com/article/carmen-li-compute-futures-market-silicon-data-compute-exchange |
| sd_about-us.html | e3251d8813f311c76a2b02661e4b212e7850df41b4812cac4606481fa8d38c15 | https://www.silicondata.com/about-us |
| sd_blog_anthropic-s1-openai-compute-commitments.html | 759a0f72d1a06d65e2ac4a34485ba26afed2cc6fe378346a5e0690ddeaf2af24 | https://www.silicondata.com/blog/anthropic-s1-openai-compute-commitments |
| sd_blog_b200-rental-price-august-2026-update.html | 27fb4d3afa1b322b87e5ffd4ea3b2b18e0c8577a047c1c4798b7933160f44973 | https://www.silicondata.com/blog/b200-rental-price-august-2026-update |
| sd_blog_b200-rental-price-march-2026-update.html | 704993d32624d799538257e0fdc2788bef29abec656e592fc6fad68e68d295bf | https://www.silicondata.com/blog/b200-rental-price-march-2026-update |
| sd_blog_building-a-robust-gpu-index.html | 1141cb3c89f8392f3ff02c829e193f71a3a818bb31acea5d8a1f72e81152fd4e | https://www.silicondata.com/blog/building-a-robust-gpu-index |
| sd_blog_cash-settled-compute-futures.html | 539dca16db471403ee1948032dead87ff88423fe17a049700e70e9b13137da48 | https://www.silicondata.com/blog/cash-settled-compute-futures |
| sd_blog_compute-provider-guide-arbitrage-reserve-contracts-gpu-futures.html | 375c288da350885935b22b7714f62cb9bae2d4521f6b56df135dd7695eeced8b | https://www.silicondata.com/blog/compute-provider-guide-arbitrage-reserve-contracts-gpu-futures |
| sd_blog_crunch-spread-gpu-rents-token-prices.html | 036c5ca678ac7c10ff24cc70f941ecf1eeaca5e54e46efefac972e495e4666da | https://www.silicondata.com/blog/crunch-spread-gpu-rents-token-prices |
| sd_blog_geography-of-gpu-pricing-a100-vs-h100.html | a14ce59f7f2aec9491f7979d719b802355b539337993f6a3029119495e348bbc | https://www.silicondata.com/blog/geography-of-gpu-pricing-a100-vs-h100 |
| sd_blog_gpu-futures.html | 8d32a6abee89668f0d7357e489d2d5954007a880b5132cfb17ca35793753fc54 | https://www.silicondata.com/blog/gpu-futures |
| sd_blog_gpu-market-dynamics-a100-h100.html | 266dd601bd601790ae066900c7699998a49440d1df552e74cb53ded549dd629f | https://www.silicondata.com/blog/gpu-market-dynamics-a100-h100 |
| sd_blog_gpu-pricing-trends-2026-what-to-expect-in-the-year-ahead.html | 3a08f147b024cda9f2f5ffd7aff977d8cf04ed5f0232288743f92c43d1098fc0 | https://www.silicondata.com/blog/gpu-pricing-trends-2026-what-to-expect-in-the-year-ahead |
| sd_blog_gpu-rental-curves-credit-squeeze-b200-h100.html | e6572346b1fdc202a8c84082788700d9e3ab1a60a6389a5f27f8ca1189dd90dc | https://www.silicondata.com/blog/gpu-rental-curves-credit-squeeze-b200-h100 |
| sd_blog_gpu-rental-pricing-a100-h100-us-regions.html | e81d351b4eeacf9a2b793a37107e2b40787fab18825d8dd7923a8263774995a7 | https://www.silicondata.com/blog/gpu-rental-pricing-a100-h100-us-regions |
| sd_blog_gpu-rents-outrun-forward-curve-h100-b200.html | a970a156e946714436da276dbd472ccf135534b9c8bc998a4d3fe1354fc09fba | https://www.silicondata.com/blog/gpu-rents-outrun-forward-curve-h100-b200 |
| sd_blog_gpu-spot-prices-dynamic-pricing-price-discovery.html | 0b2fde283edbf2bb0a588efc59a8a4d6b0d43224e0ebbbef396f825337fddc3e | https://www.silicondata.com/blog/gpu-spot-prices-dynamic-pricing-price-discovery |
| sd_blog_h100-hyperscaler-index-april-2026.html | 695b811eb595d8fd5fc4fc258a466efd537b22eacb410db02595a58841033f7f | https://www.silicondata.com/blog/h100-hyperscaler-index-april-2026 |
| sd_blog_h100-index-may-2026-two-tiers-two-regimes.html | 65bca853ccaa79c54d625de733ede4b45f96de005381e653aa8cfd25d66ce6f8 | https://www.silicondata.com/blog/h100-index-may-2026-two-tiers-two-regimes |
| sd_blog_h100-price-spike.html | d178b23c54fcac51099565338de2085230e55a7a578e6189c5c7c4d759c0c42a | https://www.silicondata.com/blog/h100-price-spike |
| sd_blog_h100-rental-market-update-september-2025.html | 92ceb13d2295b723523b702ae9a8c2adf8dfeed36247f0b3f0f1edd399b92858 | https://www.silicondata.com/blog/h100-rental-market-update-september-2025 |
| sd_blog_h100-rental-price-over-time.html | 41b86e79354d3766f74f8181d774727cdc74343e89f071db0e4bed8ab66af4e0 | https://www.silicondata.com/blog/h100-rental-price-over-time |
| sd_blog_h100-rental-prices-by-region-q3-2026.html | 15e01df6dfe4a1ac5efbae7a2bbb34b982d63518a952cb528419b7902c05b51e | https://www.silicondata.com/blog/h100-rental-prices-by-region-q3-2026 |
| sd_blog_h200-vs-h100-rental-prices-may-july-2026.html | 047775f5ed6ff6b59214a0c0dd116cc6c2b4c659d7da7c6554dab465de750b82 | https://www.silicondata.com/blog/h200-vs-h100-rental-prices-may-july-2026 |
| sd_blog_hopper-ampere-gpu-rents-coreweave-repricing.html | ff3c9eb947ba09a83b2e0272106cece23103bee0cceafa91db37c68afafa17dd | https://www.silicondata.com/blog/hopper-ampere-gpu-rents-coreweave-repricing |
| sd_blog_iosco-compliance-compute-benchmarks.html | 7332c2a78135bce5e3f59403b23132707f2257626adcca6e8c9a3bc69d4ddaa3 | https://www.silicondata.com/blog/iosco-compliance-compute-benchmarks |
| sd_blog_misconceptions-in-building-the-financial-infrastructure-for-compute.html | 32f31a7c8155c1635f9015699ee2d7fc10d81e14eb488388ca3705062103476e | https://www.silicondata.com/blog/misconceptions-in-building-the-financial-infrastructure-for-compute |
| sd_blog_practitioners-guide-compute-future-hedge-step-by-step.html | 45d3d11648422ee8f315337b59a5a0f7f1601995b1d4813d1957f718fa396980 | https://www.silicondata.com/blog/practitioners-guide-compute-future-hedge-step-by-step |
| sd_blog_the-gpu-forward-curve-pricing-the-curve-not-just-the-spot.html | 2559c4e42407a0f8f31599de2860ee99193e4bd22b037ae3025cb5a36351733a | https://www.silicondata.com/blog/the-gpu-forward-curve-pricing-the-curve-not-just-the-spot |
| sd_careers.html | a3c44f69b406e13fd5369764b03a98ae9f75bc98289ee5dd271b9cd44c4d665c | https://www.silicondata.com/careers |
| sd_careers_quant.html | 69ca3aca1d0793fe51fb671f588654609aed7d044afdab59cf6da3595ed7ccc2 | https://www.silicondata.com/careers/quantitative-analyst |
| sd_docs_sitemap.xml | f8c997713e40182c933cadc37200f1f35b48e5aea6fd538fb6f6f5c707bb838a | https://docs.silicondata.com/sitemap.xml |
| sd_events.html | de2f0d60f77eb0a1191262dfef315d9e65b3a2c671a73673254c797fd974c5da | https://www.silicondata.com/events |
| sd_governance.pdf | ea7a98ca814f6d13f45fd9b7610200f7974dc262e80b144e60b60799af51f2ce | https://www.silicondata.com/documents/silicon-data-index-governance.pdf |
| sd_index.html | b9503647527b1af035254c823ffeb25631d39dbf921abc3344dc981ff9ed0445 | https://www.silicondata.com/products/silicon-index |
| sd_index_a100.html | fc31cdd959e0ea8664cf9c5a3e1a66adbc91cf8da32f5212c68a7fc27410eeac | https://www.silicondata.com/products/silicon-index/a100 |
| sd_index_b200.html | b491ba0135e55c13611b2c717010523930422ef36297a24a705e589197bc32c6 | https://www.silicondata.com/products/silicon-index/b200 |
| sd_index_b300.html | deffd97be407d4e35cf43548713d5a3332c0efe93649d34f2b0cf7a30a233c25 | https://www.silicondata.com/products/silicon-index/b300 |
| sd_index_h100.html | 3f2a6201c4288395c6110766e43547084d9c42c71dee5afa9c07d266f8914565 | https://www.silicondata.com/products/silicon-index/h100 |
| sd_index_h200.html | 9a847641f2eb2dd422db09f71ad6765adf9b022934daa07284eeed3e73265305 | https://www.silicondata.com/products/silicon-index/h200 |
| sd_index_mi300x.html | 1a2a22772072e6c628f5021e266082f874d40b9c9964158d449f20bf03823b85 | https://www.silicondata.com/products/silicon-index/mi300x |
| sd_market-research.html | 3aff5d47a02aa084170017f59a37760df0d645aa1de97b8298e654a7065f6d8d | https://www.silicondata.com/market-research |
| sd_media.html | 7b9c98fa3caf763509c5045f4b92710d69e9c5d57778cf6f658fc5394679ac71 | https://www.silicondata.com/media |
| sd_methodology.html | bccdebe9ff5bb273fbf63323328c148eb317db8f2ef9a5424d392b6959096a34 | https://www.silicondata.com/products/silicon-index/methodology |
| sd_methodology.pdf | 4f705a1439c06caea5a29b2efaf234c422735a4cfddd6009ab8b2a62d8d18306 | https://www.silicondata.com/documents/silicon-data-index-methodology.pdf |
| sd_news-room_bank-of-america-and-citi-invest-in-silicon-data.html | 32b4e138b446e1e043d599f4f31e6fc4b288cf58f76b1f6e9ce81cecb176f4ab | https://www.silicondata.com/news-room/bank-of-america-and-citi-invest-in-silicon-data |
| sd_news-room_cme-group-and-silicon-data-partner-to-launch-first-compute-futures.html | 9bf7296b2ac5ae902e0feb97206d516d916cece6ee80e36e9e29db908bb19d0c | https://www.silicondata.com/news-room/cme-group-and-silicon-data-partner-to-launch-first-compute-futures |
| sd_news-room_silicon-data-announces-major-revision-to-a100-h100-rental-indices-launches-first-ever-b200-index-and-introduces-new-hyperscaler-rental-benchmarks.html | c1157cfb8f84dd03498e7f9fe419fa7277cf14a5cdcc8d0f4c17bc572b7a054b | https://www.silicondata.com/news-room/silicon-data-announces-major-revision-to-a100-h100-rental-indices-launches-first-ever-b200-index-and-introduces-new-hyperscaler-rental-benchmarks |
| sd_news-room_silicon-data-launches-world-s-first-daily-gpu-rental-index-to-bring-transparency-to-the-ai-infrastructure-economy-copy.html | d8a82c1979ab0d43852c6fbc11c0323aca5ec8dce497d1680f8bde8a54c457a6 | https://www.silicondata.com/news-room/silicon-data-launches-world-s-first-daily-gpu-rental-index-to-bring-transparency-to-the-ai-infrastructure-economy-copy |
| sd_news-room_silicon-data-partners-with-dxfeed-to-expand-gpu-index-coverage-on-refinitiv-driving-vital-transparency-in-ai-infrastructure-markets.html | 1d4022ceb0ba3e1a71cc1da5dc7174090f0ec5f3a730d8cde84c7db032e8e542 | https://www.silicondata.com/news-room/silicon-data-partners-with-dxfeed-to-expand-gpu-index-coverage-on-refinitiv-driving-vital-transparency-in-ai-infrastructure-markets |
| sd_news-room_silicon-data-raises-30-5-million-series-a.html | 5ee9a258b3dc0e6c5fb867e6308b4658201915b25a42f664676e9570b80a1a41 | https://www.silicondata.com/news-room/silicon-data-raises-30-5-million-series-a |
| sd_news-room_silicon-data-secures-4-7m-in-seed-funding-and-expands-compute-industry-data-product-suite.html | 689a4daa9b2cbd85eb1a0bd1a892725bb76fd1a2deb0e556d0327dd0a514389b | https://www.silicondata.com/news-room/silicon-data-secures-4-7m-in-seed-funding-and-expands-compute-industry-data-product-suite |
| sd_news-room_silicon-data-unveils-first-gpu-forward-curve.html | b52e06a2860e85c9278e715c05e330bb2110eb56a0cbb076b40ca6622b6348e5 | https://www.silicondata.com/news-room/silicon-data-unveils-first-gpu-forward-curve |
| sd_products_forward-curve.html | e14976b8f732e088ba231461be0219981038944529ebccb39457ac95bd453c2c | https://www.silicondata.com/products/forward-curve |
| sd_products_gpu-pricing-dataset.html | 43337a238671d2fd9ed2bb88996118250935e33fe3cc8cc39051a3850056daf8 | https://www.silicondata.com/products/gpu-pricing-dataset |
| sd_products_index-datasets.html | e8fffa6ec1becbc23f331de05d114116e3e4cc62f3be10703ad5b193e4ef4190 | https://www.silicondata.com/products/index-datasets |
| sd_products_silicon-index.html | b9503647527b1af035254c823ffeb25631d39dbf921abc3344dc981ff9ed0445 | https://www.silicondata.com/products/silicon-index |
| sd_resources.html | 5368bfe196a31776c0559290b14c74721acbc16579744a5b646441dc5abfa41f | https://www.silicondata.com/resources |
| sd_sitemap.xml | fca819a2b7ff3d03e03193797a11755e8112fb3c2c53be0d9567a8344bd27c49 | https://www.silicondata.com/sitemap.xml |
| sd_terms.html | 8f1c771cbba95bc16aecdeba9fc9e26beac8f6c3bee6d6ced388a33cb44bae55 | https://www.silicondata.com/terms-of-use |
| sd_use-cases_claude-model-launches-vs-nvidia-h100-rental-prices.html | 987e3e594e4d075035017312ed6ed3c0704d42ef3f477aaaea5c4513c25a40c6 | https://www.silicondata.com/use-cases/claude-model-launches-vs-nvidia-h100-rental-prices |
| sd_use-cases_h100-gpu-market-value-trends.html | f466da995fe113453824b451a0acccd93143ab32dd9e5fbbcb5b6c6bb711b91e | https://www.silicondata.com/use-cases/h100-gpu-market-value-trends |
| wayback/a100_20260728211142.html | 0cb2d48e6c4b2e3eb91c2a241073cda2d65ab0e8a776c06350432e3d3e0b689d | https://web.archive.org/web/20260728211142id_/https://www.silicondata.com/products/silicon-index/a100 |
| wayback/a100_20260813000706.html | 5eb29fc26fe5bdba3c98b0676f52f2090695748b5d537b53ea9d9d2689d40288 | https://web.archive.org/web/20260813000706id_/https://www.silicondata.com/products/silicon-index/a100 |
| wayback/a100_20261010130207.html | 9be7ebf9231084d5caf3ebc7720d1513d69673a8c702b6f33731340aa9b151e1 | https://web.archive.org/web/20261010130207id_/https://www.silicondata.com/products/silicon-index/a100 |
| wayback/b200_20260728220312.html | 71bdff9c318016bc33b9aae9eddb9f64d6bb2d1701f9948f5c8ba07c773bc89e | https://web.archive.org/web/20260728220312id_/https://www.silicondata.com/products/silicon-index/b200 |
| wayback/b200_20260911072016.html | a9fb7c547727939be0ee37d2dcb2bcec0e39359905ef14d2481b5e50b3030c94 | https://web.archive.org/web/20260911072016id_/https://www.silicondata.com/products/silicon-index/b200 |
| wayback/b200_20261002093639.html | b29ed9b0ba09c75d14d53005fe3727151c312bcd9a782b3c158196198169fd74 | https://web.archive.org/web/20261002093639id_/https://www.silicondata.com/products/silicon-index/b200 |
| wayback/h100_20260728210508.html | 512e941cecb7348462d5f7e823af459c5d4e0158bf18e6fe4627dbe932164863 | https://web.archive.org/web/20260728210508id_/https://www.silicondata.com/products/silicon-index/h100 |
| wayback/h100_20260813003002.html | 8997c0da88c0e182a20c7051d1cda9cbe656d6737a55e2078313643964878194 | https://web.archive.org/web/20260813003002id_/https://www.silicondata.com/products/silicon-index/h100 |
| wayback/h100_20260929154643.html | dc898fa7144c8b84b09e0735379b741e200b17a06c364613eb8cb2dfa23bf4b9 | https://web.archive.org/web/20260929154643id_/https://www.silicondata.com/products/silicon-index/h100 |
| wayback/h200_20260728210502.html | 2e00eff9f4f6f78960030266c4318a31b1c971cb0c515faec2e55efa2154ff76 | https://web.archive.org/web/20260728210502id_/https://www.silicondata.com/products/silicon-index/h200 |
| wayback/h200_20260911072055.html | 420e42d67caf58fdf5d082017e67a04ec0263bf5fc887ac0fc10cbd4cff9737f | https://web.archive.org/web/20260911072055id_/https://www.silicondata.com/products/silicon-index/h200 |
| wayback/h200_20261002093641.html | d2093bf36e91ca034838686605898c957cc6c4c3dd44c3171f0f69224f566aae | https://web.archive.org/web/20261002093641id_/https://www.silicondata.com/products/silicon-index/h200 |
| wayback/methodology_20260911.pdf | 4f705a1439c06caea5a29b2efaf234c422735a4cfddd6009ab8b2a62d8d18306 | https://web.archive.org/web/20260911080447id_/https://www.silicondata.com/documents/silicon-data-index-methodology.pdf |
| wayback/methodology_20261012.pdf | 4f705a1439c06caea5a29b2efaf234c422735a4cfddd6009ab8b2a62d8d18306 | https://web.archive.org/web/20261012220248id_/https://www.silicondata.com/documents/silicon-data-index-methodology.pdf |
| wayback/methodology_20261209.pdf | 4f705a1439c06caea5a29b2efaf234c422735a4cfddd6009ab8b2a62d8d18306 | https://web.archive.org/web/20261209012200id_/https://www.silicondata.com/documents/silicon-data-index-methodology.pdf |
| wayback/mi300x_20260728210502.html | 4a947dd22e9db04ab1ad0a7b217673211b1e91a42d965da3e55fd90ec46c8820 | https://web.archive.org/web/20260728210502id_/https://www.silicondata.com/products/silicon-index/mi300x |
| wayback/mi300x_20260924105415.html | 70076c6543c3e334b89ea669e0a420450b4a13da9aa368fac670e50ccd13ea9a | https://web.archive.org/web/20260924105415id_/https://www.silicondata.com/products/silicon-index/mi300x |
| wayback/mi300x_20261010130225.html | bdd7b6ea7d85bd99ca7d3830b4301cff16ed3266bfb7039d72ce64e2c3f3c0e1 | https://web.archive.org/web/20261010130225id_/https://www.silicondata.com/products/silicon-index/mi300x |
| wayback/overview_20250914022740.html | 51b3d3cf7161b46e9a850ff0e4b94795b990d6af8e2bd3dcd669c61c76b66f00 | https://web.archive.org/web/20250914022740id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251002013332.html | 30b2f6e4216435dbc48b39af70a0774e0ba897fc6e720baf150246cec4fafa65 | https://web.archive.org/web/20251002013332id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251008033436.html | 8d7e07c0af38b9bc2129fd77262bb908d24bb0bc33337016bc31491ff3c536b1 | https://web.archive.org/web/20251008033436id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251016172603.html | 52c8dc8a06c6b25c649a3fd4dcbd5d3b5e96914000d4d27328d794f0a40be61d | https://web.archive.org/web/20251016172603id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251115055247.html | b9c4af662a4333d65eeb9825cf912ad994c078ea1ae3304453f3ac1378cb68d7 | https://web.archive.org/web/20251115055247id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251125140504.html | ae70995fc205ec44f5759116a309c419357b167b8788d964a328c4e923d1fbb5 | https://web.archive.org/web/20251125140504id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251129105032.html | ae70995fc205ec44f5759116a309c419357b167b8788d964a328c4e923d1fbb5 | https://web.archive.org/web/20251129105032id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20251229175514.html | 8fa32814db74a0b7d62261e46e5986163323c695d2f6c2a87328790fee2e52c4 | https://web.archive.org/web/20251229175514id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260117114931.html | 15af7964e081c69c9bfaa127a0b3c6588940df49798d5dd34a1abaf1815ac876 | https://web.archive.org/web/20260117114931id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260203000538.html | 888a014fe846f4b2b99a6c528961bdfe6824cfc909507aea5bf9ab1e836da145 | https://web.archive.org/web/20260203000538id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260204201348.html | 451cde7e77b3e2254bb8de364fdb8fa45964eb14ff0fef9911209edd37f9d8b2 | https://web.archive.org/web/20260204201348id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260209191211.html | 56e721c3f17e028a1dcbe3bcdc80f734ff6f5d1d76b0d322496b227498c97dac | https://web.archive.org/web/20260209191211id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260304024535.html | 3ba3fdb3a5d39d6b8fcce4c05ac06f3dbdaf663aa0a5ca09e2651ffed0925240 | https://web.archive.org/web/20260304024535id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260308174156.html | 4462e8550d109b5628fa30c48f4168f67dede9e42172b90277926361fc6849f7 | https://web.archive.org/web/20260308174156id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260327001827.html | 831e50d275ce61d335c8606c8fa5da4ee93c1ba9ae0b95fd368b41f681c0e74b | https://web.archive.org/web/20260327001827id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260406212102.html | 06dfa17aa29ebcdec224bd597c05cf9cc0ffad268f214260cdb3d708c12d2ce8 | https://web.archive.org/web/20260406212102id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260507044843.html | be97569fef94bcd1c3cbc82f9788d4bab4c414b8329d581aa3d5f37c99707d57 | https://web.archive.org/web/20260507044843id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260515075246.html | 52ff1b4f876cc847ca66edd625ddbfa0fb2c6650e947dac35b151608703bba81 | https://web.archive.org/web/20260515075246id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260623011253.html | 57510650e9777ae559be738af3f9f00c3dc9abd0769744a9069b2114ce65e28e | https://web.archive.org/web/20260623011253id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260714190419.html | 4245659f321018fd21a967c8e1599489359dc073fb2ca778890f6037cf3ac9a0 | https://web.archive.org/web/20260714190419id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260726000805.html | 2fef22a0bf581b1d10b85d85b34600ce086a9a938fd91a294c41178aa132b74f | https://web.archive.org/web/20260726000805id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260730170451.html | de498d4ac71d8456c27048dfd1b0fe8182d9ae67193ab4d02847406cb14ee6d3 | https://web.archive.org/web/20260730170451id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260906053014.html | 4a12a9f5f703a0c72cadef05555c83569e6136c12280f2f4485ecd9ff466f871 | https://web.archive.org/web/20260906053014id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260919225755.html | 09a516e5d36cd97f84b8270f1a2ab5423ef3f80e4f0d5ac180a6b0123fb9f30b | https://web.archive.org/web/20260919225755id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260924105419.html | d34e790a7e4ef6663915eba9c94074b9204d9b778b194ad0425b80498252e064 | https://web.archive.org/web/20260924105419id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20260929173414.html | fd7979efc28c7c607f421e0d6ac5d4bc0bf113d25c1c4c82c3580c8b9fd67a13 | https://web.archive.org/web/20260929173414id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261002093525.html | 421511a1258a3bcc0615f726740b033dfd6b87131ce7f212cc5726c1120759ff | https://web.archive.org/web/20261002093525id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261010130156.html | c77d60baac1dd2889379baab6aeca752bd6f86f08d7cbbe1733bd5a3851e7095 | https://web.archive.org/web/20261010130156id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261024234330.html | 89ce4f25d06337c7c7cd7db77923a228628349c73d4747cf6426a599a2a467ec | https://web.archive.org/web/20261024234330id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261027171342.html | dcfe653dba82f007dc3eeb833bf6a4e93c5316f3bd1f97f3142580539731e022 | https://web.archive.org/web/20261027171342id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261030000142.html | 5f2161029eb91d7adca3ea436d825b03a1a8ddc0f32447ed3020d61b49859fec | https://web.archive.org/web/20261030000142id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261109180551.html | 15f0072d9dce5a2cd061fe82cf29c3524c698923efb8558d0bd7094bac961264 | https://web.archive.org/web/20261109180551id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261124065105.html | e3d3d022032efe9afa1c864ca3fda454abeacbdd4a58e7f7788769d40656507e | https://web.archive.org/web/20261124065105id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261203173712.html | a877c864921dc71a4dfbe177474a39acaa83d835bb50b8629f69d36737d4ab6f | https://web.archive.org/web/20261203173712id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261204001039.html | 58509b27ab68d47e41f042d54b6c4134c87ea52b2691a96fe6a6e78b506149ef | https://web.archive.org/web/20261204001039id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261208123947.html | a1575d4be4da59e8c1ad3284eca11f2b26e4f2ed1fd3af1fa724ba5db52377bd | https://web.archive.org/web/20261208123947id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261210221812.html | 4d3030c17054a17b3355e88383718f38a12bb10f513a03dfae89e01cf05eeed7 | https://web.archive.org/web/20261210221812id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261223165507.html | 809b696cd6d577a8301136f552ef10cecc1d3d0526c273b09b342d09b9aadcf2 | https://web.archive.org/web/20261223165507id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261224183458.html | 918a74424a8c0ddaec29b26bbf16e7edfc26af089f959270dbc2fe7cc55c2aad | https://web.archive.org/web/20261224183458id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261225170335.html | a31969c2fa48f5e84e8f9fec4ffa14ef7d0003517438306f9bd1e402986168e8 | https://web.archive.org/web/20261225170335id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261226165630.html | 1de58a1d0a5f8594a332daf80f71003aa02add49d8ee15a1f07e21c6e3327015 | https://web.archive.org/web/20261226165630id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261227174450.html | 79a731390175670deba15a4c0c57e503214a8d3c1f5f44875f0cfe28b442ef06 | https://web.archive.org/web/20261227174450id_/https://www.silicondata.com/products/silicon-index |
| wayback/overview_20261228160009.html | abd1552027cf16530e7a6d3b4d48d97d9c0a4e6c48a9b06c9c90c8fa3446e6c3 | https://web.archive.org/web/20261228160009id_/https://www.silicondata.com/products/silicon-index |
| wb_cdx_blog.json | e084d527921708642a79724e9f0210da659bbc0905c6ce9a3a1f416e4628091c | https://web.archive.org/cdx/search/cdx?url=silicondata.com/blog*&output=json&fl=timestamp,original,statuscode&filter=statuscode:200&collapse=urlkey |

## Re-check 2026-12-30 06:26 UTC (MISSION 5a)

Fetched again: the methodology PDF and page, the governance PDF, and the index and announcements documentation pages. All five are byte-identical to the saved copies: no change. Blogs, news releases and regulator files were not re-fetched. Copies: `private/documents/silicondata/dl_2026-12-30/`.

## Portal trial findings (2026-12-31)
- PriceIQ, the portal's price-distribution view, describes its own method: listing prices; quarterly figures are unweighted quantiles over daily median list prices; regional trends weight sources, observed dates and cells equally. This describes PriceIQ, not necessarily the index.
- The documentation (https://docs.silicondata.com/products/mcp) offers an official read-only connector that returns data under the account's own subscription. Which tools answer on a trial account has not been tested.
