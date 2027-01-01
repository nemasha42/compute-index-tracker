# Compute Desk GPU rental indices (DESK): evidence on the calculation

Indices: DESKH100, DESKH200, DESKB200, DESKB300 (General Index codes GX0022671, GX0022877, GX0022885, GX0022893).
Every source was retrieved on 2026-12-29. Bracketed codes point to the source table at the end, which gives the URL, the saved file and its SHA-256. Saved copies are in `private/documents/computedesk/dl_2026-12-29/` (not committed). Text is in our own words. No index values or input prices are given here.

## 1. Who does what
- Compute Desk (legal name The Compute Index, Inc.) owns the methodology and the tickers. General Index (GX; the regulated entity is GX Benchmarks Limited, FCA number 933348) calculates and publishes, stated to be under UK BMR and the IOSCO Principles. [METHOD] [VENUE-HOME] [GX-POST]
- GX says Compute Desk runs deal infrastructure that rentals pass through and so sees transactions; GX calculates and keeps regulatory oversight. [GX-POST, dated 2026-08-17]
- Compute Desk's developer documentation says some indices are calculated both by Compute Desk ("compute-index") and by GX ("gx"), and the caller can choose which to read. [DOC-INDEXES] [DOC-CONCEPTS]

## 2. What is measured (factsheets [FS-H100] [FS-H200] [FS-B200] [FS-B300])
- The US market-clearing price of a one-year reserved rental of one GPU of the named model, in US dollars per GPU-hour, to 0.0001.
- Assessed at 16:30 New York time, on the GX North America holiday calendar. [GX-HOL]
- Stated history start: H100 2024-04-01, H200 2024-10-09, B200 2025-04-03, B300 2025-11-03. Values before daily live publication were calculated afterwards and reconciled with the data partner's independent calculation.
- Models covered and reference variant:

| Index | Covered | Reference variant |
|---|---|---|
| H100 | SXM5, PCIe, NVL, CNX | nvidia-h100-sxm5-80gb |
| H200 | SXM, NVL, GH200 (96GB and 144GB) | nvidia-h200-sxm-141gb |
| B200 | B200 SXM, GB200 | nvidia-b200-sxm6-192gb |
| B300 | B300, GB300 | nvidia-b300-sxm6-288gb |

## 3. Inputs and eligibility
- Two inputs: completed rental transactions reported to GX by "its data partner" (not named), and list prices of specialist GPU cloud providers ("neoclouds") on an approved, reviewed vendor list, collected daily; only listings live at assessment time count. [FS-*]
- Excluded: hyperscaler list prices, and resold or marketplace listings whose capacity is hyperscaler infrastructure. [FS-*]
- Region: US, plus offers not tied to a region. [FS-*]
- Transactions have priority; data solely from trading principals is not accepted; inter-affiliate data is not valid. [FS-*]
- List prices are screened for outliers. A safeguard limits the influence of one vendor on the list leg. [FS-*]
- Compute Desk's letter to the CFTC, as summarised by a third party, says the transactions are executed by data partners with counterparties anonymised at source, that the market covered is bulk reserved bare metal, and that no proprietary transaction or listing data is included. [CCIR] The letter itself was not read (the government download site refused our client).
- Compute Desk says it gets transaction data through exclusive price-sharing partnerships with neoclouds. [PR-45M] [POST-45M] A news report republished by Compute Desk says it offers neoclouds a fee, a revenue share and data in return for access to their invoices. [AXIOS]
- The Nodal release calls the inputs verified private transactions; the venue release says they are for bulk, reserved capacity. [NODAL] [PR-PERP, 2026-12-03]
- Architect states that its licence requires Compute Desk to leave out any transaction that Architect or its affiliates arrange (third-party summary of its CFTC letter). [CCIR]

## 4. Calculation steps (factsheets)
1. Gather qualifying trades, live list prices and the previous day's value.
2. Convert list prices to the reference variant; convert trade prices to the reference variant and to a one-year reserved equivalent.
3. List leg: the vendor-weighted average of each vendor's median price. With no list price, carry the previous value forward for at most 7 days.
4. Transaction leg: a "competitiveness-weighted average" of trades in the trailing 14 days, needing at least 2. Otherwise carry forward for at most 60 days.
5. Blend. The transaction leg's weight rises with the number of trades:

