# What needs you

Most important first. Items marked **date** have a deadline. Nothing here stops the page from updating.

## 1. Ask three index publishers for permission
Futures settle on the indices of **Silicon Data, Ornn and Compute Desk (administered by General Index)**. Without permission the page cannot show the basis on a real hedge.

Do: send each one this message through the contact form on its website.

> We run a free public page that compares compute-price indices and the contracts that settle on them: https://nemasha42.github.io/compute-index-tracker/. May we (1) store and show your index values, delayed if you prefer, (2) calculate and publish how closely they follow public rental prices, (3) summarise your published method, and (4) link to your site? If only some of these are possible, please tell us which, at what delay and at what cost.

Keep the written answers. A yes from any one of them is enough to start. For Silicon Data, question 4 matters separately: see item 6.

## 2. Talk to five to ten possible customers
No evidence was found that anyone will pay. This is the cheapest way to find out.

Do: speak to smaller GPU clouds and to private lenders against GPUs. Ask:
- Has a lender or investor ever required a price hedge?
- What do you compare your GPU rates with today?
- Which index would you trust, and why?
- Would you pay for a report showing which index fits your contracts? How much did you last pay for something similar?

## 3. Babbage licence (**date: before 1 January 2027**)
Its open licence covers data dated up to 31 December 2026. The collector then stops storing it by itself, so doing nothing is safe but ends the series.

Do: open https://www.babbageindex.com/methodology and read the licence section. If it has been extended, ask for the date limit in the collector to be moved. If not, ask the publisher to extend it.

## 4. Check the first automatic run (**date: Thursday 31 December 2026, after 15:17 UTC**)
All runs so far were started by hand. The schedule has not yet been proven.

Do: that evening, open the page and look at "Last collection". It should say 31 December. On the Data page, check that Clore.ai is no longer marked as failed; it failed in one run on 28 December. If not, open https://github.com/nemasha42/compute-index-tracker/actions, choose "Collect", then "Run workflow", and report any red cross. Check that GitHub emails you about failed runs: GitHub Settings, Notifications, Actions.

## 5. Get better price data
Usable prices are thin (see REPORT.md). Three large clouds would help most, but their terms bar this use or do not clearly allow it.

Do:
- Ask **Microsoft** (Azure Retail Prices), **Amazon** (AWS Price List) and **Oracle** (list-price API) for written permission to "store list prices for GPU machines twice a week and republish them with credit on a free public page".
- Read Oracle's terms in a browser, because our tools were refused: https://www.oracle.com/legal/terms/. The question is whether they allow automated reading and reuse of list prices.
- Confirm **Google Cloud**, which we already collect: open https://cloud.google.com/products/compute/pricing/accelerator-optimized, follow the terms link at the bottom, and check that nothing bars reuse. If something does, ask for the source `gcp` to be switched off.
- Look over the other sources we collect because no restricting clause was found: Clore.ai, Cirrascale, Modal and Jarvislabs. This was our reading, not legal advice. The reasons are in [research/price_sources.md](research/price_sources.md).

## 6. Decide on the remaining Silicon Data addresses
Its terms reportedly bar linking without consent. The page does not make these addresses clickable, but some data, settings and record files still contain them, and the Methodology page prints them as plain text.

Do: either get consent (item 1, question 4) or say "remove all Silicon Data addresses from the files and the site".

## 7. Decide on old figures in the public history
Early versions of the research files quoted figures from OKX, Polymarket, Bitget, Kalshi, Gate and Lighter, and two index values (06.ai and gradually.ai). They are gone from the current files, but anyone can still find them in the repository's history.

Do: say either "leave the history" or "rewrite the history to remove them". Rewriting is disruptive and should happen before item 8. Copies made by others cannot be recalled.

## 8. Protect the record from being rewritten
The main branch has no protection today, so the collected history could be overwritten.

Do: on GitHub open the repository, then Settings, Rules, Rulesets, New branch ruleset. Set enforcement to Active, target the default branch, tick "Block force pushes" and "Restrict deletions", and save. Do not tick "Require a pull request": it would block the automatic job.

## 9. Before making this a business
- **BenchLM** is licensed for non-commercial use only. Ask it for a commercial licence, or say "drop BenchLM".
- **Choose a licence** for this project's own code and text. None is set, so others have no right to reuse them. If you want reuse, name one, for example MIT for code.
- **Exchange data** (volume, open interest, prices from CME and others) needs a licence from each exchange. Ask only if you want these on the page. See [research/contracts.md](research/contracts.md).

## 10. Check sources before quoting the market research
In [research/pmf_evidence.md](research/pmf_evidence.md), claims marked [search] were seen only in search summaries.

Do: open the link for each one before you repeat it in public, to investors or to customers.

## 11. Keep copies of changed method pages
The project records that a method page changed, but cannot publish its text. If a page changes and nobody saves it, the new wording can be lost.

Do: when the Methodology page lists a new change under a source document, open Terminal and run:

```
cd ~/MyProjects/compute_indeces
.venv/bin/python -m cit capture-documents
```

The page always says, for four indices, that it cannot confirm a copy has been saved: copies are private and the automatic job never sees them. Copies of the 28 December 2026 wording of all four already exist on the computer that built the project, so nothing is urgent.
