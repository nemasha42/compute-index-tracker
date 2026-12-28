Reviewed Phase 1 and Phase 2 at commit `ac5893c`, excluding the collector work in progress. I reproduced the statistical failures below using in-memory examples and checked the relevant publisher terms. No files were changed.

**I would block public release on findings 1–6.** The most serious problems are misleading regression confidence, historical data contamination and publication rights.

## Critical

### 1. The regression can certify a hedge that tracks none of the index movements

`src/cit/regression.py:76–83, 95–101, 131` · `tasks/02-regression.md:69–78`

**Failure.** Two providers move in opposite directions, leaving their equal-weighted provider-type average constant at $3. The index fluctuates independently between $2.90 and $3.10.

I reproduced the following result over 60 observations.

| Metric | Result |
|---|---:|
| Basket price variation | Zero |
| Out-of-sample RMSE | $0.1000 |
| Previous-value RMSE | $0.1398 |
| Reported weight range | 100%–100% |
| Verdict | **usable** |

A constant basket beats the previous-value forecast for a mean-reverting series. It cannot hedge any of its price changes.

**Fix.** Require variation in the fitted basket, compare against a rolling-mean or constant baseline, and separately evaluate out-of-sample variance reduction in changes. Reserve any hedge-reliability verdict for the latter.

### 2. Completely unidentifiable weights receive perfect confidence intervals

`src/cit/regression.py:24–30, 47–53, 81–82`

**Failure.** Two providers publish identical moving prices. Any allocation between them fits equally well. I reproduced a `usable` result assigning 100% to one and 0% to the other, with bootstrap intervals of exactly 100%–100% and 0%–0%.

The deterministic solver repeatedly selects the same arbitrary solution. Bootstrapping does nothing to expose the ambiguity.

**Fix.** Test identifiability under the sum-to-one constraint. Merge indistinguishable columns, detect near-collinearity and calculate feasible weight ranges among comparably good solutions. Suppress individual weights when they cannot be distinguished.

### 3. Future observations and restatements leak into historical predictions

`src/cit/series.py:25–33` · `src/cit/regression.py:217–249, 274–279`

**Failure.** `index_series` collapses all observations of a fixing to its latest value and discards when that value became known. Regression subsequently treats it as available on its original date.

I supplied 20 historical fixings first observed after all 20 fitting dates. The regression returned `usable`, with zero out-of-sample error.