| Index | Transaction weight | List weight (the remainder) |
|---|---|---|
| H100 | 10% to 35% | 65% to 90% |
| H200 | 10% to 30% | 70% to 90% |
| B200 | 10% to 40% | 60% to 90% |
| B300 | 10% to 25% | 75% to 90% |

6. Cap the day-over-day change at 10%.
7. Smooth: 30% of today's value plus 70% of the previous day's.
8. Round to 0.0001 and publish.

The factsheets do not say whether the cap in step 6 compares with the previous blended value or the previous published value.

The method page adds that parameters are chosen separately for each index, that suspicious observations are removed and that data quality is checked daily. [METHOD]

## 5. Versions and changes
- H100 factsheet: version 1 valid 2025-10-09 to 2026-10-12; version 2 2026-10-13 to 2026-11-02 (revised methodology, outlier screen on list prices); version 3 from 2026-11-03 (resold hyperscaler capacity excluded; detail page added). [FS-H100]
- H200, B200 and B300 factsheets: version 1 from 2026-11-11. [FS-H200] [FS-B200] [FS-B300] Their history starts earlier than this (section 2).
- GX's August 2026 announcement names three indices: Hopper, Blackwell and H100. [GX-POST] A Compute Desk article of April 2026 says it aggregates at Hopper architecture level. [POST-NOPRICE] The GX factsheet addresses for Hopper and Blackwell now answer "not found", while the H100 page works. [GX-HOPPER] [GX-BLACKWELL] [GX-H100] We found no notice announcing the end of Hopper and Blackwell.
- Method page wording changed from publication "daily" (archived 2026-11-14) to "on North America business days" (archived 2026-11-30 and current); no other change of substance between the three copies. [WB-M1] [WB-M2] [METHOD]
- GX's framework asks for a consultation of at least four weeks on a material methodology change and allows an emergency change on 24 hours' notice. [GX-FRAMEWORK] We found no public consultation or change notice for the October and November 2026 changes.

## 6. Publication, fallback and corrections
- Published each US business day after the New York close. [FS-*] The venue expects values by about 04:00 UTC the next day. [VENUE-SPEC]
- Carry-forward rules for thin data are in section 4, steps 3 and 4. What happens when both limits are exhausted is not stated.
- GX corrects when an input was wrongly included or left out or the method was misapplied, and exceptionally when a material input is later revised; corrections are also available through its API. [GX-FRAMEWORK]
- GX partner benchmarks have their own data review group and benchmarks committee that include the partner. [GX-FRAMEWORK] The framework also has a guideline that no more than 50% of input comes from one supervised entity for benchmarks not based on readily available data. [GX-FRAMEWORK] Whether it is applied here is not stated.

## 7. Venue and licence disclosures (PM MTF Ltd, Kronos X, CySEC licence 458/25) [VENUE-SPEC, v1.1 of 2026-11-26]
- Cash-settled quarterly futures on the four indices; one contract is 730 GPU-hours.
- Final settlement is the mean of the values on the last five publication days of the quarter, needing at least four, rounded half to even. Carried-forward or intraday values are never used by the venue.
- A new methodology version applies from the later of its effective date and the seventh business day after the venue announces it.
- A change of model, reference variant, one-year contract, scope or unit is a "material change"; the end of an index or of the licence is a "cessation". Fallback is a substitute index or the last value.
- The document says published values have moved by up to about 4% in a day.
- It refers to a Rulebook, which we did not find publicly.
- US venues: Nodal announced futures on these indices on 2026-09-03 and said private transaction coverage is exclusive to Compute Desk. [NODAL] Architect's Bermuda exchange AX has listed futures on them since February 2026, and its American Innovation Exchange intends to. [CCIR]

## 8. Tensions between sources (to test, not resolved)
1. The venue document says values derive from on-demand and reserved prices and transactions [VENUE-SPEC]; factsheets and method page describe a one-year reserved measure and do not say whether on-demand list prices enter after conversion. The developer documentation shows a "combined" contract type with a neocloud vendor category. [DOC-CONCEPTS]
2. Releases and Compute Desk's CFTC letter stress private transactions or a "transaction-invoiced" benchmark [PR-PERP] [NODAL] [CCIR]; under the factsheets list prices carry at least 60% of the weight in every index.
3. The GX announcement speaks of live rental quotes and completed transactions across major GPU cloud marketplaces [GX-POST]; the factsheets exclude hyperscaler-backed marketplace capacity and use an approved neocloud list.
4. GX's IOSCO assurance report (Norton Rose Fulbright, dated 2026-11-26, period to that date) lists the benchmark families covered; we found no GPU or compute family in it. [GX-IOSCO] GX and Compute Desk describe the indices as built to or compliant with IOSCO. [GX-POST] [PR-45M]

