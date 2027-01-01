# GPU capacity deals and what they imply per GPU-hour

All pages retrieved 2026-12-29. The full table, with one source link per row, is `private/raw/deals.csv` (34 rows).

## How the rate is worked out

USD per GPU-hour = contract value / (GPU count x term in years x 8,760 hours).

For annual revenue figures, the annual figure is divided by GPU count x 8,760.

Assumptions, each of which can move the answer:

- Every GPU is billed every hour for the whole term. Ramp-up, delays, downtime and unused capacity are ignored.
- The whole contract value pays for the GPUs. Several deals also include storage, CPU servers or networking, so the GPU-only rate would be lower.
- Prepayments, deposits, renewal options and the time value of money are ignored.
- "Up to" values are ceilings. "More than N GPUs" makes the rate a ceiling. "More than $X" makes it a floor.
- The result is an average contract rate, not a spot price. It should not be fed into the index or compared with an index value without saying so.

## Deals with a computed rate

| Announced | Deal | GPUs | Term | Value (USD) | USD per GPU-hour | Source |
|---|---|---|---|---|---|---|
| 2023-10-23 | Bit Digital, unnamed | 1,024 H100 | 3 yr | 23-27M a year | 2.56-3.01 | [release](https://www.prnewswire.com/news-releases/bit-digital-inc-launches-new-ai-business-secures-customer-contract-worth-up-to-257-million-procures-nvidia-h100-gpus-301963436.html) |
| 2024-01-10 | Bit Digital, same customer | 2,048 H100 | 3 yr | over 50M a year | at least 2.79 | [release](https://www.prnewswire.com/news-releases/bit-digital-inc-announces-upsized-customer-contract-for-bit-digital-ai-302031255.html) |
| 2024-06-25 | Bit Digital, same customer | 4,096 H100 | 3 yr | about 275M | 2.55 | [release](https://www.prnewswire.com/news-releases/bit-digital-inc-announces-finalized-terms-for-contract-expansion-with-major-hpc-customer-total-contract-value-now-worth-approximately-275-million-302180889.html) |
| 2025-01-24 | Bit Digital, same customer | 464 B200 | 18 mo | about 15M a year | 3.69 | [release](https://www.nasdaq.com/press-release/bit-digital-inc-secures-new-b200-gpu-contract-key-customer-2025-01-24) |
| 2025-09-08 | Lambda to Nvidia (unconfirmed) | 10,000, model not disclosed | 4 yr | 1.3B | 3.71 | [report](https://www.datacenterdynamics.com/en/news/nvidia-signs-15bn-deal-to-lease-its-gpus-back-from-lambda-report/) |
| 2025-09-08 | Lambda to Nvidia (unconfirmed) | 8,000, model not disclosed | 4 yr | 200M | 0.71 | same |
| 2026-04-22 | Axe Compute (see note) | 2,304 B300 | 3 yr | about 260M | 4.29 | [release](https://investors.axecompute.com/node/16206/pdf) |
| 2026-05-12 | Alpha Compute, AI lab | 504 B200 | 2 yr | 32.2M | 3.65 | [release](https://finviz.com/news/353471/alpha-compute-closes-322-million-revenue-contract-with-ai-lab-customer) |
| 2026-07-27 | Axe Compute | over 9,200 B300 | 5 yr | over 1.5B | about 3.72 | [release](https://www.globenewswire.com/news-release/2026/07/27/3333519/37244/en/axe-compute-secures-1-5-billion-five-year-dedicated-ai-infrastructure-contract-surpassing-3-billion-in-2026-signed-contracted-value.html) |
| 2026-08-04 | Sharon AI (secondary press) | 2,048 B300 initial | 5 yr | 373M | at most 4.16 | [article](https://www.techtimes.com/articles/323341/20260806/sharon-ai-books-373m-deal-discloses-88b-contracts-ai-factory-hits-91.htm) |
| 2026-08-12 | WhiteFiber to Prime Intellect | 576 VR200 | 3 yr | about 108M | 7.13 | [release](https://finviz.com/news/381014/whitefiber-inc-reports-second-quarter-2026-results) |
| 2026-08-12 | WhiteFiber to Baseten | 1,392 B300 | 3 yr | about 165M | 4.51 | same |
| 2026-08-12 | WhiteFiber, Iceland | 576 B300 | 5 yr | about 87.5M plus revenue share | at least 3.47 | same |
| 2026-08-15 | HIVE to Bell AI Fabric / Cohere | 2,304 GB200 | 3 yr | about 225M | 3.72 | [release](https://www.hivedigitaltechnologies.com/news/hive-reports-q1-2027-revenue-of-791-million-contracted-gpu-cloud-arr-reaches-approximately-110-million/) |
| 2026-08-16 | HIVE, enterprise | 2,016 GB300 | 5 yr | about 350M | 3.96 | [release](https://www.hivedigitaltechnologies.com/news/hives-buzz-hpc-signs-350-million-ai-cloud-services-agreement-with-investment-grade-enterprise-customer/) |
| 2026-09-29 | QumulusAI, two customers | over 2,000 B300 | 3 yr | 240.9M | at most 4.58 | [release](https://www.businesswire.com/news/home/20260929733963/en/QumulusAI-Signs-%24240.9-Million-in-New-AI-Inference-Customer-Contracts-for-NVIDIA-Blackwell-B300-Capacity) |
| 2026-12-02 | Axe Compute, Georgia (see note) | 2,304 B300 | 5 yr | 352.6M | 3.49 | [release](https://www.globenewswire.com/news-release/2026/12/02/3413895/0/en/axe-compute-s-2-304-gpu-nvidia-b300-ai-factory-in-georgia-is-live-and-generating-revenue-under-352-6-million-five-year-contract.html) |
| 2026-12-14 | Exascale to Fluxion | 96 B300 | 3 yr | about 13M | 5.15 | [release](https://finviz.com/news/433151/exascale-announces-approximately-59-million-in-three-year-gpu-compute-agreements-with-fluxion-ai) |
| 2026-12-14 | Exascale to Fluxion | 320 B300 | 3 yr | about 46M | 5.47 | same |

Notes on particular rows:

- The April and December Axe rows are probably the same Georgia cluster. The December release says customer requirements changed and an extended five-year agreement was signed. Count only one.
- The HIVE/Cohere date is that of the results release stating the terms. The original announcement date was not confirmed.
- The added 2,048 H100s in Bit Digital's 2024 contracts were later replaced by the 464 B200 agreement, according to the 2025 release.
- The Lambda figures come from a press report of a report by The Information. Neither company's confirmation was found. The GPU models are unknown.

## What this does and does not show

- B300 three-year contracts in the second half of 2026 imply 4.51 to 5.47 (WhiteFiber, Exascale), with a QumulusAI ceiling of 4.58. Five-year B300 contracts imply about 3.5 to 3.7, plus a Sharon AI ceiling of 4.16.
- That is a handful of deals, mostly from small providers, with different services bundled in. It is not a representative sample and does not test any index method.
- The largest deals do not state GPU counts, so no rate can be computed for them.

## Large deals without a usable GPU count (no rate computed)

| Date | Deal | Value and term | Source |
|---|---|---|---|
| 2025-03-09 | CoreWeave / OpenAI | up to 11.9B; term not found | [release](https://www.coreweave.com/news/coreweave-announces-agreement-with-openai-to-deliver-ai-infrastructure) |
| 2025-09-25 | CoreWeave / OpenAI expansion | up to 6.5B more; total about 22.4B | [release](https://www.coreweave.com/news/coreweave-expands-agreement-with-openai-by-up-to-6-5b) |
| 2025-09-30 | CoreWeave / Meta | 14.2B | [CNBC](https://www.cnbc.com/2025/09/30/coreweave-meta-deal-ai.html) |
| 2026-04-09 | CoreWeave / Meta expansion | about 21B through December 2032 | [release](https://www.coreweave.com/news/coreweave-and-meta-announce-21-billion-expanded-ai-infrastructure-agreement) |
| 2025-09-08 | Nebius / Microsoft | 17.4B through 2031, up to 19.4B with options | [DCD](https://www.datacenterdynamics.com/en/news/microsoft-to-use-nebius-gpu-data-centers-in-deal-worth-174bn-over-five-years/) (search summary only, page not opened) |
| 2025-12-05 | Nebius / Meta (announced November) | about 3B, 5 yr | [post](https://nebius.com/blog/posts/digest-november-2025) |
| 2026-03-16 | Nebius / Meta | 12B dedicated plus up to 15B, 5 yr, Vera Rubin | [release](https://nebius.com/newsroom/nebius-signs-new-ai-infrastructure-agreement-with-meta) |
| 2025-11-03 | IREN / Microsoft | about 9.7B, 5 yr, GB300, 20% prepaid, 200 MW IT load | [release](https://iren.gcs-web.com/news-releases/news-release-details/iren-secures-97bn-ai-cloud-contract-microsoft) |
| 2025-11-03 | AWS / OpenAI | 38B, 7 yr, "hundreds of thousands" of GPUs | [DCD](https://www.datacenterdynamics.com/en/news/openai-signs-38bn-multi-year-agreement-with-aws-for-access-to-nvidia-gb200s-and-gb300s/) |
| 2026-10-06 | Boost Run, sovereign AI company | 525.6M, 5 yr, GB300 | [release](https://www.nasdaq.com/press-release/boost-run-announces-five-year-5256-million-ai-cloud-services-compute-agreement-2026) |
| 2026-04-20 | Digi Power X / SubQ AI | about 19.6M, 24 months, Blackwell | [release](https://www.accessnewswire.com/newsroom/en/computers-technology-and-internet/digi-power-x-signs-first-ai-revenue-contract-19.6-million-24-month-subq-ai-agreement-validating-1158880) |
| 2026-12-08 | ChronoScale / Together | 3,072 H100, 18 months from 2027-03-01; hourly rate not public | [article](https://blog.perivis.com/2026/12/08/chronoscale-holdings-announces-18-month-h100-gpu-cloud-capacity-agreement-with-together-computer/) |
| 2023 | Applied Digital, two customers | up to 180M over 24 months; up to 460M over 36 months | [copy of release](https://www.thetechoutlook.com/press-release/applied-digital-announces-second-ai-cloud-service-customer/) |
| 2026-08-12 | WhiteFiber, Paris region | over 160M, 5 yr | [release](https://finviz.com/news/381014/whitefiber-inc-reports-second-quarter-2026-results) |

Oracle / OpenAI (about 300B in press reports): no primary source or GPU count was obtained, so it is left out of the table.

IREN's results for the quarter reported 2026-11-05 give prices per megawatt, not per GPU (about 22M USD per IT megawatt for five-year contracts and 40M for short-term ones), and say an H100 contract was priced at double the previous level ([release](https://iren.gcs-web.com/news-releases/news-release-details/iren-reports-q1-fy27-results)). These cannot be turned into a GPU-hour rate without assuming power per GPU.

Leases of data-centre space and power (for example Core Scientific's and TeraWulf's colocation deals) do not rent GPUs and are excluded.

## What could not be obtained

- **SEC filings.** `www.sec.gov` answered "403 Request Rate Threshold Exceeded" to a generic client name, twice. No filing documents were fetched, so contract exhibits, redacted schedules and footnotes were not checked. `data.sec.gov` and SEC full-text search answered with listings only.
- **Blocked or disallowed pages.** hpcwire.com, investing.com, nasdaq.com/articles, morningstar.com and streetinsider.com refused. businesswire.com refused later requests. One other site rate-limited. s21.q4cdn.com, globenewswire search pages and investors.whitefiber.com or ir.exascalelabs.ai were closed to automated access. None of these were worked around.
- **Not rows in the table.** QumulusAI's 71.9M three-year (2026-07-28) and 32M two-year (July 2026) agreements: GPU counts not found. Other Sharon AI contracts: counts per contract not found. Hut 8's Highrise 1,000 H100 five-year deal: no value found.
