# Reserved-price quotes for the Compute Desk list leg

Searched 2026-12-29. No values here. All values are under private/ (individual research use).

- Per-provider quotes: private/values/desk_reserved_quotes.csv
- Weekly cross-provider aggregate: private/values/desk_reserved_aggregates.csv
- Raw pages: private/raw/reserved/ (URL and status log: _urls.tsv)

## Bottom line

No new per-provider history for 2026-08-01 to 2026-12-28 was found. The new material is a
snapshot (2026-12-20 and 2026-12-29) plus one weekly aggregate series. The snapshot can
replace stale inputs at the end of the window only. It should not be back-filled.

## Sources by kind of date

| Source | GPUs | Term | Date seen | Kind |
|---|---|---|---|---|
| DigitalOcean price page | H100, H200 | 1 year | 12-29 | Live page; states new pricing from 2026-08-01, so dated effective date (that today's numbers held since then is an inference) |
| Avian B200 page | B200 | 1 year | 12-29 | Page dated by month (December 2026) |
| amcompute comparison pages | H100, H200, B200 | 1 year | 12-20 | Dated secondhand table of provider pages (includes marketplaces and non-US regions; see method column) |
| Lambda pricing | H100, B200 | 2 weeks to 1 year | 12-29 | Undated standing page |
| Verda pricing | H100, H200, B200 | 1 year | 12-29 | Undated standing page; DERIVED from on-demand and published discount |
| Hyperstack pricing | H100, H200, B200 | not stated | 12-29 | Undated standing page, "starting from" |
| Together pricing | H100, H200, B200 | 31-90 days | 12-29 | Undated standing page; longer terms on request |
| CloudRift pricing | H200 NVL only | 3 months | 12-29 | Undated standing page; H100 SXM and B200 on request |
| Civo pricing | H100, H200, B200 | 36 months (not 1 year) | 12-29 | Undated standing page; B200 row looks wrong (commitment above on-demand) |
| getdeploying weekly CSV (CC BY 4.0) | H100, H200, B200 | 12 months | weekly 2025-12-29 to 2026-12-28 | Dated aggregate; provider mix changes week to week; hyperscalers cannot be removed |

## Already held (not re-added)

Dated histories in private/raw/prices.csv from hf_gpurentalprices (Civo, Gcore, Gpu-mart,
Seeweb, Hyperstack, ImpossibleCloud, Latitude), hf_lantern (Civo, Hyperstack), medienor
(DigitalOcean 1 year and Together short terms, 11-02 to 12-29) and web archive (Nebius,
Verda, ending 2025-06).

## Use with care

- Lambda, Together, CloudRift, Hyperstack and Civo are not true one-year quotes.
- amcompute rows for the same provider can repeat (regions, variants). Filter by region and
  provider type, and take one value per provider before any median.
- everymegawatt.com/gpu-prices displays a Compute Desk one-year blend. That is the target,
  not an input. Its provider rows repeat pages listed above.
- auradigitalglobal/gpu-rental-price-index on Hugging Face has reserved terms but is derived
  from getdeploying. Not independent.

## Failed or empty

- Refused or blocked, not retried: Fluidstack (429), Vultr (403), Scaleway (403).
- No page or no response: Genesis Cloud, Sesterce, Hyperbolic, TensorWave, Qumulus, Packet,
  getdeploying reserved page.
- Reserved price not published (contact sales, or discount without a usable price): Nebius,
  Crusoe, RunPod, CoreWeave, Jarvislabs, Voltage Park, Denvr, Latitude, GMI, Massed Compute,
  Thunder, Cirrascale main page.
- Hugging Face: other sampled GPU price datasets showed no reserved term; ComputeTicks offers
  has only on-demand, spot and interruptible.
- GitHub: no repository found with reserved-price git history. becloudready/gpu-price
  mentions "reserved" in code, but no data file was shown to hold it; other candidates'
  code search returned nothing.
- gpuhunt and SkyPilot catalogs: no usable neocloud reserved history.
- Web search: no dated provider price announcement between September and November other than
  DigitalOcean's effective 2026-08-01.

## Not tried

web.archive.org (excluded until 2027-01-05). It is the main route to past versions of the
standing pages above.