## 9. Other statements bearing on reconstruction
- Compute Desk wrote that B200 had about 10 US neocloud vendors and 73 price configurations, and B300 only a few. [POST-B300, 2026-04-28]
- Its first private B300 transactions date from late February 2026, about three months after the stated B300 history start of 2025-11-03. [POST-B300COST, 2026-05-12] On the current factsheet rules, early B300 history would therefore rest on list prices. That is our inference; no source says so.
- Architect's proposed manipulation-resistance thresholds (a minimum number of contributors, a cap on any one contributor's share) are requests to the regulator, not Compute Desk rules. [CCIR]
- The data API documentation describes aggregated transaction fields: model, region group, contract type, term, price, GPU count, GPU-hours, date, discount, rolling flag and blend term, each row covering at least two deals. It needs a token from Compute Desk. [DOC-TXN]
- Job advertisement (Quant Modeller, 2026-11-04): the role maintains and recalculates the indices and owns methodology. [JOBS]
- A third-party article says Compute Desk measures bulk rather than on-demand rates, citing its chief executive. [TECHTIMES]

## 10. Not found or not public
Vendor list; vendor weights; "competitiveness" weights; GPU performance factors; contract-term conversion; outlier rule and concentration limit; the function from trade count to transaction weight; identity of the data partner; minimum vendor count; factsheet versions 1 and 2 of H100; a GX benchmark statement for these indices; patents (web search only); any consultation or change notice.

A file held elsewhere in the project (`private/documents/shivmuru_repo/compute_desk_index_methodology.pdf`) looks like a third party's summary of the method page, not a Compute Desk document. It is not used here.

## 11. Terms of use (owner decision)
GX's terms (dated 2026-11-23) allow personal, non-commercial use only, forbid copying of GX data for personal or business use, and forbid analysing or reverse-engineering it. [GX-TERMS] This bears directly on reconstructing these indices. No website terms of use were found for Compute Desk. [CD-SECURITY]

## Sources

