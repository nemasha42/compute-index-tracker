# Report

Written 28 December 2026. Figures in this part are from that day. The section "Can public prices reproduce each index?" at the end is rewritten by each automatic run.

**Page: https://nemasha42.github.io/compute-index-tracker/**

## In short

- The page is live, and the parts that collect, store, calculate and publish all work.
- It cannot yet measure the basis risk of a real futures hedge. **No index that a futures contract settles on is collected**: the main publishers prohibit it and the others do not clearly allow it.
- With the data we may use, there is not enough history for any hedge result. The earliest is about 15 weeks away, and could be later.
- Published studies suggest the problem is real. We found **no evidence that anyone will pay** to solve it.
- The two most useful things you can do are to ask the publishers for permission and to talk to five to ten possible customers.

## 1. What was built

| Part | State |
|---|---|
| Research | 24 families of indices, the futures and swaps that refer to them, 40 possible price sources, and the market |
| Permanent record | Two real runs on 28 December, about 30 minutes apart: 300 index values and 1,997 price rows. Records can only be added; the checks pass |
| Automatic collection | Set for Mondays and Thursdays at 15:17 UTC. Both runs so far were started by hand |
| Page | Five sections: index levels, basis calculator, futures, methodology, data downloads |
| Basis calculator | Compares public prices, your own costs or another index with each index. What you paste stays in your browser |
| Regression | Tests whether public prices can reproduce an index. It works on artificial data and has no real result yet |
| Checks | 154 Python tests and 30 JavaScript tests pass. Two independent reviews raised 42 findings. The project log records them as fixed, except that old figures remain in the public history and some Silicon Data addresses remain in files. I spot-checked about a dozen fixes and they hold |

Index values come from five publishers: GPURentalPrices, Spheron, Babbage, BenchLM and ModelPriceWatch. They give 20 series; 19 more are listed with the reason they are not collected. Prices come from Clore.ai, Cirrascale, Modal, Jarvislabs and Google Cloud.

## 2. The main limit: futures indices are off limits

| Index | Contracts that refer to it | Why we do not collect it |
|---|---|---|
| Silicon Data | CME GPU1 and GPU2: filed, not trading | Terms prohibit storing or republishing |
| Ornn | ICE HPR and BKL: announced, no listing date. Also Kalshi and Polymarket | Terms prohibit collection, dashboards and derived indices |
| Compute Desk (General Index) | Nodal: announced. Architect AX: listed, trading not verified by us | Terms unclear, leaning no |
| NATIVX COIL | ICE: announced | Terms not settled, and no values are published |

What this means for measuring basis risk:

- **You can** use the calculator with an index series you are licensed to analyse. This is the only way to get a real answer today. Free access is too short: publishers show about 30 to 90 days.
- **You can** see how the method works on the openly licensed indices. No futures contract settles on those, so the result is a demonstration.
- **You cannot** see on the page how far your costs are from a CME, ICE or Nodal settlement index.

