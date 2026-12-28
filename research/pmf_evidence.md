# Product-market fit: evidence (Phase 1e)

All URLs retrieved 2026-12-28. No index values are reproduced.

How each claim was checked:
- **[page]** the page or PDF text was read.
- **[search]** taken from a web search summary of the linked page; the page was not opened or refused the request. Verify before publishing.
- **[repo]** from `research/indices.md` or `research/contracts.md`, which carry their own citations.
- **[inference]** my judgement, not a sourced fact.

## 1. Who carries basis risk

Basis here means the gap between what a firm actually pays or earns per GPU-hour and the index its hedge settles on.

### 1.1 Neoclouds (sellers: falling rates cut revenue)
- A neocloud is tied to one configuration (GPU, interconnect, region, sales channel), so one benchmark cannot fit both sellers and buyers. Spot-settled indices do not price the reserved tier where much revenue sits. Fernández-Fuertes and Grégoire (HEC Montréal), 2026-08-03. [page] https://rubenfernandezfuertes.com/papers/2026/2026__fernandez-fuertes-gregoire__compute_futures.pdf
- The same paper's illustrative (not market-estimated) inputs give a buyer-aligned benchmark 99.7% variance reduction for the buyer and 28.2% for sellers. [page] same URL
- CoreWeave: customer commitments were 98% of revenue to 2026-09-30; two unnamed customers were 30% and 24% of Q3 revenue; backlog about USD 132.5bn. [search] https://www.sec.gov/Archives/edgar/data/0001769628/000176962826000465/crwv-20260930.htm
- CoreWeave debt, net: USD 41.6bn recourse and USD 5.3bn non-recourse at 2026-09-30. [search] same URL
- Nebius: unsatisfied remaining performance obligations USD 38.7bn at 2026-09-30, 40% expected within 24 months. [search] https://www.sec.gov/Archives/edgar/data/0001513845/000110465926126238/nbis-ex99d2.htm
- [inference] For large neoclouds the near-term exposure to a spot index is small because revenue is contracted; it sits at renewal, in uncommitted capacity and in counterparty default. Smaller neoclouds with marketplace or short-term sales are likely more exposed. No source gave the split for smaller firms.

### 1.2 AI labs, startups and other buyers (rising rates raise cost)
- Buyers who can switch face a basket of rates; buyers locked into take-or-pay reservations face risk like a neocloud's, on a tier spot indices do not price. [page] Fernández-Fuertes and Grégoire, as above.
- AWS raised reserved Capacity Block prices four times in 2026. In an October 2026 survey of organisations (not startups specifically), 31% of 114 that reserve capacity said over a quarter of AI compute spend went to unused reservations. [page] https://venturebeat.com/infrastructure/the-ai-race-is-raising-companies-bills-from-gpus-to-memory-to-microsoft-365
- Ramp customer data: 9.8% of SaaS-adopting customers paid a GPU compute vendor in the year to August 2026, yet that spend reached nearly 80% of AI application spend. Concentrated and large for those who have it. [page] https://ramp.com/data/who-is-buying-and-selling-gpu-compute
- Providers often require multiyear contracts with upfront payments up to 30%. [search] https://investinglive.com/stocks/ai-compute-crunch-deepens-as-chip-rental-costs-jump-60-and-rivals-scramble-for-power/
- Size of the startup segment alone: not found. No survey of startups hedging compute price was found.

### 1.3 Lenders and lessors against GPU collateral
- Size estimates disagree by definition: USD 232bn AI chip-backed debt (FT calculation, reported second-hand) [search] https://dealroom.co/news/181639-ai-chip-backed-debt-hits-232b-nearly-all-raised-in-2026/ ; USD 121bn "secured directly by the GPUs" across CCIR's tracker of 149 instruments [page] https://ccir.io/ ; USD 48.4bn GPU-backed loans committed in 2026 to 10 October [search] https://fourweekmba.com/ai-gpu-backed-loans-hit-48-4b-in-2026-47-of-tracked-ai-debt/
- Fitch has not given credit to GPU liquidation or re-leasing value in rated deals; Moody's reportedly assumes very limited or zero value after year three. [search] https://beinsure.com/news/gpu-backed-debt-faces-valuation-and-technology-obsolescence-risks/
- DRW's CFTC comment says GPU collateral has no observable forward curve or mark and that large lenders are reportedly reaching compute risk limits. [search] https://downloads.regulations.gov/CFTC-2026-1850-0074/attachment_1.pdf
- A public comment estimates a perfect rent hedge would narrow a GPU lender's value range by only about 4%. One commenter, not reviewed. [search] https://www.regulations.gov/comment/CFTC-2026-1850-0035
- Lender exposure is asset-value risk, not operating cash-flow risk. [page] Fernández-Fuertes and Grégoire.
- [inference] Lenders' basis is between resale or re-lease value of a specific server and a rental index. A rental-only calculator covers only part of it.

