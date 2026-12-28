# Product-market fit: who needs this, and what to build

Written 2026-12-28 from `pmf_evidence.md`, `indices.md` and `contracts.md`, where the sources and dates for each claim are listed. Links appear here only for claims added or re-checked during this review.

How sure each claim is:
- **[checked]** the source page was read.
- **[search]** seen only in a search summary; open the page before relying on it.
- **[judgement]** my inference, not a sourced fact.

"Basis" is the gap between what a firm really pays or earns per GPU-hour and the index its hedge settles on.

## Short answer

1. The need is real on paper but not yet proven in the market. No survey, interview or purchase was found that shows firms paying to measure compute basis.
2. The first evidence says the problem is large. Published H100 indices barely move together, so a hedge on one index may remove very little of the risk of a firm priced on another.
3. No tool was found that lets a firm enter its own costs and see the fit to each index. Not found is not proof that none exists.
4. The largest obstacle is data rights, not technology. We may not collect any index that a futures contract settles on.
5. Best first product: a free index-fit check that runs in the user's browser. Best route to revenue: a hedge-fit report for GPU-cloud borrowers and their lenders, made with data the client is licensed to use.

## The data-rights limit, which affects every angle

| Index | Contracts settling on it | What we may do |
|---|---|---|
| Silicon Data | CME GPU1 and GPU2 (filed, not trading) | Terms prohibit storing or republishing values. They also bar summaries and, as recorded, links without consent |
| Ornn | ICE HPR and BKL (announced, not trading), Kalshi, Polymarket | Terms prohibit collection, dashboards and derived indices |
| Compute Desk / General Index | Nodal, American Innovation Exchange (both announced); Architect AX (listed); PM MTF (trading, press only) | Unclear, leaning no. Its administrator's website terms also bar analysing the data, reverse-engineering it and building indices |

The workaround is that the user pastes an index series they hold a licence to analyse. Being able to see the values is not enough. It is read in the browser and never sent to us or stored. This has four limits:

- **The user's licence still applies.** Pasting into a local tool is probably closer to using a spreadsheet than to republishing, but that is [judgement], and the customer licences were not read. The page should tell users to check.
- **Compute Desk needs a licence that covers analysis.** General Index's website terms bar analysing its data, so values copied from the public pages must not be pasted in. A customer agreement may allow it; none was read.
- **Free access is too short to give an answer.** Silicon Data shows about 30 days free, Ornn's free tier about 3 months, and Compute Desk 90 days. Three months is about 12 weekly changes. If the measured correlation is 0.2 on 12 changes, the true value could be anywhere from about -0.4 to 0.7 (my arithmetic). A useful answer needs a paid subscription, a Bloomberg terminal or permission.
- **Compare, do not reverse-engineer.** The tool should not estimate an index's hidden weights from a pasted Silicon Data, Ornn or Compute Desk series.

Without a pasted series, the calculator can only use openly licensed indices (mainly gpurentalprices.com, daily since 2026-07-05). No futures contract settles on them, so the result shows how the method works. It does not measure the basis on a real hedge.

## Who carries the risk

| Who | Exposure | How strong is the evidence | Likely to pay? [judgement] |
|---|---|---|---|
| Large GPU clouds (CoreWeave, Nebius) | Small in the short term because revenue is contracted; the risk is at renewal, in unsold capacity and in customer default | Medium: company filings [search] | Can pay, but have their own analysts |
| Smaller GPU clouds | Probably the most direct: short contracts and marketplace sales, one hardware type, often one region | Weak: no source gave their contract mix | Yes, if a lender asks for a hedge |
| AI startups and other buyers | Rising rates and reservations they do not fully use | Medium for the pain, none for wanting a price hedge | Little for hedging tools |
| Companies selling fixed-price AI services on rented GPUs | Fixed income, floating cost | Weak: one commentator's argument [checked] | Unknown |
| Lenders against GPUs | Value of the hardware and re-lease rates, more than hourly rent | Medium for the size of lending; weak for demand for rent hedges | Yes, per deal |
| Trading desks | Spreads between indices | Medium: named firms are active [search], trading is thin | Yes, but they buy direct from publishers |

What supports this:

