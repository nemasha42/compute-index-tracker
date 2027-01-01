# Silicon Data: access routes tried
All on 2026-12-29. No logins, accounts, forms or bot checks were passed. Generic User-Agent.

| route | result |
|---|---|
| www.silicondata.com pages (methodology, governance PDF, index pages, products, blog, news room, about, careers) | 200; robots allows. careers/quant 404 |
| docs.silicondata.com pages and openapi.json | 200; robots allows |
| api.silicondata.com | no robots file (404); every endpoint needs OAuth2; not called |
| portal.silicondata.com/gpu-index-chart (public chart embed) | robots disallows the path; not fetched, live or archived. Only the Wayback capture list was read |
| Wayback captures of the silicon-index overview and product pages | 200 (overview 2025-09-14 to 2026-12-28). Connection refused now and then; retried later at a slower pace. Captures from late 2025 to June 2026 load charts from the portal embed, so hold no values |
| Wayback captures of the methodology PDF (2026-09-11, 10-12, 12-09) | 200; same text as today. No capture before September 2026 found |
| Wayback CDX broad or prefix queries (domain, blog) | 503 or timeout; exact-URL queries worked |
| www.cmegroup.com robots.txt | 403 block ("suspected web scraping activity"); CME data terms bar automated tools. No CME page fetched |
| cftc.gov filings | robots bars some AI crawlers but not the fetch tool used; documents read with that tool only |
| regulations.gov comment letter; downloads.regulations.gov | robots returns 403; not fetched |
| ccir.io comment summary | 200; read in three parts |
| IEEE Spectrum, Captivate transcript, AI Engineer talk, RuntimeWire, Barrack AI, einpresswire | 200 |
| fow.com interview | paywall after teaser; not passed |
| arxiv and bsic.it papers | saved earlier by another agent; reused |
| Web search for patents | none found |
| Bloomberg | only through the student export already in `private/values/literature.csv` |
| docs.silicondata.com documentation search and llms.txt, for an April 2026 index notice | 200; no such notice (E32) |
| Silicon Navigator announcements page | 200; concerns the paid CSV downloads only (rebuilt 2026-09-20, more than 70 providers); no provider list or sample file |

## Not tried
- CME investor-relations mirror (https://cmegroupinc.gcs-web.com/node/55686/pdf), USPTO or Google Patents assignee search, LinkedIn job ads, Odd Lots episode audio, Substack "a ticker for compute", Reuters/LSEG.

## Owner requests
1. In a normal browser, save the CME advisory 26-274, the compute futures launch-postponement notice (2026-09-28), the press releases of 2026-05-12 and 2026-08-11 (https://www.cmegroup.com/media-room/press-releases/2026/8/11/cme_group_and_silicondatatolaunchcomputefuturesonoctober5tounloc.html) and https://www.cmegroup.com/markets/energy/power/compute-futures into `private/documents/silicondata/`.
2. Save the Silicon Data comment letter PDF from https://www.regulations.gov/comment/CFTC-2026-1850-0064.
3. Decide whether to take a trial at https://portal.silicondata.com (owner creates the account and reads the terms). Copy: daily history from 2024-09-01 for all series, the source-price and provider-list responses, and any methodology or adjustment documents.
4. Optional: open https://portal.silicondata.com/gpu-index-chart and note the visible history.