### 1.4 Trading desks, market makers, OTC dealers
- Jump has set up a compute desk; DRW plans three teams and has also bought a dedicated GPU cluster. [search] https://cryptobriefing.com/jump-trading-drw-compute-power-contracts/
- FalconX dealt an OTC compute forward on Ornn's H100 index; size not public. [repo] https://www.falconx.io/newsroom/falconx-executes-first-otc-compute-forward-trade
- Liquidity so far is thin where public (perpetuals, event contracts). [repo] `research/contracts.md`
- Size of the segment: not found.

### 1.5 Others
- Hyperscalers net both sides internally. [page] Fernández-Fuertes and Grégoire.
- Insurers and residual-value guarantors now write GPU floor cover (see 2 and 3), so they carry index or resale risk. Volume not public.
- Data-centre developers, chip vendors giving residual support, ETF issuers: exposure is [inference]; SEC filings for compute-futures ETFs exist [repo].

## 2. What each segment uses today

| Segment | Today | Basis |
|---|---|---|
| Neoclouds | Long take-or-pay contracts and prepayments; vertical integration; price pass-through | [page] HEC paper; [search] CoreWeave filing |
| Buyers | Reservations and multiyear commitments; resale of unused capacity on marketplaces such as SF Compute | [page] HEC paper; [search] https://www.datacenterdynamics.com/en/news/sf-compute-raises-40m-for-ai-compute-marketplace-offering/ |
| Buyers' budgeting | FinOps cost reports; 98% of State of FinOps 2026 respondents manage AI spend | [search] https://www.finops.org/insights/put-ai-gpu-reservations-to-work/ |
| Lenders | Contracted cash flow and guarantees rather than resale value; point-in-time appraisals and periodic valuations; new residual-value insurance | [search] beinsure URL above; https://www.amcompute.com/appraisals/appraisal-vs-valuation |
| Trading desks | Paid index data, OTC trades, perpetuals and event contracts | [repo] |
| All | In-house spreadsheets comparing own invoices with a published index | [inference]; no source found |

## 3. Competitors and substitutes

"Affordable" is my judgement in every row [inference].