- **Indices disagree.** Two publishers' H100 indices had a weekly correlation of 0.17, or 0.24 on a matched sample ([HEC Montréal paper](https://rubenfernandezfuertes.com/papers/2026/2026__fernandez-fuertes-gregoire__compute_futures.pdf)) [checked]. Squaring 0.17 gives hedge effectiveness of about 3%.
- **A second study agrees.** Independent notebooks using the Silicon Data index as the hedge found 1 to 3% of weekly H100 risk removed against three other indices, and 4 to 21% for B200 ([shivmuru](https://github.com/shivmuru/compute-futures-basis-risk)) [checked]. Monthly H100 changes correlated 0.27 over 24 months in a third ([BSIC](https://bsic.it/compute-futures-settlement-index-modelling/)) [checked].
- **Caution.** Samples are short, some indices are slow to update, and Compute Desk prices one-year terms while others price on-demand use. All three studies compare indices with each other, not with a real firm's bills. Weak agreement may be partly noise.
- **Buyers feel price pressure.** AWS raised reserved GPU prices four times in 2026, and 31% of 114 organisations that reserve capacity said more than a quarter of their AI compute spend went on unused reservations [checked].
- **The spending is concentrated.** 9.8% of Ramp's software-buying customers paid a GPU vendor in the past year [checked].

What argues against it:

- **There is little to hedge with yet.** The CME and ICE contracts are not trading. CFTC review of the CME contracts was extended to 2027-01-08 [checked].
- **Buyers may want guaranteed capacity more than a fixed price.** Margin calls could also drain a small GPU cloud's cash, and listed contracts are shorter than GPU loans ([Friedman, 2026-11-16](https://davefriedman.substack.com/p/four-obstacles-to-compute-hedging)) [checked, opinion].
- **A rent hedge may do little for lenders.** One public comment put the improvement in a lender's value range at about 4% [search].

## What they use today

- GPU clouds: long take-or-pay contracts and customer prepayments.
- Buyers: reservations, multi-year commitments and resale of unused capacity.
- Lenders: contracted cash flow, guarantees, appraisals and, since late 2026, insurance on GPU resale value.
- Desks: paid index data, private trades and crypto perpetuals.
- Everyone: probably a spreadsheet comparing invoices with an index [judgement].

## Competitors

"Can pay" is my judgement throughout. "Not found" means looked for and not seen.

| Competitor | Same customers and same job? | Price, and can that customer pay it? | Traction |
|---|---|---|---|
| Silicon Data | Same customers. Sells its own index, not a neutral comparison | USD 998 a month for Pro. Fine for desks, lenders and larger clouds; steep for startups | USD 30.5m raised, CME and DRW among investors; 1,000+ registered users (its claim) [checked] |
| Ornn | Same customers; also sells its own index | Not public, so unknown | USD 33m raised; 400+ firms (its claim) [search] |
| Compute Desk / General Index | GPU clouds, desks, exchanges; own index | Not public; probably institutional | USD 45m raised; chosen by several venues [search] |
| SemiAnalysis, S&P Platts | Large firms and investors | By subscription, prices not public; large firms only | SemiAnalysis is on Bloomberg; Platts launched 2026-12-01 |
| CCIR | Lenders and investors; tracks debt, not a firm's basis | No price shown | 149 debt instruments tracked; no customers named [checked] |
| American Compute, Arbol | Lenders; insure resale value, a neighbouring job | Not public; probably fine per deal | Launched October and November 2026; no policy counts |
| computefuturesdata.com | People following the contracts; no prices, no calculator | No price shown | None shown [checked] |
| shivmuru notebooks, academic papers | Researchers; closest to the same analysis | Free, but needs Bloomberg data and coding skill | 0 stars on GitHub [checked] |
| gpurentalprices.com, Spheron, 06.ai, GetDeploying | Buyers comparing prices; no basis analysis seen | Free | Usage not found |
| SF Compute, Compute Exchange | Buyers and sellers; resale instead of hedging | Fees not fully public | SF Compute raised USD 40m; Compute Exchange claims USD 1bn+ of supply [search] |
| FalconX and other dealers | Institutions; sell the hedge itself | Not public | One announced trade |
| In-house spreadsheet | Everyone; the real competitor | Staff time | Not measured |

Index publishers could add a calculator quickly. They are less likely to publish that a rival's index fits a customer better. Neutrality is therefore the most defensible difference [judgement].

## Ranked product angles

Ranked on evidence of the problem, a buyer who can pay, the gap left by competitors, data rights, and how soon it can be built. The order is my judgement.

### 1. Index-fit check: "would this index have hedged my costs?"
- **For:** smaller GPU clouds, compute buyers, analysts.
- **What:** enter a GPU mix or paste your own cost history, then see the gap to each index, how much it moves, and how much risk a hedge would have removed. "This index does not fit you" is a valid result.
- **Evidence for:** three studies show weak agreement between H100 indices; no equivalent tool was found.
- **Competitors:** notebooks that need Bloomberg data; spreadsheets. No finished product found.
- **Data rights:** workable only through a pasted series that the user is licensed to analyse. Openly licensed indices serve as a demonstration. Users without paid data get a weak answer.
- **Money:** free. It builds credibility and finds customers for angle 2.
- **Confidence:** medium that the gap exists; low that many people will use it before US futures trade.

### 2. Hedge-fit report for GPU-cloud borrowers and their lenders
- **For:** smaller GPU clouds raising debt, and private lenders.
- **What:** a per-deal report comparing the borrower's contracts, hardware and region with each possible settlement index, including cash needed for margin and the mismatch between contract and loan length.
- **Evidence for:** GPU-backed lending is large, though estimates range from USD 48bn to 232bn by definition. DRW told the CFTC that GPU collateral has no visible forward price [search]. These buyers can pay per deal.
- **Evidence against:** no lender was found asking for such a report. Lenders care more about resale value, and one estimate says a rent hedge helps little.
- **Competitors:** American Compute, CCIR and Silicon Data serve the same lenders on valuation. None was seen offering a neutral comparison of indices.
- **Data rights:** the client supplies licensed data under its own agreement. Commercial use must be checked with the publisher each time; for Compute Desk, the administrator's website terms allow only non-commercial use and bar analysis, so the client needs a licence covering both.
- **Money:** the clearest route to revenue. No price has been tested.
- **Confidence:** medium-low.

### 3. Commitment planner: reserve, rent on demand, or resell
- **For:** AI startups and other compute buyers.
- **What:** compare a reservation quote with on-demand rates and expected use, showing the cost of unused hours.
- **Evidence for:** the best-documented buyer pain (AWS increases, unused reservations). It works without any futures market.
- **Evidence against:** further from the basis-risk purpose. Cloud-cost tools may already do it; that market was **not researched**.
- **Data rights:** the best of all angles. The user's own quotes and bills are enough.
- **Money:** possible subscription; no price evidence.
- **Confidence:** medium on the pain, low on the competitive gap.

### 4. Neutral reference on indices and contracts
- **For:** risk teams, lawyers, lenders, journalists.
- **What:** one page showing which contract settles on which index, contract terms, status, and when a methodology changes.
- **Evidence for:** the facts are scattered and changed often in 2026. Silicon Data changed its method in December 2025, according to BSIC [checked].
- **Competitors:** computefuturesdata.com covers four CME and ICE contracts and Kalshi. This project covers more venues and the indices themselves.
- **Data rights:** contract facts from regulators' filings are safest. For Silicon Data and Ornn we may not even summarise the method, so the page can only name them and state that limit.
- **Money:** weak alone; useful for being found and trusted.
- **Confidence:** medium-high that it is useful, low that anyone pays.

### 5. Open history of provider prices
- **For:** researchers, buyers, and the other angles here.
- **Evidence for:** settlement indices mostly price on-demand use, while much spending is on reserved terms.
- **Competitors:** crowded and free. gpurentalprices.com already offers daily data that may be reused commercially with credit [checked].
- **Data rights:** tight. Of 40 sources reviewed, 6 passed and 5 are switched on. The three largest clouds' price APIs are not among them. Our history starts now.
- **Money:** very unlikely alone. Worth keeping as an input.
- **Confidence:** low as a product.

### 6. Index-spread data for trading desks
- **Evidence for:** desks are active and can pay; weak agreement between indices creates spreads to trade.
- **Competitors:** publishers and Bloomberg already sell to them.
- **Data rights:** blocked. It needs redistribution licences from at least two publishers, at unknown cost.
- **Confidence:** low without licences. Reconsider if one publisher agrees.

### 7. Cover for a firm's own basis (custom swap or insurance)
- **Evidence for:** it solves the problem directly, and insurers have started covering GPU resale value.
- **Competitors:** FalconX and Arbol have the balance sheet or partners for it.
- **Data rights:** the contract needs a licensed index. It also needs regulated status and capital.
- **Confidence:** low as something to build. Possible later as a referral from angle 2.

## What would change this ranking

- **CME contracts approved and trading:** angles 1 and 2 become urgent. Next known date: 2027-01-08.
- **A publisher grants permission:** angle 1 becomes a full product and angle 6 opens.
- **Five to ten conversations** with smaller GPU clouds and private lenders. This is the cheapest and most important test. Ask whether a lender has ever required a hedge, and what they compare their rates with today.
- **A check of cloud-cost tools:** needed before spending time on angle 3.

## Main gaps

- No interviews were done, and no willingness-to-pay evidence was found.
- Not found: smaller GPU clouds' contract mix, number of startups exposed, number of desks, and prices for Ornn, Compute Desk, SemiAnalysis and insurers.
- Every [search] claim needs a person to open the source before it is quoted publicly.

This is product research, not legal or investment advice.