The CME contracts are still under review by the US regulator, now extended to [8 January 2027](https://www.cftc.gov/filings/documents/2026/orgdcmnymexvolexten261105.pdf). ICE has given [no listing date](https://www.ice.com/publicdocs/futures_us/exchange_notices/ICE_Futures_US_Exchange_Notice_ORNN_Compute_4Q2026_20260929.pdf).

## 3. What failed or falls short

**Data**
- **Usable prices are thin.** In the latest run, 884 of 1,000 price rows are Clore marketplace offers with no known billing period, so no hourly price can be worked out. Most usable prices come from Google Cloud (92 rows) and Jarvislabs (8). On-demand H100 rests on two providers.
- **No regional comparison yet.** None of the H100, H200 or B200 prices has a usable region.
- **Spheron has not updated since 11 December.** It is the only collected GPU index in USD per GPU-hour. If it stays frozen, the waiting times on the page will not be met.
- **Most index history is not about GPU rental.** The longest histories are for AI token prices. GPURentalPrices and Babbage are in points, so a basis in dollars cannot be calculated for them.
- **Babbage ends soon.** Its open licence covers data only up to 31 December 2026.

**Coverage against the brief**
- "Every published index" is met as a list, not as data. History is shown only where the publisher shows it and allows reuse.
- Methods are not summarised for Silicon Data and Ornn, because their terms bar it. The S&P Platts method could not be opened.
- Trading volume and open interest are not shown for any contract. Exchange data is commonly licensed.
- No option contract on a compute index was found.
- Some market claims come only from search summaries and are marked [search].

**Faults found in this review, not fixed**
- The Methodology page prints Silicon Data's web address as plain text. It is not clickable.
- Some GPUs may appear twice in the calculator's list, for example "A100 · a100" and "A100 · a100-unspecified". The second means the seller did not say which version.
- The page asks for local copies of four method documents that had already been saved.
- The record of each run leaves blank the field for which version of the code produced it.
- Notes on AI token indices say "different GPU model". They should say the index does not measure GPU rental at all.
- An internal build note (`tasks/03-collector.md`) lists sources as allowed that no longer are. The collector does not use it.

**One incident:** early in the research, some Ornn pages were read before its terms, and one GetDeploying page was read although the site asks robots not to. No values from either are on the page. This should not be repeated.

## 4. What needs you

[NEEDS_HUMAN.md](NEEDS_HUMAN.md) gives the exact steps and a message you can send. In order of importance:

1. Ask **Silicon Data, Ornn and Compute Desk** for permission to show their values, even delayed. This matters most for the product.
2. **Talk to five to ten** smaller GPU clouds and private lenders about whether they would pay.
3. **Before 1 January 2027:** re-read the [Babbage licence](https://www.babbageindex.com/methodology) or ask for an extension.
4. **On 31 December, after 15:17 UTC:** check that the first automatic run worked.
5. Ask **Microsoft, Amazon and Oracle** for written permission to use their price lists. Read [Oracle's terms](https://www.oracle.com/legal/terms/) in a browser, and confirm which terms apply to Google Cloud's price page.
6. Decide whether to remove the remaining Silicon Data addresses from the files.
7. Decide whether to erase old third-party figures from the public history.
8. Turn on protection that stops the record from being overwritten.
9. If this becomes a business: replace or license BenchLM (non-commercial only), and choose a licence for the code.
10. Open the sources marked [search] before quoting them.
11. Save copies of method pages when they change.

## 5. Top three product angles

The order is a judgement. **For all three, we found no evidence of willingness to pay**: no interviews were done, no price was tested, and no purchase or survey about this problem was found. The full ranking of seven is in [research/pmf.md](research/pmf.md), with sources in [research/pmf_evidence.md](research/pmf_evidence.md). Links marked [search] were seen only in a search summary.

### Angle 1. Index-fit check: "would this index have hedged my costs?"
**For** smaller GPU clouds, compute buyers and analysts. A first version is the calculator on the page.

- **Evidence for:** indices of the same GPU disagree. Two H100 indices had a weekly correlation of [0.17, or 0.24 on matched data](https://rubenfernandezfuertes.com/papers/2026/2026__fernandez-fuertes-gregoire__compute_futures.pdf). A second study found a hedge on one index removed only [1 to 3% of weekly H100 risk, and 4 to 21% for B200](https://github.com/shivmuru/compute-futures-basis-risk), measured against other indices. A third found a monthly H100 correlation of [0.27 over 24 months](https://bsic.it/compute-futures-settlement-index-modelling/). We found no finished tool that does this check.
- **Evidence against:** the samples are short, and the studies compare indices with each other, not with real bills. There is little to hedge with until US futures trade.
- **Data:** works only if the user pastes a series they are licensed to analyse, or a publisher gives permission.
- **Willingness to pay:** none found. Offer it free, to build trust and find customers for angle 2.

### Angle 2. Hedge-fit report for GPU clouds and their lenders
**For** smaller GPU clouds raising debt, and private lenders. A report per deal: which index, if any, fits the borrower's contracts, hardware and region.

- **Evidence for:** the lending is large. One tracker of 149 debt instruments counts [USD 121 billion secured directly by GPUs](https://ccir.io/). Other estimates run from [USD 48 billion](https://fourweekmba.com/ai-gpu-backed-loans-hit-48-4b-in-2026-47-of-tracked-ai-debt/) [search] to [USD 232 billion](https://dealroom.co/news/181639-ai-chip-backed-debt-hits-232b-nearly-all-raised-in-2026/) [search], depending on the definition. The trading firm DRW told the US regulator that GPU collateral has [no visible forward price](https://downloads.regulations.gov/CFTC-2026-1850-0074/attachment_1.pdf) [search].
- **Evidence against:** we found no lender asking for this. Lenders seem to care more about resale value, and one public comment put the benefit of a rent hedge to a lender's value range at [about 4%](https://www.regulations.gov/comment/CFTC-2026-1850-0035) [search]. Firms already offer lenders [insurance on GPU resale value](https://www.amcompute.com/insights/gpu-residual-value-insurance-incline-accelerant).
- **Data:** the client must supply licensed data, with a licence that allows commercial analysis.
- **Willingness to pay:** none found. It is the clearest route to revenue only because these firms have money and pay per deal. That is our inference.

### Angle 3. Commitment planner: reserve, rent on demand, or resell
**For** AI startups and other buyers. It compares a reservation quote with on-demand rates and expected use.

- **Evidence for:** this is the best-documented pain. AWS raised prices for reserved GPU capacity four times in 2026, and 31% of 114 organisations that reserve capacity said more than a quarter of their AI compute spending went on [reservations they did not use](https://venturebeat.com/infrastructure/the-ai-race-is-raising-companies-bills-from-gpus-to-memory-to-microsoft-365). In one payments dataset, [9.8% of software-buying customers](https://ramp.com/data/who-is-buying-and-selling-gpu-compute) paid a GPU vendor in a year.
- **Evidence against:** it is further from basis risk, and existing cloud-cost tools may already do it. That market was not researched. The survey covers organisations in general, not startups.
- **Data:** the easiest of the three. The user's own quotes and bills are enough, and it does not depend on futures.
- **Willingness to pay:** none found. The pain is documented; paying for a planner is not.

### What to do first
Hold the conversations before building more. If lenders or smaller GPU clouds say they have been asked for a hedge, build angle 2. If buyers talk mostly about unused reservations, look at angle 3. If a publisher grants permission, angle 1 becomes a full product.

This is research, not investment or legal advice.

<!-- regression:start -->
## Can public prices reproduce each index?

As of 2026-12-28, 2 runs. Pre-launch index history requires matching historical prices, absent at launch. Typical error uses predictions by the headline model on dates not used for fitting, from what was known at the time. In-sample errors are optimistic.

| Index | Observations | Status | Typical error per GPU-hour |
|---|---:|---|---:|
| Silicon Data GPU Rental Index series | 0 | not collected | — |
| Silicon Data LLM Token Expenditure Index | 0 | not collected | — |
| Silicon Data RAM Index | 0 | not collected | — |
| Ornn Compute Price Index (OCPI) | 0 | not collected | — |
| Ornn Token Price Index (OTPI) | 0 | not collected | — |
| Compute Desk / GX US GPU Rental indices (DESKH100, H200, B200, B300) | 0 | not collected | — |
| Platts US GPU Compute price assessments | 0 | not collected | — |
| SemiAnalysis GPU Spot-Contract Composite Indices | 0 | not collected | — |
| SemiAnalysis H100 1-year contract price index | 0 | not collected | — |
| NATIVX COIL | 0 | not collected | — |
| Super Intelligence Compute Index (SICI) | 0 | not collected | — |
| 06.ai GPU Compute Price Index | 0 | not collected | — |
| GPU Rental Price Index (GRPI) | 0 | not applicable | — |
| Spheron GPU Price Index (SGPI) B300 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) B300 spot | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) B200 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) B200 spot | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) H200 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) H200 spot | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) H100 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) H100 spot | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) A100 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) A100 spot | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) RTX-PRO-6000 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) RTX-PRO-6000 spot | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) RTX5090 on demand | 0 | insufficient data | — |
| Spheron GPU Price Index (SGPI) RTX5090 spot | 0 | insufficient data | — |
| GetDeploying GPU price trends | 0 | not collected | — |
| Babbage Index | 0 | not applicable | — |
| ComputingPower.org median GPU prices | 0 | not collected | — |
| Price of Compute indices | 0 | not collected | — |
| AIMultiple Cloud GPU Rental Price Index | 0 | not collected | — |
| Rillor Compute Index (RCI) | 0 | not collected | — |
| BenchLM Token Price Index frontier | 0 | not applicable | — |
| BenchLM Token Price Index mid | 0 | not applicable | — |
| BenchLM Token Price Index budget | 0 | not applicable | — |
| ModelPriceWatch LLM Price Index | 0 | not applicable | — |
| gradually.ai LLM Price Index | 0 | not collected | — |
| Standard Token Cost Index (STCI) | 0 | not collected | — |

