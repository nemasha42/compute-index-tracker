# Ornn Compute Price Index (OCPI): evidence

All sources retrieved 2026-12-29. Own words, except short quotes. Saved copies are in `private/documents/ornn/` (not committed); the key in brackets points to the source table at the end, with the SHA-256 of each copy. No index values are repeated here.

**Before using this file.** Ornn's free-content terms bar automated collection, building a time series, derived indices, AI grounding or training, and reverse engineering; the paid addendum bars using data to recover the unpublished method ([T]). The Ornn pages below were fetched automatically before those terms were read. Automated access to Ornn's sites then stopped. Whether to keep the copies and use them is the owner's decision.

## 1. What goes in
- Only prices actually paid under running on-demand GPU rentals. Offers, indicative prices, reserved, long-term and forward contracts are left out. [M]
- Each observation: price, number of GPUs, region, GPU type. Regions: North America, South America, Europe, Asia, Africa, Oceania. Unit: US dollar equivalent per GPU-hour. [M]
- A trade must be between two different counterparties. GPU specifications (including CUDA version and memory) are checked at onboarding and at clearing. No minimum trade size. Unreliable or slow providers can be left out for a time, without changing past values. [M]
- Trades at Ornn's affiliated venues are treated like any other. An affiliate deals in physical GPU capacity; Ornn says neither it nor an affiliate trades products tied to OCPI. [M][W]
- The index began as a US H100 index built from rental offers, not trades. [M]

## 2. Which venues supply transactions
- Ornn's FAQ: data come from partnered cloud providers, data-centre operators, owners and lessors, at invoice level; about 150 providers per index, about 1,000 transactions a day, most of the volume in the US. Provider names are not disclosed. [F][M]
- Ornn's technology chief (published 2026-05-03): data come from trusted partners, brokers and spot exchanges. [CV]
- Named partner: Hydra Host agreed on 2025-10-22 to supply infrastructure data from its GPU fleet to improve Ornn's indices. The release does not say it supplies transaction prices. [HY]
- A search summary of a wiki says Ornn's chief executive called HydraHost the largest data contributor (The Block, January 2026). Not verified: the wiki answered 429 to the robots check and the interview was not found.
- Ornn's chief executive on the 20VC podcast (episode reported 2026-11-21): getting data requires running a spot exchange; Ornn built one, arranging chips paid for by others (sale-leaseback and similar) that Ornn controls. Six months of asking others for data was not enough, though some did share. [VC][SC][DR] This suggests Ornn's own market is a material source. Its share of index volume is not published.
- Ornn Compute, an affiliate, is a marketplace aggregating capacity from clouds and neoclouds, with a sublet market. [SA][GX][CC]

## 3. Calculation of the hourly value
- Volume-weighted mean, with winsorisation, per GPU type over a rolling one-hour window; no other smoothing or filtering. [M]
- Bounds come from the volume-weighted distribution of prices (a trade for n GPUs counts n times). Symmetric percentiles alpha and 1 - alpha; a quantile is the smallest price whose cumulative share reaches the level. Prices outside are set to the bound, not removed. [M]
- Index = sum of (GPU count x clamped price) / sum of GPU counts, rounded to 0.001 USD. Stamped with the window close (Unix milliseconds). [M]
- **The percentile alpha is not published.** Ornn says licensed counterparties, listing venues and reviewers can get it under confidentiality. Hardware thresholds are also confidential. No estimate is made here. [M]
- Internal checks flag unusual values before publication. In a market disruption the last value is carried for a limited number of windows, then publication is suspended. The settlement fallback is the last strong value, else an Oversight Committee decision. The number of windows is not stated. [M]

## 4. Hourly to daily: three descriptions that do not agree
| Who | Daily value | Source |
|---|---|---|
| Ornn FAQ and glossary | Volume-weighted average over the 24 hours ending 12:00 AM ET (glossary does not say winsorised). A separate "rolling 24h average" is the plain mean of hourly values. | [F][G] |
| ICE contract (HPR, BKL) | Daily price = average of the hourly published prices; final settlement = average of daily prices in the month. | [ICE][IP] |
| Third parties in October 2026 | Settled daily at 4 p.m. ET. | [SO] |

A volume-weighted 24-hour figure and a plain mean of hourly figures differ whenever volume varies by hour.

