# Compute Desk (DESK): routes tried

All attempts on 2026-12-29, with a generic client name and pauses between requests. No login, account, terms acceptance or bot check was passed. Exact addresses, times and response codes are in `private/documents/computedesk/fetch_log.tsv`; saved copies are beside it, hashed in `SHA256SUMS`.

## Values

| Route | Result |
|---|---|
| Public endpoint behind the index pages (data-api.compute-index.com/public/indices) | Worked. About a year of daily values for all four indices, two decimals, source field "gx". |
| Web archive captures of that endpoint (six capture dates, 2026-11-14 to 2026-12-04) | Worked. Extends the history back to 2025-11-14. No value differed between captures and the live copy. |
| Gap in the daily series | 2026-07-30 is missing for H200 and B200 but present for H100 and B300. Left missing. |
| Venue home page (computemarkets.eu) | One day (2026-11-25), four decimals. |
| GX announcement and a trade-press article (MarkRead) | A few quoted points, some dated only to the month. |
| `private/values/literature.csv` (collected separately) | Used only as a check. 769 shared points; the endpoint value is never above and always less than 0.01 below the four-decimal value, so the endpoint appears to cut to two decimals instead of rounding. Use the four-decimal file where both exist. It has no B300. |
| Values from 2025-11-03 to 2025-11-13 (B300) and before 2025-11-14 | Not found in public sources by this collection (see literature.csv for H100, H200, B200 from 2025-09-02). |
| Factsheet charts | No values read: the saved factsheets are text and a flowchart. |
| GX Go (GX's platform, full history) | Not tried: needs a login. |
| Bloomberg and Refinitiv | Not tried: paid terminals. |

The file is `private/values/computedesk.csv`. Series marked "(quoted)" are single quotations from text and should not be mixed with the daily series.

## Calculation documents

| Route | Result |
|---|---|
| Compute Desk site: method page, index pages, product pages, articles, releases, job board | Worked. No website terms of use found (security and privacy page only). |
| Compute Desk factsheets (four PDFs on the site's file host) | Worked. Main source. |
| factsheets.g-x.co | H100 factsheet fetched. No web archive captures of that address. A wider archive listing query returned 503. |
| GX factsheet pages | H100 page works; Hopper and Blackwell return "not found"; no archive captures listed. |
| GX methodology framework 7.3, IOSCO assurance report, holiday calendar, terms | Worked. Terms forbid copying and analysing GX data (see EVIDENCE.md section 11). |
| GX benchmark statement for these indices | Not found on the methodology page or in the sitemaps. |
| Developer documentation (docs.computedesk.com) | Pages read. The data itself needs a token (request to contact@computedesk.com); not requested. |
| Web archive of older Compute Desk and Compute Index sites | Method page captured twice (2026-11-14, 2026-11-30). Older compute-desk.com and compute-index.com pages hold no method text. Some listing queries returned 503 and some captures did not load. |
| Venue site (computemarkets.eu): specification, legal notice, risk disclosure | Worked. The Rulebook it cites was not found. pmmtf.eu (a guessed address) did not resolve. |
| Nodal release | Worked. No Nodal contract filing for these futures found by search; the CFTC filing site was not searched directly. |
| Architect / AX contract specifications | Not found by search. |
| CFTC comment letters (downloads.regulations.gov) | Refused with 403, including the robots file. Not worked around. Only third-party summaries (ccir.io) were read. |
| Company filings by Perpetuals.com (venue technology) | Not found by web search; SEC EDGAR not searched directly. |
| Patents | Web search only; none found. Patent databases not searched directly. |
| Press: TechTimes, MarkRead, Axios (republished), Hyperbolic article | Read. |
| Podcasts (Empire; Where Capital Meets Compute) | Mentioned in press; audio and transcripts not read. |
| Code and academic: GitHub basis-risk repository, one arXiv paper | Nothing on the method beyond what is above; the paper does not mention Compute Desk. |
| Compute Desk newsletter (Substack) | Sitemap read; no method post identified. |

## Exchange filings

| Route | Outcome |
|---|---|
| Exchange filings and contract specs, 2026-12-29 (two web searches, arXiv 2611.20242) | No Nodal contract specification found; the paper's contract table adds nothing on the method. A search summary of Architect's CFTC comment letter (CFTC-2026-1850-0042, not fetched: 403) says Compute Desk converts H100 variants by TFLOPS(FP16)^0.7 x memory^0.3. Unverified; tested in E33, not identifiable. The same summary says Architect's perpetual tracks Ornn's index. |

## Housekeeping note

While two research jobs shared a scratch folder, one request of this job was logged by the other job's script: one extra line (GX terms address, no response) in `private/documents/silicondata/_fetchlog.tsv`. It was left as is.

## Untried

SEC EDGAR; CFTC filing search for Nodal and Kalshi submissions; architect.exchange contract specifications; CySEC register; patent databases; podcast transcripts; Bloomberg Law article on the launch.