**Silicon Data GPU Rental Index series**: not collected. No copying, distributing, posting or linking without written consent; no storage of content in a database or retrieval system without consent; personal non-commercial download only. Collect: no. Republish: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Silicon Data LLM Token Expenditure Index**: not collected. No copying, distributing, posting or linking without written consent; no storage of content in a database or retrieval system without consent; personal non-commercial download only. Collect: no. Republish: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Silicon Data RAM Index**: not collected. No copying, distributing, posting or linking without written consent; no storage of content in a database or retrieval system without consent; personal non-commercial download only. Collect: no. Republish: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Ornn Compute Price Index (OCPI)**: not collected. Section 3 bans scraping, systematic collection, historical datasets, publishing on a website or dashboard and derivative indices; robots other than search indexing are banned. Section 6A allows only limited non-systematic quoting of one value for a date with a link and 'Source: Ornn Data LLC'. Collect: no. Republish: no, beyond that narrow quotation. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Ornn Token Price Index (OTPI)**: not collected. Section 3 bans scraping, systematic collection, historical datasets, publishing on a website or dashboard and derivative indices; robots other than search indexing are banned. Section 6A allows only limited non-systematic quoting of one value for a date with a link and 'Source: Ornn Data LLC'. Collect: no. Republish: no, beyond that narrow quotation. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Compute Desk / GX US GPU Rental indices (DESKH100, H200, B200, B300)**: not collected. Compute Desk has no terms page. General Index terms limit GX data to personal non-commercial use and ban copying, downloading, creating indices and reverse-engineering. Collect: unclear, leaning no. Republish: no without permission. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Platts US GPU Compute price assessments**: not collected. Subscription product (Platts Market Data). No public values to collect or republish. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights. The index covers US, but the fit uses all regions.

