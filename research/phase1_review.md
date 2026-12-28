# Phase 1 final review

Reviewed 2026-12-28. Scope: everything in `research/`, plus a read-only comparison with the collector settings. This is not legal advice.

## Verdict

Phase 1 is good enough to build on. The main claims checked at their sources held up. The faults were figures that should not be public, some imprecise wording and one out-of-date instruction outside this folder. No source moved from "do not collect" to "collect".

## Price programs run by the large clouds: still not collected

All three are official, documented and open without a login. None states a licence to store and republish the data, and in each case general terms plausibly restrict it.

| Source | What was read | Finding | Decision |
|---|---|---|---|
| Microsoft Azure | API guide; [Microsoft APIs Terms of Use](https://learn.microsoft.com/en-us/legal/microsoft-apis/terms-of-use) | The guide describes internal analysis and price comparison and shows no terms of its own. The general API terms say not to "Scrape, build databases or otherwise create copies" beyond the intended use, and bar redistribution. Whether they cover this API is not stated | No |
| Amazon AWS | Price-list guide; [Site Terms](https://aws.amazon.com/terms/); [Customer Agreement](https://aws.amazon.com/agreement/); about the first third of the Service Terms | The guide supports bulk download but gives no licence. The Site Terms exclude commercial use and data-gathering tools. No price-data permission was found in what was read | No |
| Oracle | [Price guide](https://docs.oracle.com/en-us/iaas/Content/Billing/Tasks/signingup_topic-Estimating_Costs.htm) | The guide shows how to call it from a program but points only to Oracle's general terms. Those refused my request (403), so I rely on the earlier reading in this project: they bar robots and scrapers | No |

These are cautious readings of unclear terms, not findings that collection is forbidden. Written permission would settle each one. The reasons and links in `price_sources.json` and `.md` were corrected.

## Claims checked at the source

All matched unless noted.

- **CME GPU1 and GPU2:** contract terms, from the NYMEX filing. The CFTC record for GPU1 reads "Approval Pending"; the review runs to 2027-01-08.
- **ICE HPR and BKL:** size, settlement, no listing date, from the exchange notice.
- **Nodal and Compute Desk:** from the press release.
- **HEC Montréal paper:** 0.17 and 0.24 correlations; 99.7% and 28.2% hedge figures, which the paper calls illustrative.
- **shivmuru notebooks and BSIC study:** weak agreement between indices, short samples.
- **CCIR, American Compute, Ramp, VentureBeat, computefuturesdata.com:** as described in `pmf_evidence.md`.
- **Licences:** gpurentalprices.com and Spheron state CC BY 4.0. Babbage states CC BY 4.0 only for data dated to 2026-12-31. Spheron's last value is still 2026-12-11.

**Not checked:** claims marked [search] in `pmf_evidence.md`; Silicon Data and Ornn pages, left alone because of their terms; Architect and PM MTF trading status; most of the 40 price-source terms, where I relied on the earlier reading.

## Fixed in this review

1. **Trading figures removed.** Kalshi, Gate and Lighter prices, volumes and open interest were in `contracts.md` and `contracts.json`, although their terms had not been reviewed.
2. **Two index values removed** from `indices.md` (06.ai and gradually.ai): no licence covers them.
3. **Settlement indices.** `indices.md` and `pmf_evidence.md` named only Silicon Data and Ornn. Compute Desk is also a settlement index for four venues; its terms are unclear, leaning no.
4. **CME status** now cites the CFTC record instead of a third-party tracker.
5. **ICE wording.** The notice says the hypothetical settlements are on the exchange's own platform.
6. **gpuhunt note** now matches the decision to keep only Google Cloud and JarvisLabs rows.
7. **robots.txt wording** in `price_sources.md` now explains that "allows / no readable rule" covers two different cases.
8. **ICE investor site.** Two files disagreed on whether it can be read; it is now treated as not reachable by script.
9. **GetDeploying counts** (115 and 126 models) are now explained as coming from two different pages.

## Adversarial review follow-up

A second, adversarial review raised these points. Finding numbers are from that review.

- **4, OKX data: resolved in the current files.** The index weights, contract size, tick, leverage and position limit are gone from `contracts.md` and `contracts.json`, along with the API links. The contract's existence and listing date stay, cited to the Coinperps article, which I checked. Coinperps allows short credited citations but not bulk reuse, so its other OKX figures were not copied. `indices.md` still says in words what the index is made of, credited to the same article, without weights. **Not resolved:** the old data is still in the repository history.
- **13, Compute Desk: resolved in the documents.** General Index's website terms bar analysing its data as well as copying it (checked again on 2026-12-28). The research files now say a pasted series needs a licence that covers analysis. The calculator page still has to say this.
- **14, Silicon Data links: resolved in the research documents.** Links are now plain citations with page title and date. **Still holding addresses:** the `manifest.json` files, kept on purpose as provenance records; `indices.json`; and the settings files `config/indices.toml` and `config/sources.toml`, which were outside this task. The web page must not turn these into links.
- **19, number of allowed price sources: resolved in `ARCHITECTURE.md`.** The old count is gone, and `price_sources.json` is named as the only authority. Unclear or unread permission means no. The outdated task file is still open (item 1 below).
- **22, Lighter contract size: resolved.** The size is now blank because it has not been verified. The minimum order (2 units, USD 10) is recorded in separate fields.

## Still open

**Before the collector runs**

1. **`tasks/03-collector.md` is out of date.** Its terms table marks Azure and AWS as permitted and lists about a dozen other excluded providers as collectable. `config/sources.toml`, as it stood during this review, correctly switches on only clore, cirrascale, modal, jarvis and gcp. Correct the task file so nobody rebuilds from it.
2. **gpuhunt:** research says collect; the settings have it switched off. I recommend leaving it off: its data rights are unclear, and both providers it would add are already collected directly.
3. **Google Cloud is a judgment call.** Its general terms restrict automated access only where robots.txt does, and no reuse ban was found. I could not confirm that those are the terms linked from the pricing page.
4. **Babbage:** storage must stop for data dated 2027-01-01 or later. The settings mention this only in a note, and I found no date check in the code as it stood during this review. Babbage is switched on, so this needs a fix this week.
5. **BenchLM** is licensed for non-commercial use only. Drop it, or buy its licence, if this becomes a business.

**For the calculator and the regression**

6. **Do not estimate the hidden weights of Silicon Data, Ornn or Compute Desk indices.** Terms recorded in `indices.md` bar derived indices (Ornn) and reverse-engineering (General Index, for Compute Desk). Run the regression only on openly licensed indices unless permission is given.
7. **Pasted series:** the page must say that the user needs a licence covering analysis, not just access. General Index's public website terms bar analysing its data, so Compute Desk values copied from the public pages must not be used. Free access (30 to 90 days) is too short for a reliable result; the page should say so.
8. **Thin price data:** five providers, with history starting now. Say this next to every result based on list prices.

**Research gaps**

9. Methodology is incomplete for the most important indices. Silicon Data and Ornn have no summary because their terms bar one, and Platts could not be fetched.
10. CCIR also publishes GPU rental rates. It is now noted in `indices.md` but not researched as an index.
11. Kalshi: press reports say its compute markets were removed in August 2026, but its data shows a December closing. Not explained.

**Already public**

12. The removed figures, and those removed earlier for OKX, Polymarket and Bitget, remain in the repository's history. Only rewriting the history would remove them.
13. During research, Ornn pages were fetched before its terms were read, and one GetDeploying page was fetched against its robots.txt. Both are recorded in `indices.md`; neither should be repeated.

## Needs a human

1. **Ask for written permission** to store and republish prices: Microsoft (Azure Retail Prices), Amazon (AWS Price List) and Oracle (list-price API). This would add the most useful data.
2. **Ask Silicon Data, Ornn and Compute Desk / General Index** for permission to show their index values, even delayed. This matters most for the product.
3. **Decide on the remaining Silicon Data links.** Its terms reportedly bar linking without consent. The research documents no longer link to it, but the data and settings files listed under "Adversarial review follow-up" still hold the addresses. Ask for consent or have them removed.
4. **Decide on the repository history:** leave the old figures there, or have the history rewritten.
5. **Confirm Google Cloud:** open its pricing page, follow the terms link at the bottom, and check nothing bars reuse.
6. **Read Oracle's terms** in a browser: https://www.oracle.com/legal/terms/
7. **Before 2027-01-01, re-read Babbage's licence** or ask for an extension: https://www.babbageindex.com/methodology
8. **Open the [search] sources** in `pmf_evidence.md` before quoting them publicly.
9. **Talk to five to ten smaller GPU clouds and private lenders.** Whether anyone will pay is the largest unknown in `pmf.md`.
