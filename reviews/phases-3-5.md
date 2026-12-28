# Adversarial review — Phases 3–5

I found **20 defects**, ordered by severity. Several affect the data already published. Others are reproducible failures that the current tests miss.

## High severity

1. **Matched price changes include changes in the composition of offers.**  
   `src/cit/series.py:52–81, 218–231`, `src/cit/sources/gcp.py:66–79`  
   Distinct machine configurations share the same offer identity. I replayed the two real Jarvis A100 listings, priced at $1.49 and $0.89. Removing the cheaper listing without changing either price produced a matched increase of **$0.30**. Removing one GCP H100 configuration similarly produced a false $0.307 increase. These changes feed directly into hedge effectiveness.  
   **Fix:** Preserve machine SKU, memory variant and other distinguishing offer attributes in the matching key. Reprocess affected observations and test disappearing configurations.

2. **Daily pasted histories are annualised as twice-weekly observations.**  
   `site/static/basis.js:7, 27–44`, `site/static/basis-math.js:61–78, 170–173`  
   Thirty-one consecutive daily observations produce 30 retained changes, immediately qualify for hedge effectiveness and receive the annualisation factor √104. The page labels them twice weekly. For calendar-daily independent changes, that understates annual volatility by about 47%.  
   **Fix:** Resample both histories onto the declared observation grid before calculating changes, or implement explicit daily sampling with appropriate thresholds and annualisation.

3. **Monthly costs can be compared with the previous month's index.**  
   `site/static/basis.js:39–48`, `site/static/basis-math.js:16–18, 53–58, 106–122`  
   Monthly pasted dates become the first day of the month. With January–March costs of 5, 6, 7 and month-end indices of 4, 5, 6, the calculator reports March basis **2 instead of 1**. Hedge changes nevertheless use the correctly corresponding months. The same result row therefore describes two different pairings.  
   **Fix:** Construct monthly level pairs by calendar month and use them consistently for basis, charts, sample counts and hedge changes.

4. **A slow response can exhaust the entire scheduled job before any data is saved.**  
   `src/cit/http.py:139–141, 176–178`, `src/cit/collect.py:239–246`, `.github/workflows/collect.yml:14`  
   Deadline checks occur only when `iter_bytes(chunk_size=65536)` yields a complete chunk. A server sending one byte every 20 seconds avoids the 30-second read timeout. A simulated stream exceeded the 180-second source budget and reached **2,802 seconds** before detection, beyond the workflow's 45-minute limit. The ledger is written only after all sources finish.  
   **Fix:** Check deadlines on incoming chunks before buffering, enforce a hard wall-clock source deadline and reserve enough job time to persist completed observations.

5. **A concurrent ledger commit causes the scheduled observations to be lost.**  
   `.github/workflows/collect.yml:47–57`, `src/cit/store.py:224–229, 260–269, 344–348`  
   If someone pushes a correction while collection is running, both manifests reference the same previous run. Rebasing the bot commit preserves those references. The next verification reports a broken chain and the runner exits without publishing its observations.  
   **Fix:** After a rejected push, rebuild the unpublished run against the new ledger tip, preserving the observations and regenerating dependent records. Recompute the report before retrying.

6. **A malformed index value can permanently break subsequent site builds.**  
   `src/cit/sources/__init__.py:111–113`, `src/cit/collect.py:114–122`, `src/cit/sitebuild.py:43–46`  
   The collector applies the $0.01–200 bound only to `Price` records. I confirmed it accepts a Spheron fixing of `300`, and even `1e22`. The latter raises `decimal.InvalidOperation` during site rounding. Because every build processes historical values, subsequent valid runs do not repair the failure.  
   **Fix:** Apply unit-specific bounds to index records and validate site representability before accepting observations. Quarantine invalid records at the source boundary.