## 5. Regions
Trades record one of six regions [M]. The FAQ says the published index pools all regions, so a region's weight is its share of volume [F]. No fixed regional weights and no regional index are disclosed. An independent paper notes Ornn does not separate hyperscaler from neocloud prices [BS].

## 6. Why history differs between capture dates
Observed, by comparing two copies in `private/values/`:
- May 2026 copy (student repository, credited to Ornn) against a late-November 2026 Bloomberg export (another student repository), 89 shared days each: A100 identical on all 89; H100 differs by at least one cent on 59, up to 4.0% of the May value; B200 on 78, up to 14.0%. Shifting dates by one day fits worse, so misalignment does not explain it.
- The April 2026 latest values in an academic paper [BS] agree with the May copy.
- A second paper [BO] reports that 143 of 172 daily values shared by its captures of 2026-09-23 and 2026-11-10 had changed, by up to 5.6%.
- Several values quoted by third parties at the time differ by a few cents from the November export.

Against this, Ornn says it generally does not restate, restating only for falsified data or material error [M], and that settled daily prints are computed once [F].

**Cause: not public.** Possible explanations, none established: recalculation after late or removed data or a method change; different series behind different channels (24-hour volume-weighted print, mean of hourly values, 4 p.m. or midnight cut-off; Bloomberg against Ornn's own feed). The A100 match makes simple rounding or date errors unlikely. For modelling: record capture date with every value and do not mix copies.

Ornn's FAQ also says history before the live period is thinner and noisier (H100 hourly from January 2025, B200 from November 2025). [F]

## 7. Exchange and regulator documents
- ICE notice of 2026-09-29: H100 (HPR) and B200 (BKL) monthly cash-settled futures; size = hours in the month; quote 0.001 USD; up to 24 months; last trading day is the last business day; not listed, pending a CFTC comment period. ICE shows reference data with hypothetical settlement prices from 2026-10-05. The product page repeats the H100 terms, with a daily settlement window of 14:28-14:30 ET. [ICE][IP]
- CFTC product certification by QCX (Polymarket US), 2026-08-20: source is Ornn Data; uses the "aggregated daily index"; source values are taken as published, including units and rounding; clearly erroneous values may be handled by the exchange; substitute sources allowed. It does not describe the calculation. [QC][QC2]
- Kalshi contract terms name the index and its provider as sources, ignore revisions after expiry, and do not define the calculation. Kalshi series name Ornn as settlement source. [K]
- Ornn's CFTC comment letter (0058, 2026-10-19) was not opened (regulations.gov refused). Summaries say: built from executed on-demand trades; reserved capacity may price differently; public transparency need not mean publishing each trade; verified aggregate information offered to the CFTC in confidence. [CC][RI]

## 8. Governance and other statements
- Oversight Committee of 3 to 5, majority independent, "being established"; conflicts procedures described as documented (PDF) or being developed (web page). Records kept 5 years; designed with reference to IOSCO principles. [M][W]
- IP holder and administrator: Ornn Data LLC, subsidiary of Ornn AI. Bloomberg tickers ORNNH100, ORNNB200. [F][O]
- Web method page differs from the PDF: it says reserved quotes are published separately as a GPU term curve. [W]
- Press release of 2026-05-19 (ICE): page refused (403); not read directly. The paper and article above quote it as calling OCPI built only from printed transactions. [RI]
- Patents on the method: not found (one search). Job advertisements with method detail: not found (one search; careers page is generic).

## Sources (retrieved 2026-12-29)
| Key | URL | Saved copy | SHA-256 |
|---|---|---|---|
| M | https://data.ornn.com/ocpi_methodology.pdf | ocpi_methodology.pdf | f19c0bf2b8a47fb5a2c2b89688f98d86145a4e4e2f28140d3d1f9d90a140e70c |
| W | https://data.ornn.com/methodology | data_methodology.html | 8201e8bfcbd7776e2fdb04714ab333913f753e21cd7ef2ec6d19b98284a1f61c |
| F | https://data.ornn.com/faq | data_faq.html | 9eb4836b239fedb98297f4b74074846ea4aab1fd5fdc148dcd94bb97edef7e71 |
| G | https://data.ornn.com/glossary | data_glossary.html | b03ae945612a22aa76d3d5219506086d1a203562086963ab1d2462f113b67f0f |
| O | https://data.ornn.com/ocpi | data_ocpi.html | a06397f09b233163b1031e7deb241418f8aa03dd215d8ed88175b5797404dfe6 |
| T | https://data.ornn.com/terms | data_terms.html | 6a166325710116baf8e09a3c32eae9f0c51c04272ff0f9b63ad73add3eff6626 |
| ICE | https://www.ice.com/publicdocs/futures_us/exchange_notices/ICE_Futures_US_Exchange_Notice_ORNN_Compute_4Q2026_20260929.pdf | ice_notice_20260929.pdf | 77ffd85698d3ccac3b7122378c62b890808a02659573b3d8ecf11d546e097dcb |
| IP | https://www.ice.com/products/83050006/ | ice_product_83050006.html | 8138a14b8d2b14b012623421b5abb6f1582ae684da0151b701a5832ecb0ad1af |
| QC | https://www.cftc.gov/filings/ptc/ptc08202618957.pdf | cftc_pmus_ptc08202618957.pdf | 9b17b5807c345a7a81cedac48474ff1921649376418ad84037210fc5a9def3b3 |
| QC2 | https://www.cftc.gov/filings/ptc/ptc08202618963.pdf | cftc_pmus_ptc08202618963.pdf | f0dff77de3b770108fde9fe56457dcf51ae1c821c97b1c3e850e84445b10594c |
| K | https://assets.kalshi.com/contract_terms/INDEXVALUE.pdf | kalshi_terms_INDEXVALUE.pdf | cc6e0724308d5956a99e4a1bf177eb17b53e85adce4b94fc1635513a417cd155 |
| K | https://assets.kalshi.com/contract_terms/GPUMON.pdf | kalshi_terms_GPUMON.pdf | 976464527104be7f19309b75c6e0e1aba1431fa7550f2e4d1876f027628859e6 |
| K | https://assets.kalshi.com/contract_terms/GPUW.pdf | kalshi_terms_GPUW.pdf | 48c5f068f6b473ef1798dbf21a2d65e9c0ec7281bfcf5beb0dfadf5645dd86a3 |
| K | https://assets.kalshi.com/contract_terms/GPUA.pdf | kalshi_terms_GPUA.pdf | 5a21e25246182af26b1f927d7efec1df7ea5fdfa58fd13b61d93bbe3f305aaa6 |
| K | https://assets.kalshi.com/contract_terms/GPUAVGA.pdf | kalshi_terms_GPUAVGA.pdf | 6a7061506a39c3e33eff7f6c37582a399473b25f4056874466a937598846acd2 |
| HY | https://www.prnewswire.com/news-releases/ornn-compute-exchange-and-hydra-host-partner-to-financialize-compute-302592103.html | tp_prn_hydra.html | 3cd553940f629acbdc068520c8440ea4ad5032a26660f30cd1c1056ac19280a5 |
| CV | https://coolvector.substack.com/p/mit-grads-build-s-and-p-500-but-for | tp_coolvector.html | 28429ecf434f6af77ee4b6b956d41f91a3ec964c9f429cd649369fc0bac8b60c |
| VC | https://bidclub.ai/e/20vc-state-compute-what-everyone-needs-know-why/transcript | tp_bidclub_20vc.html | d5d091651fff9c2917b857b6e4253f05f976b90b9069ece938a9c838dc621435 |
| SC | https://daily.scuttlebutt.co/p/ornn-ceo-many-neo-clouds-rent-gpus | tp_scuttlebutt.html | 165bc4ca04e8afc7459938536b51a7ad6505a928d46a85a4d247cf0029cc57af |
| DR | https://dealroom.co/news/174804-ornn-s-kush-bavaria-gpu-hour-prices-are-still-rising-and-could-hit-20-30/ | tp_dealroom_20vc.html | d50afcbcccea9eff4fd238536da08f19181eac8b46ee27159735d5108bf02ad4 |
| GX | https://galaxy.com/insights/perspectives/backing-ornn-the-financial-layer-for-compute | tp_galaxy.html | 4d71cd37d3bf32e6c2e709868f894e3370a38ef7d607ebecc9d2d96469cbf6a4 |
| SA | https://siliconangle.com/2026/06/24/ornn-raises-33m-help-companies-buy-sell-ai-compute-commodity-like-oil/ | tp_siliconangle.html | 9eba86cdcf796b3ae0aa19eecd3fce2ab5a15df8c577fc4e833e17d55e1ec597 |
| CC | https://ccir.io/research/compute-derivatives-cftc | ccir_cftc_letters.html | 91f4bd736f984bb6ba32733055749bcd0ddb5e1ee88cb4247c38afef72257e2c |
| RI | https://rillor.com/insights/gpu-rental-price-indexes-compared/report | tp_rillor.html | 571fa760eca7bed92f0987a51246278627e9cfcdff3e795de4c2900ab01cf48f |
| BS | https://arxiv.org/pdf/2607.12156 | tp_arxiv_2607_12156.pdf | fb3809be1b0a86daa2410299dc7cc461c62046b7bc9c8e50f21adbfb329f0001 |
| BO | https://arxiv.org/pdf/2611.20242 | tp_arxiv_2611_20242.pdf | 979002f1de5494fb4cbffa27be29d55b36b92e6a74e7f1a31c4c68cc0a6779c9 |
| SO | https://www.sotkn.com/explained/gpu-rental-price-explained/ | tp_sotkn.html | 562ac80fa43724be76e6eade2281d0dcf83feebddc1195e88e96360cce042cc0 |

## Update 2026-12-29: Ornn comment letter obtained
The owner saved CFTC-2026-1850-0058 (19 October 2026) as private/documents/ornn/CFTC-2026-1850-0058_attachment_1-1.pdf. It states that OCPI uses executed on-demand rental transactions, not rate cards or quotations, with a separate index per GPU type, and that Ornn's group also brokers capacity (Ornn Compute). It gives no formula, weights, trimming level or daily cut. Note: cftc_comment_ornn_0058.pdf is only a saved 403 page. The FAQ also says the daily print is winsorised over 24 hours.

## Update 2026-12-29: change log and a third-party copy of the values
- The "View changelog" button on https://data.ornn.com/methodology (read 2026-12-29) lists one entry: 2026-07-24, initial publication on data.ornn.com. The methodology PDF has the same SHA-256 as the copy held (version 1.0, July 2026). The page says later changes are issued as dated releases.
- A blog by a GPU rental vendor (https://blog.barrack.ai/gpu-rental-price-indexes-ornn-silicon-data-december-2026/, dated 2026-12-19, read through a fetch tool) quotes H100 for 11-19, 11-30, 12-10 and 12-18, and H200, B200 and A100 for 12-18. All seven numbers checked against `private/values/ornn_public.csv` are equal. The article reports no method, venue or panel change.

## Added 2026-12-30: data partners (third party, unconfirmed)
https://paragraph.com/@moyed/ornn (2026-02-02), a Q&A quoting the Ornn team: "Over 10 data partners currently contribute to the index"; regional weighting "City-specific"; invoices are parsed under contract. Read by a researcher, not checked against a publisher page. No SPEC change.

## Added 2026-12-30: two versions of the public history (third-party copies)
GitHub repositories holding saved answers of the public endpoint (list in private/research/copies_and_replicas.md) show an earlier version stamped 20:00 UTC (captured 09-26 to 10-03) and a later one stamped at New York midnight (captured 11-05 to 12-12). Same-date values differ. One archive suggests the earlier one was still served on 10-25. That the daily cut-off changed is our inference from the stamps and from E43 and E51; no publisher statement found.

## Re-check 2026-12-30 06:26 UTC (MISSION 5a)

Fetched again: the methodology PDF and the methodology, FAQ, glossary, index and terms pages. No change in method. The PDF is byte-identical; four pages have the same visible text; the index page differs only in the H100 value and its date. Copies: `private/documents/ornn/dl_2026-12-30/`.

## Ornn marketplace documentation and a missing paper (2026-12-30T06:37:28Z)
- https://docs.ornn.com/llms.txt and https://docs.ornn.com/api-reference/order-books/list-trades.md (saved in private/documents/ornn/dl_2026-12-30_v0/, SHA-256 of openapi.yaml 4a8e8926f9ea976b76e6afc1aa574745f48671b06d75a9127297b3ed783e32a8). Publisher statement on the trade feed: "Returns up to 50 recent trades of one listing type for one GPU type". This is about the marketplace, not the index method.
- https://www.ornn.trade/docs/ornn_index.pdf (titled in search results "Ornn's US H100 Compute Price Index Methodology", Ornn Research, 2025-10-11) now returns the home page. A web search summary says it described an index built from executable offers, not trades. Not verified: we hold no copy. To retry in the web archive from 2027-01-05.
