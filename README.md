# Compute Index Tracker

**Page: https://nemasha42.github.io/compute-index-tracker/**

Several firms publish an index of what it costs to rent AI chips (GPUs) or to buy AI model usage (tokens). Futures contracts that pay out on some of these indices have been filed or announced. This project lists those indices and contracts, records the values we are allowed to record, and helps answer one question: if you hedge with a given index, how well does it follow what you actually pay?

The gap between your cost and the index is called the **basis**. The danger that the gap moves is **basis risk**.

Read [REPORT.md](REPORT.md) for what was built, what does not work yet and what to do next. Read [NEEDS_HUMAN.md](NEEDS_HUMAN.md) for the list of actions only a person can take.

## How to read each page

| Page | What it shows | How to read it |
|---|---|---|
| [Index levels](https://nemasha42.github.io/compute-index-tracker/) | Latest value, date and 30-day change of each index we may record, with a chart | Check "As of" first. Some indices are in USD per GPU-hour, some in points on the publisher's own scale. Points from two publishers cannot be compared directly. "Provisional" means the publisher may still revise the value |
| [Basis](https://nemasha42.github.io/compute-index-tracker/basis.html) | A calculator: choose GPUs, provider type, region and term, or paste your own cost history, and compare with an index | See the next section |
| [Futures](https://nemasha42.github.io/compute-index-tracker/futures.html) | Contracts and swaps that refer to a compute index: exchange, index, size, settlement rule and status | "Filed" or "announced" means it is not trading. Contract facts are kept by hand and carry the date they were checked |
| [Methodology](https://nemasha42.github.io/compute-index-tracker/methodology.html) | How each index is described, whether its method page has changed, and whether public prices can reproduce it | "Too few observations" is the expected answer until there is more history |
| [Data](https://nemasha42.github.io/compute-index-tracker/data.html) | Downloads, the state of every source, and how many rows were left out and why | "not_collected" means we chose not to collect, usually because of the publisher's terms. It is not an error |

### Reading the calculator

- **Current basis**: your cost minus the index. Positive means you pay more than the index.
- **Annual basis volatility**: how much that gap moves. Lower is better for a hedge.
- **HE1**: the share of cost risk removed by buying one unit of index per unit of cost. 80% is a good hedge, 0% does nothing, and a negative number means the hedge adds risk.
- **HE\***: the same with the best ratio chosen afterwards. It flatters the hedge; treat it as an upper limit.

If there is not enough data, the page says how much is missing and shows no number.

You can paste an index series of your own. It stays in your browser tab and is not sent or saved. Your licence for that series must allow analysis; being able to see the numbers is not enough.

## How it updates

A scheduled job on GitHub is set to run every Monday and Thursday at 15:17 UTC (GitHub may start it later). It reads the permitted pages, adds what it saw to the record in `data/ledger`, repeats the calculations and republishes the site. No computer of yours needs to be on, and no AI model runs in the job.

Records are only ever added. A mistake is fixed by adding a correction, so the original stays visible. If a source fails, the others continue and the page shows when that source last worked. If the whole job stops, the page shows a warning after five days.

## What it cannot tell you

- **How well a real futures hedge would work.** No index that a futures contract settles on is collected, because the publishers' terms prohibit it or do not clearly allow it. You need your own licensed copy of such an index.
- **What large customers really pay.** We record public list prices, not negotiated ones.
- **Much about the past.** Almost no provider publishes old prices, so our price history starts on 28 December 2026. Hedge results need about 15 weeks of twice-weekly data, and more if prices or indices do not move.
- **Regional differences, for now.** The current price pages used for the main GPUs do not give a usable region.
- **The hidden recipe of an index.** A close match to public prices shows that they move together, not that the publisher uses those prices.
- **How much the contracts trade.** Trading volume and open interest are not shown, because exchange data is commonly licensed.

This is research, not investment or legal advice.

## Licences and credits

Index values come from these publishers. We round and convert values for display; charts and calculations are ours.

| Source | Terms |
|---|---|
| [GPURentalPrices](https://gpurentalprices.com/gpu-price-index) (GRPI) | CC BY 4.0 |
| [Spheron](https://www.spheron.network/gpu-price-index/) (SGPI) | CC BY 4.0 |
| [Babbage Index](https://www.babbageindex.com/methodology) | CC BY 4.0, only for data dated up to 31 December 2026 |
| BenchLM Token Price Index | CC BY-NC 4.0: non-commercial use only |
| ModelPriceWatch LLM Price Index | Publisher's own terms; credit required |

List prices come from the public pages of Clore.ai, Cirrascale, Modal, Jarvislabs and Google Cloud. We read their terms and found no clause that bars this use. That is our reading, not permission from them and not legal advice.

If you reuse the downloads, follow each source's licence. Downloads that include BenchLM values may not be used commercially.

No licence has been chosen for this project's own code and text, so by default others have no right to reuse them.

## For developers

See [CLAUDE.md](CLAUDE.md) for commands and rules, and [ARCHITECTURE.md](ARCHITECTURE.md) for the design. Research notes are in `research/` and independent code reviews in `reviews/`.
