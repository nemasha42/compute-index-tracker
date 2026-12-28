# Derivative contracts referencing compute-price indices

All URLs retrieved 2026-12-28 unless stated. Machine-readable version: `contracts.json` (volume and open interest are blank unless the venue's terms were read and allow reuse).

"not found" means I searched and found nothing; it does not prove absence. "Press only" means no exchange or regulator document was checked.

## Summary

| Venue | Contracts | Index | Status | Public volume / OI |
|---|---|---|---|---|
| CME (NYMEX) | GPU1, GPU2 futures | Silicon Data | Filed, approval pending | none (not listed) |
| ICE Futures US | HPR, BKL futures | Ornn OCPI | Announced, no listing date | none |
| ICE | COIL futures | NATIVX | Announced | none |
| Nodal | GPU futures, no ticker | Compute Desk | Announced | none |
| Architect AX | NVDA-* dated futures | Compute Desk | Listed on venue page | login only |
| American Innovation Exchange | futures | Compute Desk | Announced | none |
| PM MTF (EU) | GPU futures | Compute Desk | Trading (press only) | not found |
| Kalshi | binary event contracts | Ornn | No open GPU market | not reproduced (terms not reviewed) |
| Polymarket | binary events; perps | Ornn | Trading | not reproduced (venue terms) |
| Polymarket US | CIVC event contracts | Ornn | Self-certified, not confirmed listed | none |
| Bitget, Gate, OKX, Lighter, Injective | perps | mixed | Trading | not reproduced (venue terms, or terms not reviewed) |
| OTC | swaps | Ornn | Executed | not public |

No option contract on a compute index was found.

## 1. CME Group / NYMEX (GPU1, GPU2)

Primary: NYMEX Submission 26-370, filed 2026-08-11 under CFTC Reg 40.3(a): https://www.cftc.gov/filings/ptc/ptc08112615405.pdf

- Tickers (verified in filing): GPU1 = Silicon Data H100 Rental Index Futures (rulebook ch. 1045); GPU2 = B200 (ch. 1047). Publisher: Silicon Derivatives Inc. ("Silicon Data"). US geography.
- Size 730 GPU-hours. Quote USD per GPU-hour. Tick $0.01 ($7.30); $0.005 for Rule 542.F inter-commodity spreads.
- Months: 36 consecutive monthly. Trading ends last Business Day of the month.
- Settlement: cash. Arithmetic average of SD-H100 (or SD-B200) on-demand settlement prices for each Business Day during the contract month.
- Hours: Globex Sunday 5pm to Friday 4pm CT, daily break 4-5pm. Block minimum 5 contracts, 15-minute reporting.
- Position limits: **not public** (Exhibit B filed under separate cover).
- Dates: announced 2026-05-12 (https://www.cmegroup.com/media-room/press-releases/2026/5/12/cme_group_and_silicondatapartnertolaunchfirstcomputefutures.html); Oct 5 launch announced 2026-08-11 (https://www.prnewswire.com/news-releases/cme-group-and-silicon-data-to-launch-compute-futures-on-october-5-to-unlock-new-way-to-hedge-ai-risks-302848593.html); CFTC 45-day extension 2026-09-21 to 2026-11-09 (https://www.cftc.gov/filings/documents/2026/orgdcmnymexcompcontr260921.pdf); launch postponed 2026-09-28 (Globex notice, seen second-hand); NYMEX consented 2026-11-04 to extend review to 2027-01-08 (https://www.cftc.gov/filings/documents/2026/orgdcmnymexvolexten261105.pdf).
- CFTC product records: https://www.cftc.gov/IndustryOversight/IndustryFilings/TradingOrganizationProducts/62544 and /62545. The CFTC record for GPU1 (62544) read "Approval Pending" when checked on 2026-12-28; /62545 was not opened in that check.
- Volume/OI: none until listed. CME says it will publish daily on its website.
- Collection: **not allowed**. cmegroup.com refused a scripted robots.txt request (403) and stated that automated tools are prohibited by its Data Terms of Use. Do not collect from it without a licence.

## 2. ICE

### HPR (OCPI H100) and BKL (OCPI B200)
Primary: ICE Futures U.S. exchange notice 2026-09-29: https://www.ice.com/publicdocs/futures_us/exchange_notices/ICE_Futures_US_Exchange_Notice_ORNN_Compute_4Q2026_20260929.pdf
- Publisher: Ornn. Clearing venue: ICEU (notice). Announced 2026-05-19 (https://ir.theice.com/press/news-details/2026/ICE-and-Ornn-to-Launch-GPU-Compute-Futures-Contracts/default.aspx).
- Size: number of hours in the contract month (BKL wording: "Contract Period"). USD. Tick $0.001 per GPU/hour (the notice also uses "per contract" quotation wording; units are inconsistent).
- Settlement: cash, average of the daily OCPI prices for the contract month. The daily price averages hourly GPU prices.
- Up to 24 consecutive monthly. Last trading day: last business day of month. Payment: second clearing business day after.
- Trading 19:50-18:00 ET; daily settlement window 14:28-14:30 ET.
- Status: pending the comment period; "no listing date or timeline has been set". The notice says hypothetical daily settlements are available on the exchange's own platform from 2026-10-05.
- Position limits: not stated. Volume/OI: none. A separate CFTC product filing was not located.
- ICE robots.txt allows /publicdocs. Terms page is script-rendered and was not reviewed. ICE market data normally needs a licence (assumption, not verified).

### NATIVX COIL
Announced 2026-07-01 (https://ir.theice.com/press/news-details/2026/ICE-and-NATIVX-to-Launch-Energy-Normalized-Compute-Futures-Contracts/default.aspx): USD cash-settled, "later this year", subject to regulatory processes. Ticker, size, tick, months, averaging window, limits, filing: not found. The robots.txt of ir.theice.com was recorded as allowing access (crawl-delay 10), but `indices.md` records a 403 from the site; treat it as not reachable by script.

## 3. Nodal Exchange with Compute Desk
Announced 2026-09-03 (https://www.nodalexchange.com/wp-content/uploads/Nodal-Exchange-and-Compute-Desk-to-launch-Compute-Futures-Contracts-Sep-3-2026.pdf). Cleared by Nodal Clear; settles against Compute Desk daily blended GPU indexes (Hopper, Blackwell); "available this year, subject to regulatory compliance". Tickers, specs, limits, filing: not found. robots.txt allows (crawl-delay 10); terms not reviewed.

## 4. Architect

### AX (Bermuda; outside CFTC)
- Products page (https://architect.co/international/products/) lists NVDA-{H100,H200,B200,B300}-{2026-SEP, 2026-DEC, 2027-MAR}: tick 0.001, lot 1, initial margin 20%, maintenance 15%. 730 GPU-hours per a press tracker (https://www.coinperps.com/learn/gpu-compute-perps-explained); not confirmed.
- The SEP 2026 rows are past expiry and DEC 2026 is at expiry, so the page may be stale.
- Settlement: the generic AX dated-futures rule is the official index price **on the expiration date**, not a monthly average (https://docs.architect.exchange/guides/funding-settlement/dated-futures.md). Confirm per product.
- Earlier H100 perpetual on Ornn (announced 2026-01-21, https://www.prnewswire.com/news-releases/architect-financial-technologies-partners-with-compute-index-provider-ornn-to-launch-exchange-traded-futures-on-gpu-and-ram-prices-302666613.html; live about 2026-04-03, https://x.com/Architect_Fi/status/2040068321643516034); since delisted (press tracker).
- Limits, filing: not found. Volume/OI: login only. architect.co robots allows general agents, blocks named AI crawlers.

### American Innovation Exchange (US DCM acquired)
Announced 2026-05-28 (https://www.prnewswire.com/news-releases/architect-financial-technologies-to-launch-us-futures-exchange-for-compute-and-ai-commodities-following-dcm-acquisition-302784564.html). No product filing found. Architect's CFTC comment: https://downloads.regulations.gov/CFTC-2026-1850-0042/attachment_1.pdf

## 5. PM MTF Ltd (Perpetuals.com), EU MiFID II venue
Press release only: trading began 2026-12-03, cash-settled on Compute Desk DESK indexes (US 1-year reserved rental). https://www.financialcontent.com/article/accwirecq-2026-12-3-perpetualscom-and-compute-desk-bring-benchmark-settled-gpu-compute-futures-to-an-eu-regulated-trading-venue . Tickers, specs, volume, regulator filing: not found.

## 6. Kalshi (CFTC DCM)
- Series (https://api.elections.kalshi.com/trade-api/v2/series): KX{H100,H200,B200,A100,RTX5090} with suffixes W, WS, Q, MS, MON, MAX; KXRTXPRO6000{W,MON}; test-named B200 series and KXB100MS; DDR5 and token-price series. Index: Ornn.
- Terms: https://assets.kalshi.com/contract_terms/GPUMON.pdf (also INDEXVALUE, GPUAVGA, GPUA, GPUW, TOKENS); certifications under https://assets.kalshi.com/regulatory/product-certifications/
- In the three terms read (GPUMON, INDEXVALUE, GPUAVGA): $1 binary, tick $0.01, position accountability $25,000 per strike per member, expiry 10:00 AM ET within a week of period end, later revisions ignored, no data resolves No.
- Averaging: monthly-average markets use the arithmetic mean of hourly Ornn values in the month, 2 decimals (market rules text). MON markets use the value on the last day.
- State: the public API showed **no open GPU-index market**. MS, MAX and DDR5 markets, including 2027 expiries, closed 2026-12-07 with result "scalar".
- Lifetime volume: not reproduced (terms not reviewed).
- Press says compute markets were removed in August 2026 amid CFTC scrutiny with a staged return planned (https://www.tokenpost.com/news/regulation/60776; Bloomberg, paywalled: https://www.bloomberg.com/news/articles/2026-11-18/kalshi-turns-to-compute-desk-in-renewed-push-for-gpu-futures). This does not match the 2026-12-07 closing date in the API; cause not established. A claim of US Commerce Department pressure is press only (https://cryptobriefing.com/kalshi-ai-compute-futures-commerce-department/).
- KXCMECOMPUTE is a market about CME's launch, not an index contract.
- Collection: API and assets hosts have no robots.txt; kalshi.com serves a bot checkpoint (not bypassed). Data terms not reviewed.

## 7. Polymarket

### International event contracts
- Search API (https://gamma-api.polymarket.com/public-search?q=GPU%20rental&limit_per_type=50&events_status=active): 43 active events. Events are geo-restricted. Compute markets since 2026-02-03 (secondary).
- Monthly-average events (Ornn OCPI, launched 2026-11-25, Dec 2026 to Dec 2028): settle on the arithmetic mean of **finalized daily** values dated in the month, rounded to cent; later revisions ignored; 7-day correction window. Note this is daily values, whereas Kalshi used hourly.
- Volume and open interest (all events): not reproduced (venue terms).

### Perpetuals
Spec: https://docs.polymarket.com/perps/learn-about-trading/markets/compute.md
- H100-USD (live 2026-11-26), B200-USD, B300-USD. Ornn; index is the mean of the latest 24 consecutive hourly prints; 1 contract = 1 GPU-hour; tick 0.001; $10 minimum; hourly funding capped 4%; max 3x (H100); index freezes if prints are over 120 minutes old. US and Canada blocked (press). The venue page still calls B200/B300 "planned for Nov 27"; a press tracker says launched.
- Volume and open interest: not reproduced (venue terms).
- Position limits: tiered leverage only; order caps $50k market, $250k limit.

### Polymarket US (QCX LLC, CFTC DCM)
Compute Index Value Contracts self-certified 2026-08-20, listing no earlier than 2026-08-24: https://www.cftc.gov/filings/ptc/ptc08202618963.pdf . $1 notional, tick $0.001-$0.01, position accountability $25,000, no position limits. Ornn H100 SXM, H200, A100 SXM4, RTX 5090, B200 and token indexes. Over a multi-day period the contract pays if **any** daily value meets the condition. Press says not yet live.

Collection: polymarket.com robots allows all, but the Terms of Use (https://polymarket.com/tos) prohibit robots and data-mining tools on the site and interfaces. Get legal reading before collecting, including via gamma-api.

## 8. Crypto perpetuals (API snapshot about 21:55 UTC)

| Venue | Ticker | Index | Listed | Tick / max leverage | Last | 24h volume | Open interest |
|---|---|---|---|---|---|---|---|
| Bitget | H100USDT | Silicon Data (press) | 2026-09-08 | 0.001 / 10x | not reproduced (venue terms) | not reproduced (venue terms) | not reproduced (venue terms) |
| Bitget | B200USDT | Silicon Data (press) | 2026-09-08 | 0.001 / 10x | not reproduced (venue terms) | not reproduced (venue terms) | not reproduced (venue terms) |
| Gate | H100_USDT | not named | 2026-09-09 | 0.001 / 10x | not reproduced (terms not reviewed) | not reproduced (terms not reviewed) | not reproduced (terms not reviewed) |
| Gate | B200_USDT | not named | 2026-09-09 | 0.001 / 10x | not reproduced (terms not reviewed) | not reproduced (terms not reviewed) | not reproduced (terms not reviewed) |
| OKX | H100-USDT-SWAP | not reproduced (venue terms) | 2026-10-02 (tracker) | not reproduced (venue terms) | not reproduced (venue terms) | not reproduced (venue terms) | not reproduced (venue terms) |
| Lighter | H100 (182) | Ornn (press) | 2026-05-23 | 0.0001 / 10x | not reproduced (terms not reviewed) | not reproduced (terms not reviewed) | not reproduced (terms not reviewed) |

- All: no expiry, funding-based (Bitget/Gate 8h).
- OKX: only the contract's existence and listing date are given, cited to Coinperps (https://www.coinperps.com/learn/gpu-compute-perps-explained, retrieved 2026-12-28), not to OKX's API.
- Lighter: the minimum order is 2 units and USD 10. That is not the contract size, which has not been verified.
- APIs: api.bitget.com/api/v2/mix/market/{tickers,contracts}; api.gateio.ws/api/v4/futures/usdt/{contracts,tickers}; mainnet.zklighter.elliot.ai/api/v1/orderBookDetails.
- Announcement: https://www.bitget.com/blog/articles/gpu-compute-perpetuals-ai-rental-prices ; https://invezz.com/news/2026/09/08/bitget-launches-h100-and-b200-gpu-compute-perpetuals/
- Injective SICI basket perp (LO:TECH, launched 2026-10-26, 10x): https://injective.com/blog/super-intelligence-compute-index ; volume/OI not retrieved.
- Closed: Injective Helix H100 (last trade 2026-05-12); Hyperliquid xyz/para/io H100 (API shows delisted); Squaretower (https://ccir.io/research/compute-derivatives-cftc).
- Volume since launch: not reproduced for any venue (terms bar it or were not reviewed).

### Collection permissions
- OKX terms (https://www.okx.com/help/okx-api-agreement) forbid publishing or redistributing market data without written consent: **do not use its API or display its data on the public site**.
- Bitget terms (https://www.bitget.com/support/articles/360014944032) prohibit bots and scripts that access or monitor the platform: treat as not allowed pending review.
- Gate docs refused the request (403); terms not reviewed. Lighter terms page not readable without scripts; not reviewed. Injective terms not reviewed.

## 9. OTC
- FalconX: first OTC compute swap/forward, OCPI H100, FalconX as dealer, announced 2026-05-27 (https://www.falconx.io/newsroom/falconx-executes-first-otc-compute-forward-trade). Size, tenor, window, volume not public.
- Ornn says the first compute swap using cleared prices was executed December 2025 (ICE release above; issuer claim).
- A June 2026 Polymarket institutional block trade (FalconX, AneraLabs): secondary reports only.
- Named broker screens (Marex, StoneX, TP ICAP): not found.

## 10. Pipeline and not found
- OneChronos DCM and SEF applications pending; PMEX Markets (Liquid Compute) applied for DCM and DCO; Gemini evaluating compute contracts (seen in research, primary filings not checked).
- SEC filings for ETFs that would hold compute futures (funds, not index contracts): https://www.sec.gov/Archives/edgar/data/0002078265/000207826526000352/485APOS_Compute.htm ; https://www.sec.gov/Archives/edgar/data/0001174610/000117461026000207/f45350d1.htm
- No compute contract found at Coinbase, Kraken, Cboe, Bitnomial, SGX, Abaxx.
- CFTC request for comment on compute derivatives: https://www.cftc.gov/PressRoom/PressReleases/9286-26 (2026-08-19); 91 FR 54259, comments closed 2026-10-20 (https://public-inspection.federalregister.gov/2026-17163.pdf).

## Needs a human
1. CME data: licence or permission; the website refuses automation.
2. Permission or legal review before collecting or republishing from Polymarket, OKX, Bitget, Gate, Lighter, Kalshi, ICE, Nodal.
3. Architect AX volume/OI and contract specs: behind login.
4. Bloomberg article: paywalled.
5. SEC EDGAR automated access asks for contact details in the request; none were supplied.
6. Kalshi website: bot checkpoint, not bypassed.

Note: figures above were gathered by one-off research requests; this does not mean a scheduled collector may repeat them.
