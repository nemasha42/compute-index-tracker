# Ornn OCPI: routes tried

All on 2026-12-29. Values are only in `private/values/ornn.csv` (individual research use).

## Publisher
| Route | Result |
|---|---|
| data.ornn.com and ornn.com pages, methodology PDF (https://data.ornn.com/ocpi_methodology.pdf) | Fetched (about 26 pages and the PDF) before the terms were read. The same PDF was already held in `private/documents/shivmuru_repo/` (identical SHA-256). |
| Terms (https://data.ornn.com/terms, https://ornn.com/terms-of-use) | Ban automated access, stored time series, derived indices, AI use and reverse engineering. All further automated access to Ornn sites stopped. No values taken from saved Ornn pages. |
| Free API (`/api/public-index/...`, allowed by robots) | Not called at first, because of the terms. Called once or a few times since 2026-12-29 under the owner instruction of that date (DECISIONS.md); answers kept under `private/`. |
| Paid data plans, account-based free plan | Not tried: account or payment. |
| docs.ornn.com, index.ornn.com | Not read: stopped before use. |
| Wayback copies of Ornn pages | Not harvested: same terms. |

## Exchanges, regulators, prediction markets
| Route | Result |
|---|---|
| ICE notice (https://www.ice.com/publicdocs/futures_us/exchange_notices/ICE_Futures_US_Exchange_Notice_ORNN_Compute_4Q2026_20260929.pdf) and product page (https://www.ice.com/products/83050006/) | Read. No values captured; ICE's hypothetical settlement prices not retrieved. |
| ICE press release (https://ir.theice.com/press/news-details/2026/ICE-and-Ornn-to-Launch-GPU-Compute-Futures-Contracts/default.aspx) | 403. s2.q4cdn.com mirror: robots request 403, skipped. |
| CFTC filings https://www.cftc.gov/filings/ptc/ptc08202618957.pdf and ...18963.pdf | Read. No index values. |
| CFTC comment letter (https://downloads.regulations.gov/CFTC-2026-1850-0058/attachment_1.pdf), docket | 403 bot block. Owner request. |
| Kalshi contract term PDFs (https://assets.kalshi.com/contract_terms/GPUMON.pdf and four others) | Read. Generic wording. |
| Kalshi public API (https://api.elections.kalshi.com/trade-api/v2/series) | Series list fetched once before the Developer Agreement was read. The agreement (https://kalshi-public-docs.s3.amazonaws.com/Kalshi-Developer-Agreement.pdf, s.3.1) bars storing API data except for one's own trading. Stopped; temporary listing deleted; no settlement values collected. |
| kalshi.com pages | Bot check (429). Not accessed. |
| Polymarket (https://polymarket.com/tos) | Terms bar automated collection and use for index calculation without written agreement. Not accessed for values. |

## Third parties
| Route | Result |
|---|---|
| Already held: `private/values/literature.csv` (two student repositories, one paper) | Ornn rows copied into `ornn.csv`; vintages kept separate. |
| blog.barrack.ai, beri.net, enzu.com (two pages), secondsource.io, sotkn.com, cenet.com | Dated values read into `ornn.csv`. Page addresses and dates are in each row. |
| Papers arXiv 2607.12156, 2611.20242; rillor.com; hyperbolic.ai; ccir.io | Method statements and revision finding. Hyperbolic gives only its own monthly and period averages, not copied. |
| Founder and company statements: prnewswire (Hydra Host), coolvector, bidclub (20VC transcript), scuttlebutt, dealroom, galaxy, siliconangle, ibtimes, linkventures | Read; used in section 2 of EVIDENCE.md. No values. |
| computefuturesdata.com, thecube, pokernews, hashrateindex | No usable values or method detail found or page empty. |
| cryptobriefing.com, desilvalawoffices.com | 403. |
| aiwiki.ai | Robots check answered 429. Not fetched. |
| Excluded by robots rules for AI agents, not fetched | aistockwire.com, certifiedstrategic.com, eroteme.ai, tradeinformer.com, blockspace.media, kineticalpha.com, ultrathink.ai, architect.exchange, fintech.tv |
| Web search: patents; job advertisements (one each) | Nothing found. |

## Not tried
- The Block interview with Ornn's chief executive (January 2026): not found.
- Full audio of 20VC, CNBC (2026-04-16) and theCUBE interviews.
- Architect press release of 2026-01-21 and its perpetual-contract specifications (https://architect.co/insights/press/architect-ornn-compute-futures/).
- FalconX note on the forward trade; Odaily and TechFlow articles; YouTube; LinkedIn and X posts (logins).
- Bloomberg Terminal directly.