| Who | Serves | Price | Traction | Affordable to that buyer? |
|---|---|---|---|---|
| Silicon Data (indices, forward curve, residual value) | Desks, lenders, buyers, sellers | Free: 30 days history. Pro USD 998/month. Enterprise (API, CSV) custom. Settlement/redistribution licence separate. [page] Silicon Data, "Pricing" page, retrieved 2026-12-28 (no link: publisher terms) | USD 30.5m Series A incl. CME, DRW; over 1,000 registered users (company claim); CME futures pending [page] https://finance.yahoo.com/technology/ai/articles/silicon-data-raises-30-5-220000574.html | Yes for desks, lenders, neoclouds; steep for early startups. Single publisher's view |
| Ornn (OCPI, marketplace, swaps) | Desks, data centres, AI firms | Data price not public; free tier exists [repo] | USD 33m round led by a16z crypto; says 400+ firms use it (company claim) [search] https://siliconangle.com/2026/06/24/ornn-raises-33m/ ; ICE futures announced [repo] | Unknown |
| Compute Desk / General Index | Sellers, desks, exchanges (reserved US rental) | Not public | USD 45m seed led by Lightspeed; named users include Meta; on Bloomberg [search] https://www.globenewswire.com/news-release/2026/11/17/3405131/0/en/correction-compute-desk-raises-45m-led-by-lightspeed-to-build-infrastructure-for-hedging-compute.html | Unknown; likely institutional |
| SemiAnalysis (indices, AI Cloud TCO model) | Investors, neoclouds, large buyers | Not public (sales contact) [search] https://semianalysis.com/ai-cloud-tco-model/ | Index on Bloomberg [repo]; client count not found | Large firms only |
| S&P Platts GPU assessments | Desks, institutions | Subscription, not public [repo] | Launched 2026-12-01 [repo] | Large firms only |
| CCIR (indices, GPU debt tracker, residual values) | Lenders, investors | No price shown | 149 instruments tracked; no customers named [page] https://ccir.io/ | Yes where free |
| computefuturesdata.com | Anyone following futures | No price shown; no market data, no calculator | None shown [page] https://computefuturesdata.com/ | Yes |
| shivmuru/compute-futures-basis-risk (notebooks) | Researchers | Free; no licence shown; no calculator | 0 stars [page] https://github.com/shivmuru/compute-futures-basis-risk | Yes, but needs Bloomberg data and code skills |
| Academic work (HEC; Bandi and Su) | Researchers, exchanges | Free | Not measured. [page] HEC; [search] https://arxiv.org/html/2607.12156v1 | Yes, not a tool |
| gpurentalprices.com (GRPI), Spheron SGPI, 06.ai | Buyers, developers | Free; licences per `indices.md` | Usage not found [repo] | Yes; price levels only, no basis analysis |
| GetDeploying | Buyers | Free dataset CC BY 4.0; paid API tier, price not seen. Not fetched; automated collection not allowed | 115 models, 99 providers (company claim about its dataset; `indices.md` records 126 models on its trends page) [search] https://getdeploying.com/dataset/gpu-prices | Yes |
| AIMultiple, Flopper, FastGPU, Frenzy Capital | Buyers | Free to view | Usage not found [search] https://aimultiple.com/gpu-index ; https://flopper.io/docs/gpu-cloud-pricing-tracker ; https://fastgpu.co/price-index ; https://www.frenzycap.com/gpu-prices | Yes; no basis analysis seen |
| SF Compute (resellable capacity) | Buyers, sellers | Fees not found | USD 40m Series A, USD 300m valuation (2025) [search] DCD URL above | Substitute for hedging |
| Compute Exchange (auctions) | Buyers, providers | Fee to providers on completed deals | Claims USD 1bn+ supply facilitated; names Gcore, Nebius, Voltage Park [search] https://siliconangle.com/2026/09/09/exclusive-compute-exchange-adds-gpu-inventory-manager-to-simplify-ai-infrastructure-purchases/ | Yes for buyers |
| FalconX and other OTC dealers | Institutions | Not public | One announced forward [repo] | Institutions only |
| American Compute (valuations, residual value insurance) | Lenders, lessors | Not public | Insurance launched 2026-10-17; no policy count [page] https://www.amcompute.com/insights/gpu-residual-value-insurance-incline-accelerant | Likely for lenders |
| Arbol (parametric cover on a rental index) | Owners, lessors, lenders | Not public | Launched 2026-11-19; no carrier named [search] https://www.artemis.bm/news/arbol-launches-parametric-insurance-for-gpu-residual-value-risk/ | Likely for lenders |
| Barkr (insured valuations) | Lenders | Not public | Not found [search] https://beinsure.com/news/gpu-backed-debt-faces-valuation-and-technology-obsolescence-risks/ (attribution to this URL not confirmed) | Unknown |
| Consultancies and appraisers generally | Lenders, investors | Not public | Not found | Per-engagement cost suits large deals [inference] |
| Exchanges' own pages (CME, ICE, Kalshi) | Traders | Free to view; data licensed | [repo] | Show the contract, not a user's basis [inference] |
| In-house spreadsheet | All | Staff time | Not found | Yes; lacks long, licensed index history [inference] |

## 4. What this suggests [inference]

- No free tool was found that lets a user enter their own GPU mix, region and term and see the gap to each index. This is "not found", not proof.
- The hardest constraint is data rights: the indices behind the CME and ICE futures (Silicon Data, Ornn) prohibit collection, and Compute Desk (Nodal, Architect, PM MTF) is unclear, leaning no [repo], so a free calculator cannot show basis against the settlement indices unless the user supplies a series under a licence that covers this analysis, or permission is granted. For Compute Desk this matters most: General Index's public website terms bar analysing its data.
- The best-fit free audience is buyers and smaller sellers who will not pay about USD 12,000 a year for Pro. Their willingness to hedge at all is unproven.
- Independent evidence that index choice matters: H100 indices from different publishers track each other weakly (HEC paper; shivmuru repo, short samples). [page]

## 5. Gaps and needs a human
- Pages that refused (403) and were not retried: globenewswire Compute Desk release, finsmes, DRW comment letter, regulations.gov comment page, datacenterdynamics. A person can open them in a browser to confirm the [search] claims.
- Not found: startup compute-spend survey, share of neocloud revenue at spot, trading-desk segment size, prices for Ornn, Compute Desk, SemiAnalysis, insurers and appraisers.
- No user interviews were done.