This matters directly for Spheron, whose [methodology](https://www.spheron.network/gpu-price-index/methodology/) permits replacing historical fixings within 30 days.

**Fix.** Preserve observation timestamps and revision history. Construct each historical training set using only information available at its cutoff. Report retrospective reconstruction separately from real-time predictive performance.

### 4. The public repository still redistributes restricted OKX data

`research/contracts.md:104–116, 123` · `research/contracts.json:746–760` · `research/phase1_review.md:71`

**Failure.** Prices, volume and open interest were removed from the current files, but API-derived index composition, instrument specifications and position-limit information remain. The original volume and open-interest fields are also recoverable from commit `ebad8e8`.

The [OKX API Agreement, §§1.8, 2 and 9.4](https://www.okx.com/help/okx-api-agreement) expressly covers instrument specifications and public endpoints, with redistribution requiring written consent.

**Fix.** Remove remaining API-derived fields unless independently sourced under suitable terms. Obtain permission or arrange a coordinated purge of restricted historical content, including affected Git objects and published copies.

## High

### 5. Out-of-sample regression uses future information to construct its regressors

`src/cit/regression.py:45–46, 86–105, 119–123`

**Failure.** Provider eligibility, complete-case selection and moving/static classification are determined using the entire sample before rolling predictions are computed.

A provider that moves only during the final three observations is treated as a moving provider throughout the earlier training windows. Future missingness can similarly decide which providers and dates enter earlier predictions.

**Fix.** Repeat provider selection, classification and grouping independently inside every expanding training window. Evaluate both baselines on the same eligible prediction dates and report the prediction count.

### 6. Historical backfills can overwrite genuinely observed prices

`src/cit/series.py:71–80` · `tasks/01-store.md:179–180`

**Failure.** A source reports a `latest` price of $2 on January 4. On January 5 it supplies a `history` price of $9 for January 4.

I reproduced a resulting January 4 series value of **$9**. The code eliminates older runs before enforcing `latest` precedence. A partial historical backfill can also erase unrelated models or regions from that source's earlier snapshot.

**Fix.** Resolve observation precedence before discarding runs, at the appropriate offer or series granularity. Preserve directly observed prices and expose conflicting historical values as revisions.

### 7. Index units disappear before regression

`src/cit/series.py:17–32` · `src/cit/regression.py:207–210, 237` · `tasks/01-store.md:40, 95`

**Failure.** An index registered as USD/GPU-hour receives an observation in index points, or an existing observation is corrected to `index_points`. The series discards the observation's unit. Regression accepts its numerical value as dollars because it checks only the registry.

A rebased value of 113 can consequently become $113/GPU-hour.

**Fix.** Validate every observation's unit against its index definition, including corrected rows. Preserve units in series objects and reject mixed-unit histories or split them into explicitly versioned series.

### 8. Matched changes still manufacture market movements when offer composition changes

`src/cit/series.py:86–95, 105–116` · `ARCHITECTURE.md:145–149`

**Failure.** One provider has unchanged US and European prices of $2 and $4. The European listing disappears on the next run. The `any` region provider median falls from $3 to $2.

I reproduced a matched change of **−$1**, despite no underlying offer changing price. The same issue affects GPU variants, instance sizes and marketplace offers.

**Fix.** Match comparable offers within each provider before computing matched-provider changes. Maintain separate cross-sectional levels and composition-controlled changes, with coverage counts for both.

### 9. Serverless GPU charges and complete VM rentals can enter the same basket

`research/price_sources.md:222–228, 270–276` · `tasks/01-store.md:50–69` · `src/cit/series.py:86–91`

**Failure.** The research explicitly says to keep Modal separate from VM rentals. The series key has no service or billing-scope dimension.

[Modal](https://modal.com/pricing) quotes GPU, CPU and memory separately. [Google Cloud](https://cloud.google.com/products/compute/pricing/accelerator-optimized) quotes accelerator-optimized machine configurations. Dividing the latter by GPU count does not make the economic products equivalent.

The Phase 2 unit specification also omits per-second prices.

**Fix.** Record service type and bundled resources, support per-second normalization explicitly, and separate serverless GPU-only charges from complete VM rates unless a comparable basket has been defined.

### 10. Regression output paths can overwrite the ledger itself

`src/cit/regression.py:255–269, 272, 306–308`

**Failure.** Passing an existing ledger file as `--json` truncates and replaces it. Passing one as `--report` appends or replaces report content inside it. Symlinks can produce the same result.

This bypasses every append-only protection in `Ledger.write_run`. Verification may detect the damage afterwards, but an uncommitted observation can already be lost.

**Fix.** Reject output destinations resolving inside the ledger or staging directory, reject aliases of existing ledger files and overlapping report/JSON destinations, and use atomic output replacement.

### 11. Concurrent writers can successfully create a broken ledger

`src/cit/store.py:129–139, 161–176`

**Failure.** Two writers with different run IDs simultaneously read the same previous run. Each creates its own staging directory, references the same predecessor and successfully renames its run into place.

Both callers receive success. The resulting linear manifest chain fails verification.

**Fix.** Serialize writers with a ledger-wide interprocess lock covering predecessor selection through publication. Verify the current tip before appending and add a concurrent-writer test.

### 12. Corrections can permanently introduce invalid registry references

`src/cit/store.py:103–111, 155–158, 265–266` · `src/cit/series.py:86`

**Failure.** A correction replaces `gpu_model` with a misspelled identifier. `check_target` validates the resulting record's schema but skips registry validation.

I reproduced an accepted correction that subsequently causes `provider_series` to raise `KeyError`. Ledger verification also accepts the correction.

**Fix.** Validate the applied replacement against an appropriate versioned registry at correction time and during verification. Keep historical registry identifiers resolvable.

### 13. The proposed Compute Desk workaround omits an explicit restriction on analysis

`research/indices.md:146` · `research/pmf.md:26–32, 109` · `research/phase1_review.md:59`

**Failure.** The research recommends allowing users to paste licensed-to-view series for local comparison, while prohibiting reverse engineering.

[General Index's terms](https://www.general-index.com/terms-conditions) also explicitly prohibit analysis of GX Data under the website's permitted-use provisions. Local correlation and basis calculations can fall within that restriction even without estimating weights or uploading data.

**Fix.** Distinguish viewing rights from analytical-use rights. Require a licence covering the proposed analysis for GX-sourced data. Document that separate customer agreements may grant broader rights.

### 14. Silicon Data links remain public despite the recorded linking restriction

`research/indices.md:51–56, 69–74, 87–92` · `research/pmf_evidence.md:66` · `research/methodology/silicondata-gpu.md:4–5`

**Failure.** The repository acknowledges the restriction but continues publishing clickable links to product, methodology and pricing pages. The publisher's [terms of use](https://www.silicondata.com/terms-of-use) expressly require prior written consent for linking.

**Fix.** Obtain consent or remove the direct links from public Markdown and generated content. Use regulator filings and independently licensed references where possible.

## Medium

### 15. Correction-only runs change regression results

`src/cit/regression.py:217–220, 244–248, 274–275`

**Failure.** All ledger runs enter the regression calendar, including corrections. A correction between two scheduled observations becomes the immediately preceding run and prevents a permitted price carry-forward.

I reproduced the following change without altering any relevant observation.

| Calendar | Observations | Verdict |
|---|---:|---|
| Scheduled runs only | 20 | usable |
| Same runs plus one unrelated correction | 19 | insufficient_data |

**Fix.** Build the observation calendar from collection runs. Apply corrections separately from calendar construction.

### 16. An index can appear to have 60 paired observations with zero provider prices

`src/cit/regression.py:87–90, 104–116, 144–148`

**Failure.** When no provider survives screening, `all(axis=1)` over zero columns evaluates to true for every row. I reproduced `n=60`, `insufficient_movement`, and a paragraph claiming prices hardly moved when there were no provider prices whatsoever.

**Fix.** Detect an empty retained provider set explicitly. Report zero paired observations, a coverage failure and the number of providers excluded.

### 17. Different models receive a shared reliability verdict

`src/cit/regression.py:119–132, 157–176, 300–304`

**Failure.** The index-level status comes exclusively from `models[0]`, while both models' weights appear in JSON and the report. A stable type-level fit can coexist with unreliable provider-level weights. Machine consumers receive no individual model status.

**Fix.** Give each model its own status, reasons and prediction count. Explicitly identify the headline model in JSON and distinguish tracking reliability from weight reliability.

### 18. The published simulation does not establish the implemented sample-size threshold

`ARCHITECTURE.md:168–172` · `tasks/02-regression.md:36–44, 82–83, 122–125`

**Failure.** The architecture reports three-weight recovery with 5% price movement per run. Under independent movement at that rate, with 20 observations, the probability that **none** of three providers has the required three changes is approximately 81.3%.

The implemented regression would refuse those fits. The documented recovery figures omit the eligibility rate, conditioning and reproducible simulation code. The committed recovery tests instead use 30% movement.

**Fix.** Publish a reproducible simulation of the actual implemented pipeline. Report refusal rates, conditional estimation errors, false-usable rates and results under correlated or duplicate providers.

### 19. The architecture overstates the collection permissions

`ARCHITECTURE.md:108–120` · `research/price_sources.md:5–14` · `research/pmf.md:135`

**Failure.** The architecture claims 19 permissible price sources. The final research authorizes six, including two judgment calls. A maintainer implementing the architecture literally could re-enable sources excluded during review.

**Fix.** Remove the obsolete count and reference a single authoritative, dated permissions inventory. Make ambiguous and unreviewed permissions fail closed.

### 20. The Git history check depends on local Git configuration

`src/cit/history.py:19–26` · `ARCHITECTURE.md:79–86`

**Failure.** `-m` uses Git's configurable merge-diff format. With `log.diffMerges=first-parent`, a merge that discards an added run from its second parent can escape the check. The surviving manifest chain remains valid, and the old branch tip is still an ancestor.

This is configuration-dependent. Git's default separate-parent format avoids this particular failure. See the [Git merge-diff documentation](https://git-scm.com/docs/git-log).

**Fix.** Explicitly specify `--diff-merges=separate` and test a merge that discards a whole run from either parent under conflicting Git configuration.

### 21. Document history can contain dangling snapshot references

`src/cit/store.py:154–159, 257–266` · `tasks/01-store.md:77–87`

**Failure.** A document with `sections=None` and `same_as` referencing a nonexistent price record passes schema validation. The store checks correction references but does not validate document or document-change references.

The only retained section metadata for that snapshot can therefore be unrecoverable while verification reports success.

**Fix.** Require `same_as` to reference an earlier full snapshot of the same document with matching content identity. Validate document-change references, document IDs and chronological ordering as well.

### 22. Minimum order size is recorded as contract size

`research/contracts.json:763–775`

**Failure.** Lighter's `contract_size` contains minimum quantity and minimum USD order value. Neither establishes how many GPU-hours one contract represents. A downstream hedge-sizing calculation could interpret the trading minimum as a contract multiplier.

**Fix.** Leave the multiplier null until independently verified. Store minimum quantity, minimum notional and contract multiplier in separate fields.

---

**Highest priority:** resolve the publication-rights issues, establish point-in-time regression inputs, and separate price-replication accuracy from hedge effectiveness and weight identifiability. Until then, the `usable` verdict is unsafe to present as evidence of hedge suitability.