7. **The Jarvis terms monitor hashes an advertisement instead of the terms.**  
   `config/documents.toml:31–39`, `src/cit/documents.py:110–133, 175–176`, `data/ledger/2026/20261228T230150Z/documents.jsonl:4`  
   The recorded snapshot contains 81 characters. I reproduced its exact SHA-256 from the B200 promotional banner in the saved Jarvis pricing HTML. The legal text is absent. The collector nevertheless reports successful monitoring of the [Jarvis terms page](https://jarvislabs.ai/termsandservice).  
   **Fix:** Locate the actual legal document, validate expected headings and substantive content, and mark monitoring unavailable until extraction succeeds.

8. **The calculator treats a perfect self-comparison as evidence of hedge effectiveness.**  
   `site/static/basis.js:235–242, 275–285`  
   Selecting another index as cost leaves that same index among the hedge candidates. Using the actual ledger, MPW against itself produces **100% HE\*** across 42 changes. BenchLM frontier likewise produces 100% across 44 changes. This is a mathematical identity with no independent hedge evidence.  
   **Fix:** Exclude the selected proxy from hedge candidates or explicitly mark the self-comparison as an identity and suppress effectiveness statistics.

9. **ModelPriceWatch composition changes are treated as market movements.**  
   `src/cit/sources/mpw_llm.py:20–23`, `site/static/basis.js:39–44`, `data/ledger/2026/20261228T230150Z/index_values.jsonl:135–136`  
   The collector uses MPW's dated citation archive. It records 4.66 on July 25 and 4.39 on August 1. MPW explicitly identifies the latter change as the addition of Meta to the basket and warns against calculating trends across these bases. The calculator discards that distinction. [Publisher methodology](https://modelpricewatch.com/price-index/methodology/).  
   **Fix:** Retain the archive for dated quotations. Use the publisher's chain-linked series for changes where permitted, or exclude transitions between incompatible basket versions.

## Medium severity

10. **A missing basket leg can erase a genuine cost movement.**  
    `site/static/basis-math.js:32–42, 69–76`  
    Consider two equally weighted legs initially priced at 1. The first rises to 3 while the second is missing. When both return, their latest individual changes are zero. I reproduced a basket level moving from 1 to 2 with a reported matched change of **zero**. The calculation loses the first leg's intermediate movement.  
    **Fix:** Accumulate each leg's changes between common basket dates, checking that all chains cover precisely the same interval. Otherwise return a missing change.

11. **The published 30-day change can actually cover 58 days.**  
    `site/static/levels.js:29–35`, `config/indices.toml:169–181`  
    For the December 28 GRPI observation, the comparison target is November 28. The monthly age allowance selects October 31 at 109.66. The page consequently reports a 3.37-point change over 58 days under a 30-day heading.  
    **Fix:** Require a sufficiently close reference observation, show the actual comparison dates, or present a clearly labelled month-over-month calculation.

12. **GRPI monthly averages become dependent on collection frequency.**  
    `src/cit/sources/gpurentalprices_grpi.py:21–26`, `src/cit/collect.py:147–152`, `site/static/basis-math.js:83–103`  
    The current month's `month_end_date` advances as the publisher updates its data. The ledger already contains December 28 as a monthly observation. A December 31 observation will coexist with it, and the calculator will average both. Future months can accumulate eight or nine provisional readings while older months have only one. The [publisher provides actual monthly averages](https://gpurentalprices.com/gpu-price-index).  
    **Fix:** Distinguish provisional readings from completed monthly observations. Use the publisher's monthly mean or one consistently defined closing value per completed month.

13. **A regression failure prevents publication of otherwise valid observations.**  
    `.github/workflows/collect.yml:33–35, 64–74`, `src/cit/sitebuild.py:378`, `.github/workflows/site.yml:29–30`  
    The ledger is pushed before the job deliberately fails. The dependent site job then inherits GitHub's default `success()` condition and is skipped. The bot push cannot trigger a replacement deployment. Furthermore, the site build itself requires regression to succeed and the workflow runs it twice. [GitHub status conditions](https://docs.github.com/en/actions/reference/workflows-and-actions/expressions#status-check-functions), [token-trigger behaviour](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).  
    **Fix:** Separate successful ledger publication from regression status. Deploy verified data with an explicit unavailable-regression state, and retain the failed workflow notification.

14. **A rate-limited robots.txt request is treated as permission to crawl.**  
    `src/cit/http.py:98–106, 151–157`  
    I reproduced a robots response of HTTP 429 with `Retry-After: 90`. The client abandoned the robots retry, installed unrestricted rules, and immediately requested the target page. This defeats the server's requested waiting period. [HTTP 429 specification](https://www.rfc-editor.org/rfc/rfc6585#section-4).  
    **Fix:** Treat exhausted or excessive-delay robots rate limits as temporary refusals. Preserve the host cooldown across sources.

15. **CSV formula protection misses full-width formula characters.**  
    `src/cit/sitebuild.py:68–77`, `src/cit/sources/clore.py:23–24, 43–49`  
    I passed a synthetic Clore GPU description beginning with a full-width equals sign through the actual parser and CSV exporter. It was accepted and exported unchanged. Some spreadsheet locales interpret these characters as formula initiators. The guard also omits line feed. [OWASP CSV injection guidance](https://owasp.org/www-community/attacks/CSV_Injection).  
    **Fix:** Check a Unicode-normalised representation for dangerous prefixes, including line feeds, while preserving the original text in the ledger. Add end-to-end CSV tests using external string fields.

16. **Published attribution omits requested credits and licence information.**  
    `site/static/common.js:40–49`, `src/cit/sitebuild.py:49–81, 338–350`  
    The credits use abbreviated publisher names and plain-text licence labels. The standalone downloads lack licence metadata. BenchLM specifically requests credit to the [BenchLM Token Price Index](https://benchlm.ai/token-price-index), and [Babbage](https://www.babbageindex.com/methodology) requests its full index name with a link. The Creative Commons licences also require licence information and indications of modifications where applicable. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/legalcode.en#s3), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode.en#s3).  
    **Fix:** Centralise source-specific credits, canonical links, licence URLs and transformation notices. Publish them alongside downloadable data as well as charts.

17. **The data page understates exclusions by 881 rows.**  
    `src/cit/sitebuild.py:244–258`, `src/cit/series.py:158–166`, `src/cit/sources/clore.py:51`  
    The actual ledger contains 997 prices. The series pipeline excludes **897**, but the health data reports only **16**. All 881 Clore observations lack a known billing period and therefore lack a converted hourly price. The exclusion counter has no category for them.  
    **Fix:** Use a shared eligibility function that returns an exclusion reason. Test that included and excluded raw-row counts reconcile to the ledger total.

18. **The Spheron parser removes the publisher's indicative-price warning.**  
    `src/cit/sources/spheron_sgpi.py:27–30`, `src/cit/sources/__init__.py:114–134`  
    Spheron's December 11 B200 spot value of 7.0431 is explicitly marked indicative, based on only two providers. The collector preserves the number and discards the status, making it indistinguishable from a full fixing in charts and calculations. [Publisher data](https://www.spheron.network/gpu-price-index/data/latest.json), [methodology](https://www.spheron.network/gpu-price-index/methodology/).  
    **Fix:** Store fixing quality and provider count, display them on the site, and define an explicit policy for including indicative values in risk statistics.

19. **Constant changes are described as unchanged costs.**  
    `site/static/basis-math.js:135–138, 168–183`, `site/static/basis.js:63–64`  
    A cost rising by exactly $1 on every observation has zero variance of changes. After 30 changes, the calculator claims the cost did not change and that a futures position would have added risk. The cost actually increased by $30.  
    **Fix:** Check whether every change is zero separately from whether their variance is zero. Explain that effectiveness is undefined when changes have no variation, without asserting that the price stayed constant.

20. **The methodology page invents change dates and misstates two index bases.**  
    `src/cit/sitebuild.py:161–173, 210–211`, `config/indices.toml:488, 502`  
    All four monitored methodologies are reported as changed on December 28 because their first snapshots are treated as revisions. Separately, BenchLM mid and budget are described as having March 2023 bases, although both begin at 100 in March 2024 in the ledger. The [publisher defines each tier's base](https://benchlm.ai/token-price-index/methodology) as its first available month.  
    **Fix:** Track first observation separately from confirmed changes. Derive each tier's base date from its own series.

---

**Verification:** All 22 JavaScript tests and 53 read-only Python tests passed. The committed ledger passed verification. The failures above were found through additional in-memory reproductions, inspection of stored observations and comparison with publisher documentation.

I found no demonstrated DOM XSS or transmission or persistence of pasted histories. The Babbage parser correctly rejects post-2026 fixings. Independent live robots verification was incomplete because most robots files were unavailable through the web tool and the direct network approval request failed. Finding 14 was reproduced with a mock transport.

No files were edited.