# What needs you
1. Decide where this work may be pushed. The GitHub repository is public. Recommended: make it private (GitHub > repository > Settings > General > Change visibility), then say so. Until then the work is saved only on this computer. Note: a private repository on a free plan may stop serving the old web page.
2. Company filings: the SEC website refused our automated requests and asks for a contact address, which we will not send without your say-so. Either say which address may be used, or download filings yourself (exact links will be added).
3. Fresh Silicon Data and Ornn values from the source: a Silicon Data free trial sign-up (silicondata.com) or a Bloomberg terminal export of SDH100RT, SDB200RT, SDA100RT and ORNNH100, ORNNB200.
4. Ornn: its website terms forbid automated collection, building a time series and working out its method. We have stopped visiting it automatically. Continuing to study Ornn is at your own risk; say so if you want it dropped, or ask data@ornn.com for permission.
5. Done 2026-12-29: you saved Ornn's comment letter. Nothing more needed.
6. GPU price history, Vast.ai and RunPod: their terms forbid automated access (https://vast.ai/terms , https://www.runpod.io/legal/terms-of-service , read 2026-12-29), so we take their prices only from other people's published datasets. Before reading those terms we sent a few test queries to both; nothing from them was saved. To collect directly, ask each company for written permission.
7. Kaggle price datasets (sign-in page opened in the built-in browser on 2026-12-29): downloading needs a Kaggle account. If wanted, search https://www.kaggle.com/datasets?search=gpu+price signed in, and save any useful file into private/raw/kaggle/. Contents unseen, so value unknown.
8. Longer history that is paid or behind a plan: FastGPU full record, InfraRabbit beyond 90 days, gpurentalprices.com full history (https://gpurentalprices.com/data). Say if you want any of them bought; prices not checked.
9. Compute Market Price shows charts back to 2022 (https://computemarketprice.com/history) but its terms (https://computemarketprice.com/terms , read 2026-12-29) forbid scraping. Ask them for an export if wanted.
10. Compute Desk: General Index's terms forbid copying or analysing its data. Continuing is at your own risk; say so if you want it dropped, or ask contact@computedesk.com for permission or an API token.
11. Download three comment letters our request was refused for: CFTC-2026-1850-0092, -0042 and -0083 at https://www.regulations.gov , into private/documents/computedesk/.
12. Silicon Data: save these from a normal browser into private/documents/silicondata/ : https://www.cmegroup.com/media-room/press-releases/2026/8/11/cme_group_and_silicondatatolaunchcomputefuturesonoctober5tounloc.html , https://www.cmegroup.com/markets/energy/power/compute-futures , CME advisory 26-274 and the launch postponement notice of 2026-09-28 (search cmegroup.com), and the PDF attached to https://www.regulations.gov/comment/CFTC-2026-1850-0064
13. Silicon Data trial (most valuable single item): if you accept its terms, create an account at https://portal.silicondata.com and copy the daily history from 2024-09-01 for all series, the source-price and provider-list responses, and any adjustment documents into private/documents/silicondata/. Their terms (https://www.silicondata.com/terms-of-use) forbid storing and reverse engineering without written consent; we keep what we collect privately, as your instructions allow.

## Update 2026-12-29 (browser collection)
- Item 3: Ornn values now come from Ornn's own free feed to 2026-12-28; no terminal export needed for Ornn.
- Silicon Data comment letter (item 12): the browser started a download it cannot finish for us. If a save window is open, save it into private/documents/silicondata/ ; otherwise open https://www.regulations.gov/comment/CFTC-2026-1850-0064 and press Download.
- Item 6: one Vast.ai offer snapshot taken (owner's instruction). The anonymous listing shows at most 64 offers per query and only unrented ones.

## GPU Finder free API key (stock history for Lambda, Nebius, Verda)
Link: https://gpufinder.dev/api . Create a free API key and paste it into the file `.env` in the project folder as `GPUFINDER_API_KEY=...`. Worth doing soon: history may be kept only a short time. FastGPU's 14-day trial (https://fastgpu.co/pricing) is a second route; details in research/availability_history.md.

## SF Compute token (executed H100 fills; time-limited)
Their public order book needs an account. If you accept their terms: create an account at https://sfcompute.com , create an API token, and put it into `.env` in the project folder as `SFCOMPUTE_API_TOKEN=...`. Fills older than 30 days cannot be requested, so each day of delay loses a day of history. How to call it: research/executed_rentals.md and https://docs.sfcompute.com/preview/orderbook

## Optional: a day of hourly Ornn values (2026-12-30)
Why: Ornn shows a new value every hour for free. A full day of them would show how the daily index is made from the hours. Repeated hourly collection is blocked for me, so it is yours to decide.
What to do: in Terminal, from the project folder, run the line below and leave the Mac awake for about 26 hours. Nothing to copy; it saves the replies under private/.

```bash
mkdir -p private/raw/ornn_hourly && for i in $(seq 26); do curl -sS -m 25 -A research-client -o "private/raw/ornn_hourly/h100_$(date -u +%Y%m%dT%H%M).json" "https://api.ornnai.com/api/gpu/H100%20SXM"; sleep 3600; done
```

## Ornn compute account: read-only API key for trades (2026-12-30)
Why: Ornn runs its own marketplace, and its documentation lists "recent trades" (price, size, time, region) and order books for each GPU. These are probably part of what the Ornn index is built from. Both need a key from an account.
What to do: if you accept Ornn's terms, sign up for Ornn compute (see https://docs.ornn.com/api-keys), create a key with READ-ONLY access, and put it in the file .env in the project folder as a line ORNN_API_KEY=... . Do not paste it into chat. Add no payment card; if sign-up demands one, stop and skip this.
- Item 12, comment letter: done, the owner saved it (read 2026-12-31). The CME pages in item 12 are still wanted.

## Silicon Data official connector (before 7 January 2027, when the trial ends)
Why: the portal gave mostly pictures of charts. Their official connector may return the exact daily numbers. Whether it works on a trial account is not known.
What to do: in Claude, open Customize, then Connectors, add a custom connector named "Silicon Data" with the address https://mcp.silicondata.com/mcp , sign in with your Silicon Data account and press "Allow access". Then start a new session here. Do not buy an upgrade.
Also: the index CSV download asks for email domain verification. You can ask for it with the "Contact support" link in the portal.
H200: they restate its history on 5 January, so it should be saved again on 5 or 6 January.