| Code | URL | Retrieved | Saved file | SHA-256 |
|---|---|---|---|---|
| METHOD | https://www.computedesk.com/index-methodology | 2026-12-29 | cd_method.html | 2a525f2a77d956a6420c791921abe7e627322888104c94c5405a3d56e76cede9 |
| WB-M1 | https://web.archive.org/web/20261114071650id_/https://www.computedesk.com/index-methodology | 2026-12-29 | wb_method_20261114.html | 113a0c23b697af086b4ec0bc225fce5286dda29f5c7eb502286f72e8fd63d5c9 |
| WB-M2 | https://web.archive.org/web/20261130175251id_/https://www.computedesk.com/index-methodology | 2026-12-29 | wb_method_20261130.html | b706021457c3b3c4b9e4f4df8d95b6d958b4b8c344e2c1fb53645e1a5c339bbb |
| FS-H100 | https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6afb45365ba8746dc7bc2ee1_GX0022671_Compute_Index_H100_US_Factsheet_v3%20(1).pdf | 2026-12-29 | cd_h100_factsheet.pdf | 2d6620fce61d31e7a146d9889bd6a74e45a32e6149df516a3a083b753658791b |
| FS-H200 | https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6af58d1dbf6dde907ddbdf0b_GX0022877_Compute_Index_H200_US_Factsheet_v1%20(1).pdf | 2026-12-29 | cd_h200_factsheet.pdf | 9408a35f6f72800194460cfe52c23fe5ec981337073dc921a1709a8cbb2639d4 |
| FS-B200 | https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6af58d334039d50ac812b934_GX0022885_Compute_Index_B200_US_Factsheet_v1.pdf | 2026-12-29 | cd_b200_factsheet.pdf | 06624615328d0e9b0711d5848c84ca0f6ff7266fd45548f7e6785712d9a3bf09 |
| FS-B300 | https://cdn.prod.website-files.com/6abd15a2fbf8354a3a5910c0/6af58d456a527a4b9432a2bd_GX0022893_Compute_Index_B300_US_Factsheet_v1.pdf | 2026-12-29 | cd_b300_factsheet.pdf | b978a4a85a94abfcc02cd119b42f4a4b6a325f166c799762a4c1ad2c48fb57f5 |
| GX-POST | https://www.general-index.com/post/compute-desks-indexes-are-now-regulated | 2026-12-29 | gx_cd_reg.html | 02d12cc4fff0b8d21cc8152274fb78ffdff5509cfe7d8d5be64c709de2148f4d |
| GX-HOPPER | https://www.general-index.com/factsheet/compute-desk-gx-hopper-us-gpu-compute-rental | 2026-12-29 | gx_fs_hopper.html | 44eae0c6a75009c279e124181feb04e759c3bfd75eaa592bbc4f679f5965396e |
| GX-BLACKWELL | https://www.general-index.com/factsheet/compute-desk-gx-blackwell-us-gpu-compute-rental | 2026-12-29 | gx_fs_blackwell.html | 44eae0c6a75009c279e124181feb04e759c3bfd75eaa592bbc4f679f5965396e |
| GX-H100 | https://www.general-index.com/factsheet/compute-desk-gx-h100-us-gpu-compute-rental | 2026-12-29 | gx_fs_h100.html | f60b364c55ee231fdf393d309b6fb2342c60f0ec985c6ea51224699942954c0b |
| GX-FRAMEWORK | https://pages.general-index.com/hubfs/GX%20Methodology%20Framework%207.3.pdf | 2026-12-29 | gx_framework73.pdf | e132248be775029a6a5a1d8e0c7cb46644b55859e050a9000be3accab6a3d45d |
| GX-IOSCO | https://s3.amazonaws.com/webflow-prod-assets/66714e1c2619c7a845c1206e/6b2132967c0c1bcbf01c50b1_IOSCO%20Audit%20Report%20FINAL%202026.pdf | 2026-12-29 | gx_iosco2026.pdf | 3206871b2cebfec4d1aa58150f7c4606010305fc0dc5c79645f2074947f6a47d |
| GX-HOL | https://s3.eu-west-2.amazonaws.com/com.gx.pb.files/GX_HoldayCalendars_Latest.pdf | 2026-12-29 | gx_holidays.pdf | b1ecabbb51f157c5f3802c0acaba78ecaa68cd8b6ffef4cc37fba4b80447218d |
| GX-TERMS | https://www.general-index.com/terms-conditions | 2026-12-29 | gx_terms.html | 2e66337b247153ab2fdacb53ea620b16c5f197358021c2fbb15f666e02d601a6 |
| VENUE-HOME | https://computemarkets.eu/ | 2026-12-29 | cmkt_home.html | f3037111d2a2464d082aebfaa9faab67c392915859b60875913abef6238f5d36 |
| VENUE-SPEC | https://computemarkets.eu/assets/docs/KronosX-USD-Compute-Futures-Specifications-Explained-v1.1.pdf | 2026-12-29 | cmkt_spec.pdf | 57610201323da9351c35fad8bcf9a2dbd7eac30931606c62368266eb8a762499 |
| NODAL | https://www.nodalexchange.com/wp-content/uploads/Nodal-Exchange-and-Compute-Desk-to-launch-Compute-Futures-Contracts-Sep-3-2026.pdf | 2026-12-29 | nodal_pr.pdf | f361c0395f2d1c82aeb9480413be134c4c9439d6047c47fc9eb8991b43e6d8c2 |
| CCIR | https://ccir.io/research/compute-derivatives-cftc | 2026-12-29 | ccir.html | 91f4bd736f984bb6ba32733055749bcd0ddb5e1ee88cb4247c38afef72257e2c |
| PR-45M | https://www.computedesk.com/media-insights/press-release-compute-desk-raises-45m | 2026-12-29 | cd_p_press-release-compute-desk-raises-45m.html | f08e5e249c3a7bce6f6cc91351f457d08bc30fff70a5dd2ad03e6aad07956117 |
| POST-45M | https://www.computedesk.com/media-insights/compute-desk-raises-45m | 2026-12-29 | cd_p_compute-desk-raises-45m.html | e3036fba77c529a45bba3c46584719df6f23c4719bfa76427fff7df95181d00a |
| AXIOS | https://www.computedesk.com/media-insights/axios-compute-desk-raises-45m | 2026-12-29 | cd_p_axios-compute-desk-raises-45m.html | 7084e2b39105e8a0ffb29af378c48413218381c7b654ca59126ad7e9a2f777d0 |
| PR-PERP | https://www.computedesk.com/media-insights/press-release-perpetuals-compute-futures | 2026-12-29 | cd_p_press-release-perpetuals-compute-futures.html | 76194405672025b7860fe6acbcca411cf61b9ed7c053cf2863de6fecae93315d |
| POST-NOPRICE | https://www.computedesk.com/media-insights/there-is-no-gpu-price | 2026-12-29 | cd_p_there-is-no-gpu-price.html | f2920e663dfa3ec26bfdddeda686658014a159d8c4bad5dda989f544e6619942 |
| POST-B300 | https://www.computedesk.com/media-insights/b300-at-b200-prices-is-a-free-option | 2026-12-29 | cd_p_b300-at-b200-prices-is-a-free-option.html | 78121d4680bfba98574074f8b7719a9971bb90f2a0294936adfc7f5899a712e9 |
| POST-B300COST | https://www.computedesk.com/media-insights/what-does-a-b300-cost | 2026-12-29 | cd_p_what-does-a-b300-cost.html | e2b032f02bf5fa7ac319753d1aefd01aa9ce13f4ba47c17f3234272d20f248fa |
| DOC-INDEXES | https://docs.computedesk.com/pricing/indexes | 2026-12-29 | docs_indexes.html | 028731088e33ae3da63aaabc7a274c0c2f2677074b1a2e1e326db4890574429e |
| DOC-CONCEPTS | https://docs.computedesk.com/pricing/concepts | 2026-12-29 | docs_concepts.html | 6fcb7709e104c5fd3419ba82ba30bd8cc903b3b0b1b77696c35e0d1853157822 |
| DOC-TXN | https://docs.computedesk.com/pricing/endpoint/gpu-rental-transactions-aggregated-history | 2026-12-29 | docs_gpu-rental-transactions-aggregated-history.html | 2bd3719504a00a2e0aeab0be87fd2dcf9895abfaedd537c20fe50ea03e0977d1 |
| JOBS | https://api.ashbyhq.com/posting-api/job-board/compute-desk | 2026-12-29 | careers_ashby.json | 0587765c9d6e8b946fdb91dab981efc4db4cf99e0ce31d8a11c0c0f7fd6d3a09 |
| TECHTIMES | https://www.techtimes.com/articles/332240/20261204/nvidia-gpu-futures-launch-cyprus-contracts-track-one-year-reserved-rates-not-demand-prices.htm | 2026-12-29 | techtimes.html | 1c94468795fdff2304f9ad0e52e6c7c8c4a225fbfc8d496ef6259d9041a5e848 |
| CD-SECURITY | https://www.computedesk.com/security-privacy | 2026-12-29 | cd_security.html | b295389b1210196e8723f3e832058bb8816fd88f908f248091c5a7f19c5fea70 |

`FS-*` means all four factsheets. The hashes of every other saved file are in `private/documents/computedesk/SHA256SUMS`.

## Added 2026-12-30: who supplies trades
GX interview "Episode 01: Compute Markets" with Compute Desk's CTO, 2026-09-30, https://www.general-index.com/the-knowledge/episode-01-compute-markets (quote checked on the page): "The data sources that we favour are transacted data sources. So these are brokers, big brokers of compute." The brokers supply their data anonymised. Bears on U4: brokers are a named type of trade supplier. It does not rule out other suppliers.

## Re-check 2026-12-30 06:26 UTC (MISSION 5a)

Fetched again: the method page, the H100, H200 and B200 factsheets and two documentation pages. No change in method: factsheets and documentation are byte-identical, and the method page differs only in its live price strip. The public value feed, fetched once, shows no revision to any day already held (248 to 249 shared days per series) and adds 2026-12-29. The B300 factsheet was not re-fetched. Copies: `private/documents/computedesk/dl_2026-12-30/`.