**SemiAnalysis GPU Spot-Contract Composite Indices**: not collected. Terms ban systematic or automated collection and reproduction. Collect: no. Republish: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**SemiAnalysis H100 1-year contract price index**: not collected. Terms ban systematic or automated collection and reproduction. Collect: no. Republish: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**NATIVX COIL**: not collected. No index page or terms found. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Super Intelligence Compute Index (SICI)**: not collected. No scraping clause found. Silent on republishing. No published fixing found. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**06.ai GPU Compute Price Index**: not collected. No licence or terms page found; CSV downloads are offered openly. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**GPU Rental Price Index (GRPI)**: the index is not quoted in USD per GPU-hour.

**Spheron GPU Price Index (SGPI) B300 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) B300 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) B200 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) B200 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) H200 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) H200 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) H100 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) H100 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) A100 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) A100 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) RTX-PRO-6000 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) RTX-PRO-6000 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) RTX5090 on demand**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**Spheron GPU Price Index (SGPI) RTX5090 spot**: too few observations to fit anything. We have 0; at least 20 are needed. At two runs a week that is about 10 more weeks.

**GetDeploying GPU price trends**: not collected. Terms ban scraping the site. Separate dataset files under /dataset are CC BY 4.0, but the licence grants no extra automated access. Collect HTML: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Babbage Index**: the index is not quoted in USD per GPU-hour. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**ComputingPower.org median GPU prices**: not collected. No scraping or systematic harvesting without written permission. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Price of Compute indices**: not collected. Not read: pages timed out. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**AIMultiple Cloud GPU Rental Price Index**: not collected. Personal use only. Collect: no. Republish: no. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Rillor Compute Index (RCI)**: not collected. No scraping or reuse clause found. Values withheld. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**BenchLM Token Price Index frontier**: the index is not quoted in USD per GPU-hour.

**BenchLM Token Price Index mid**: the index is not quoted in USD per GPU-hour.

**BenchLM Token Price Index budget**: the index is not quoted in USD per GPU-hour.

**ModelPriceWatch LLM Price Index**: the index is not quoted in USD per GPU-hour.

**gradually.ai LLM Price Index**: not collected. CC BY 4.0 is stated for the chart only; nothing covers the table data. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.

**Standard Token Cost Index (STCI)**: not collected. MIT licence. Inactive, no current public fixing. This index is built from undisclosed, so these weights describe a public stand-in, not the publisher's own weights.
<!-- regression:end -->
