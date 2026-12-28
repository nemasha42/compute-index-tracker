# Raw price sources for a GPU rental index

All URLs fetched with curl, user agent `compute-index-tracker/1.0`, on 2026-12-28. Every claim below is from the listed URL or terms URL as retrieved that day. Machine-readable copy: `price_sources.json`. Samples: `tests/fixtures/price-<id>.*`.

## How to read the verdicts
- allowed: the provider documents the endpoint for unauthenticated or programmatic download (Azure, AWS).
- unclear: no prohibition found, or terms unreadable, or conflicting. Not a grant of reuse rights. Terms were keyword-searched, not legally reviewed.
- prohibited: terms bar automated collection or database building. Do not collect.

## Cautions
- Only Azure and AWS are clearly safe. Collecting "unclear" sources is a project decision to log.
- HTML and catalog fixtures are copies of third-party pages going into a public repo. Consider keeping only extracted price rows for "unclear" sources.
- Aggregators (gpuhunt, SkyPilot) contain rows from providers that prohibit collection; filter those out rather than taking them second-hand.
- Page parsers must fail closed: no match means no value.

## Collectable, best first

| # | id | type | format | robots | terms |
|---|---|---|---|---|---|
| 1 | azure | hyperscaler | JSON | ok | allowed |
| 2 | aws | hyperscaler | JSON index + per-region CSV/JSON | ok | allowed |
| 3 | oracle | hyperscaler | JSON | ok | unclear |
| 4 | verda | neocloud | JSON | ok | unclear |
| 5 | ovh | neocloud | JSON | ok | unclear |
| 6 | scaleway | neocloud | JSON | ok | unclear |
| 7 | akash | marketplace | JSON | ok | unclear |
| 8 | clore | marketplace | JSON | ok | unclear |
| 9 | linode | neocloud | JSON | ok | unclear |
| 10 | vultr | neocloud | JSON | ok | unclear |
| 11 | lambda | neocloud | HTML | ok | unclear |
| 12 | coreweave | neocloud | HTML | ok | unclear |
| 13 | crusoe | neocloud | HTML | ok | unclear |
| 14 | nebius | neocloud | HTML | ok | unclear |
| 15 | together | neocloud | HTML | ok | unclear |
| 16 | hyperstack | neocloud | HTML | ok | unclear |
| 17 | digitalocean | neocloud | HTML | ok | unclear |
| 18 | paperspace | neocloud | HTML | ok | unclear |
| 19 | latitude | neocloud | HTML | ok | unclear |
| 20 | civo | neocloud | HTML | ok | unclear |
| 21 | cirrascale | neocloud | HTML | ok | unclear |
| 22 | modal | neocloud | HTML | ok | unclear |
| 23 | jarvis | neocloud | HTML | ok | unclear |
| 24 | hotaisle | neocloud | HTML | ok | unclear |
| 25 | salad | marketplace | HTML | ok | unclear |
| 26 | primeintellect | aggregator | HTML | ok | unclear |
| 27 | sesterce | aggregator | HTML | ok | unclear |
| 28 | gcp | hyperscaler | HTML | ok | unclear |
| 29 | gpuhunt | aggregator | ZIP of CSVs | ok | unclear |
| 30 | skypilot | aggregator | CSV | ok | unclear |

## Details

### azure: Microsoft Azure
- URL: https://prices.azure.com/api/retail/prices?$filter=serviceName eq 'Virtual Machines' and contains(armSkuName,'H100') (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **allowed**. Docs: "an unauthenticated experience to get retail rates for all Azure services". https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices
- GPUs: H100, H200, A100, other N-series via further filters
- Terms offered: on-demand, spot, low-priority, reserved-12m, reserved-36m, reserved-60m
- Regions: armRegionName (36 in H100 sample). History: effectiveStartDate per meter only; no archive found
- Parsing: Public, no key. URL-encode. Follow NextPageLink (1000/page). One filter per GPU family. type=Consumption/Reservation/DevTestConsumption; Spot and Low Priority are in skuName/meterName. Reservation retailPrice is the total for the term, not hourly. Prices are per VM: divide by GPU count (map needed).

### aws: Amazon EC2 Price List (bulk)
- URL: https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/region_index.json (retrieved 2026-12-28); JSON index + per-region CSV/JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **allowed**. Docs recommend the bulk API "to find and download price list files programmatically". Separate aws.amazon.com Site Terms bar robots on the AWS Site. https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/using-the-aws-price-list-bulk-api.html
- GPUs: A100, H100, H200, B200, L4/A10G/T4 families
- Terms offered: on-demand, reserved-12m, reserved-36m, savings-plan
- Regions: all AWS regions (region_index). History: Versioned: offers/v1.0/aws/AmazonEC2/index.json lists 125 versions from 2015-12-09
- Parsing: us-east-1 CSV is 303 MB: stream and filter. 5 metadata lines, then header. Filter Linux, Shared, Used capacity; TermType OnDemand/Reserved. Divide by GPU count. Savings Plans: /savingsPlan/v1.0/aws/AWSComputeSavingsPlan/current/region_index.json. Spot is not in this file.

### oracle: Oracle Cloud list-price API
- URL: https://apexapps.oracle.com/pls/apex/cetools/api/v1/products/?currencyCode=USD (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. API is documented for programmatic use, but site terms say: "not to use any robot, spider, scraper or other automated means". robots.txt on apexapps returns 403 (no rules readable). https://www.oracle.com/legal/terms/
- GPUs: A10, A100, H100, H200, B200, B300, GB200, GB300, L40S, MI300X, MI355X, RTX PRO 6000
- Terms offered: on-demand
- Regions: single global price. History: lastUpdated only
- Parsing: items[] with displayName containing "GPU"; value is per GPU-hour (check metricName). One global price list. Exclude Cloud@Customer, VMware and Roving Edge rows.

### verda: Verda (ex DataCrunch)
- URL: https://api.verda.com/v1/instance-types (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. "engage in any malicious automated use of the Services"; also restricts copying/distributing Information. https://verda.com/terms-and-conditions
- GPUs: V100, A100, H100, H200, B200, B300, GB300, L40S, RTX PRO 6000, RTX 6000 Ada
- Terms offered: on-demand, spot
- Regions: FIN-01, FIN-02, FIN-03, us-southwest-1. History: none found
- Parsing: Answered without a token. price_per_hour and spot_price are per instance (strings); divide by gpu.number_of_gpus. location_prices[] per location.

### ovh: OVHcloud public order catalog
- URL: https://eu.api.ovh.com/1.0/order/catalog/public/cloud?ovhSubsidiary=FR (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.ovhcloud.com/en/terms-and-conditions/contracts/
- GPUs: V100S, A10, A100, H100, H200, L4, L40S
- Terms offered: on-demand
- Regions: not split by region in addon price. History: none found
- Parsing: addons[] with planCode like h100-380.consumption; pricings[0].price / 1e8 = EUR per instance-hour (ex tax); confirm GPU count per flavour. US endpoint (api.us.ovhcloud.com, ovhSubsidiary=US) lists L4/L40S only in the sample.

### scaleway: Scaleway product catalog API
- URL: https://api.scaleway.com/product-catalog/v2alpha1/public-catalog/products?page_size=1000&product_types=instance (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Terms page returned HTTP 403; not read. Website pricing page also 403 (not bypassed). https://www.scaleway.com/en/terms/
- GPUs: L4, L40S, H100, B300, Render (P100)
- Terms offered: on-demand
- Regions: zones fr-par, pl-waw, others. History: none found
- Parsing: total_count 1004: page through. Keep products with properties.hardware.gpu. retail_price is EUR per MINUTE (see description) despite unit_of_measure=hour: multiply by 60. /instance/v1 products endpoint returns 0 prices, do not use.

### akash: Akash Network GPU prices
- URL: https://console-api.akash.network/v1/gpu-prices (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No readable terms page found (404 / script-only). https://akash.network/
- GPUs: T4, V100, A100, H100, H200 NVL, B300, RTX PRO 6000, RTX 3060-4090
- Terms offered: on-demand
- Regions: none. History: none found; snapshot only
- Parsing: models[].price min/max/med/weightedAverage USD per GPU-hour plus availability. Aggregate only.

### clore: Clore.ai marketplace
- URL: https://api.clore.ai/v1/marketplace (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://clore.ai/terms-and-conditions
- GPUs: consumer RTX and some datacentre GPUs (free-text specs)
- Terms offered: on-demand, spot
- Regions: host country in specs where given. History: none
- Parsing: No key in this fetch. servers[].price.usd.on_demand_usd/spot_usd per server (unit is per day or per hour: confirm with API docs before use). Drop owner and ids. specs.gpu is free text.

### linode: Akamai/Linode types API
- URL: https://api.linode.com/v4/linode/types (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Terms page returned HTTP 403; not read. https://www.linode.com/legal-website-terms/
- GPUs: RTX 6000 (Quadro), RTX 4000 Ada
- Terms offered: on-demand
- Regions: base plus overrides. History: none
- Parsing: data[] with gpus>0; price.hourly per instance; region_prices[] overrides.

### vultr: Vultr plans API
- URL: https://api.vultr.com/v2/plans?type=vcg&per_page=500 (retrieved 2026-12-28); JSON; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Terms and website return HTTP 403; not read. API robots.txt also 403. https://www.vultr.com/legal/tos/
- GPUs: L40S
- Terms offered: on-demand, preemptible field
- Regions: locations empty. History: none
- Parsing: Only 3 L40S plans returned without a key; hourly_cost per instance. Low value.

### lambda: Lambda
- URL: https://lambda.com/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Bars only "web crawling which is not restricted to a rate so as not to impair" servers. https://lambda.com/legal/terms-of-service
- GPUs: V100, A10, A100, H100, H200, B200, B300, RTX 6000
- Terms offered: on-demand, reserved 2 weeks-12 months (1-Click Clusters)
- Regions: not on page. History: none on page
- Parsing: Server-rendered tables; price per GPU-hour. lambda.ai redirects to lambda.com. Fetch once per run.

### coreweave: CoreWeave
- URL: https://www.coreweave.com/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://docs.coreweave.com/policies/terms-of-service
- GPUs: V100, A40, A100, H100, H200, B200, B300, GB200, GB300, L40, L40S, RTX PRO 6000
- Terms offered: on-demand, spot
- Regions: not on page. History: none on page
- Parsing: Server-rendered cards; price is per instance: divide by GPU count. Reserved discounts advertised without prices.

### crusoe: Crusoe
- URL: https://www.crusoe.ai/cloud/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Bars "engaging in disruptive crawling or scraping". https://legal.crusoe.ai/
- GPUs: A100, H100, H200, B200, B300, GB200, L40S, MI300X, MI355X
- Terms offered: on-demand, spot, reserved (contact sales)
- Regions: not on page. History: none on page
- Parsing: Server-rendered price table, per GPU-hour. Some models may be quote-only.

### nebius: Nebius
- URL: https://nebius.com/prices (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://docs.nebius.com/legal/terms-of-use/
- GPUs: H100, H200, B200, B300, GB200, GB300, L40S, RTX PRO 6000
- Terms offered: on-demand, spot (preemptible), commitment (quote)
- Regions: not on page. History: none on page
- Parsing: Server-rendered table, per GPU-hour.

### together: Together AI
- URL: https://www.together.ai/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.together.ai/terms-of-service
- GPUs: H100, H200, B200, B300, GB200, GB300
- Terms offered: on-demand, preemptible, reserved (contact sales)
- Regions: not on page. History: none on page
- Parsing: GPU cluster tables, per GPU-hour; page also holds token prices, so select the GPU tables only.

### hyperstack: Hyperstack
- URL: https://www.hyperstack.cloud/gpu-pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.hyperstack.cloud/terms-and-conditions
- GPUs: A100, H100, H200, B200, B300, GB200, L40, RTX A6000, RTX PRO 6000
- Terms offered: on-demand, spot, reserved (starting-from price)
- Regions: not on page. History: none on page
- Parsing: Server-rendered tables, per GPU-hour.

### digitalocean: DigitalOcean GPU Droplets
- URL: https://www.digitalocean.com/pricing/gpu-droplets (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.digitalocean.com/legal/terms-of-service-agreement
- GPUs: H100, H200, B300, L40S, RTX 6000, MI300X, MI325X, MI350X, MI355X
- Terms offered: on-demand, spot, reserved-12m
- Regions: not on page. History: none on page
- Parsing: Server-rendered tabs for reserved, spot and on-demand, per GPU-hour.

### paperspace: Paperspace (DigitalOcean)
- URL: https://www.paperspace.com/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.paperspace.com/legal/terms-of-service
- GPUs: A100, A40, H100, V100, A4000, A6000
- Terms offered: on-demand, reserved-36m
- Regions: not on page. History: none on page
- Parsing: Footnotes mark 3-year prices; do not read starred prices as on-demand.

### latitude: Latitude.sh
- URL: https://www.latitude.sh/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Terms page is script-rendered; body not read. https://www.latitude.sh/legal/terms
- GPUs: H100, B300, RTX PRO 6000
- Terms offered: on-demand, monthly, yearly
- Regions: not on page. History: none on page
- Parsing: "Starting at" hourly/monthly per server. /api/ is disallowed by robots; /pricing is allowed.

### civo: Civo
- URL: https://www.civo.com/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.civo.com/legal/terms
- GPUs: A100, H100, H200, B200, B300, L40S
- Terms offered: on-demand, commit-36m
- Regions: not on page. History: none on page
- Parsing: Tables with on-demand and 36-month columns; per instance.

### cirrascale: Cirrascale
- URL: https://www.cirrascale.com/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.cirrascale.com/terms-of-service
- GPUs: B200, B300, GB300, MI355X
- Terms offered: as-low-as (commitment unspecified)
- Regions: not on page. History: none on page
- Parsing: "As low as $/GPUhr": a floor price, not an on-demand quote.

### modal: Modal (serverless)
- URL: https://modal.com/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://modal.com/legal/terms
- GPUs: T4, L4, A10, L40S, A100, H100, H200, B200, B300, RTX PRO 6000
- Terms offered: per-second serverless
- Regions: not on page. History: none on page
- Parsing: Per second: x3600. Serverless premium; keep separate from VM rentals.

### jarvis: Jarvislabs
- URL: https://jarvislabs.ai/pricing (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Terms page is script-rendered; body not read. https://jarvislabs.ai/termsandservice
- GPUs: L4, A100, H100, H200, B200, RTX PRO 6000, A30
- Terms offered: on-demand, spot
- Regions: not on page. History: none on page
- Parsing: Table with on-demand and spot per GPU-hour.

### hotaisle: Hot Aisle
- URL: https://hotaisle.xyz/pricing/ (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://hotaisle.xyz/policies/terms-of-service
- GPUs: MI300X, MI355X
- Terms offered: on-demand
- Regions: not on page. History: none on page
- Parsing: Few prices, AMD only.

### salad: Salad
- URL: https://salad.com/pricing/ (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://salad.com/terms/
- GPUs: RTX 30/40/50 series, RTX PRO 6000
- Terms offered: on-demand (priority tiers)
- Regions: not on page. History: none on page
- Parsing: Consumer GPUs, per second/hour; check which tier each figure is.

### primeintellect: Prime Intellect home page
- URL: https://www.primeintellect.ai/ (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No automated-access clause found (keyword search). https://www.primeintellect.ai/terms-of-service
- GPUs: H200
- Terms offered: on-demand
- Regions: not on page. History: none on page
- Parsing: Only a few example prices on the home page. Not suitable as a series. Full marketplace API needs a key.

### sesterce: Sesterce compute list
- URL: https://cloud.sesterce.com/compute (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. No terms page found (404). https://www.sesterce.com/
- GPUs: V100, A10, A40, A100, H100, H200, B200, B300, L4, L40, L40S, RTX 4090, RTX 5090
- Terms offered: on-demand
- Regions: not on page. History: none on page
- Parsing: "From" $/h per GPU type; sourced from undisclosed providers.

### gcp: Google Cloud pricing pages
- URL: https://cloud.google.com/products/compute/pricing/accelerator-optimized (retrieved 2026-12-28); HTML; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Bars automated access "in violation of the machine-readable instructions"; robots.txt allows this path. https://policies.google.com/terms
- GPUs: V100, T4, L4, A100, H100, H200, B200, RTX PRO 6000
- Terms offered: on-demand, spot, cud-12m, cud-36m
- Regions: default region (us-central1) in table. History: none on page
- Parsing: 4 MB; tables per machine type, per instance: divide by GPU count. Default region only; https://cloud.google.com/spot-vms/pricing (17 MB) embeds many regions. Cloud Billing Catalog API needs a key.

### gpuhunt: dstack gpuhunt catalog
- URL: https://dstack-gpu-pricing.s3.amazonaws.com/v2/version (retrieved 2026-12-28); ZIP of CSVs; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Code is MPL-2.0; no licence or terms stated for the data. robots.txt is 403 (no rules). https://github.com/dstackai/gpuhunt
- GPUs: A100, H100, H200, B200, many others
- Terms offered: on-demand, spot
- Regions: per provider location (e.g. 130 GCP, 108 AWS). History: Only latest version confirmed; guessed older version URLs returned 403
- Parsing: GET version, then /v2/<version>/catalog.zip (375 KB). Columns instance_name, location, price (per instance), gpu_count, gpu_name, spot. datacrunch.csv duplicates verda.csv. Drop rows for providers whose own terms prohibit (runpod, cloudrift, oci pending).

### skypilot: SkyPilot catalog
- URL: https://raw.githubusercontent.com/skypilot-org/skypilot-catalog/master/catalogs/v8/aws/vms.csv (retrieved 2026-12-28); CSV; prices present without JavaScript
- robots: allows / no readable rule. Terms: **unclear**. Repository has no licence file; reuse rights are not granted explicitly. https://github.com/skypilot-org/skypilot-catalog
- GPUs: A100, H100, H200, B200, L4, L40S, V100, T4, others
- Terms offered: on-demand, spot
- Regions: per cloud (22 AWS regions in v7 sample). History: Git history: about 14,600 commits since 2022-07-22 (best backfill)
- Parsing: One folder per cloud under catalogs/v8 (fixture is v7 aws). Price and SpotPrice per instance; divide by AcceleratorCount.

## Needs a human

### Terms prohibit (ask the provider for written permission)

- **Vast.ai** https://console.vast.ai/api/v0/bundles/: Bars "any robot, spider, crawler, scraper, script" to collect data without written agreement. https://vast.ai/terms. API answered without a key but terms prohibit. Needs written permission. No fixture saved.
- **RunPod** https://www.runpod.io/pricing: Bars systematic retrieval "to create or compile... a collection, compilation, database". https://www.runpod.io/legal/terms-of-service. Prices are in the HTML; written permission needed.
- **Shadeform** https://api.shadeform.ai/v1/instances/types: "Not systematically retrieve data... to create databases or directories without our written permission". https://shadeform.com/terms-of-service. 257 types from 12 clouds answered without a key; docs expect an API key. Needs permission. hourly_price is in cents.
- **Voltage Park (Lightning AI)** https://voltagepark.com/pricing: Bars "any robot, spider, crawlers, scraper, or other automatic device". https://voltagepark.com/terms-of-service. Merged with Lightning AI.
- **Lightning AI** https://lightning.ai/pricing: Bars using "automated software or other means to access, \"scrape,\" \"crawl\"". https://lightning.ai/legal/terms-and-conditions. Prices in HTML.
- **CloudRift** https://www.cloudrift.ai/pricing: Bars systematic retrieval "to create or compile... a collection, compilation, database". https://www.cloudrift.ai/terms. Permission would give 1 and 3 month term prices.
- **Massed Compute** https://vm.massedcompute.com/pricing: Bars systematic retrieval "to create or compile... a collection, compilation, database". https://massedcompute.com/legal/terms-conditions/. Prices in HTML.
- **Northflank** https://northflank.com/pricing: Bars systematic retrieval "to create or compile... a collection, compilation, database". https://northflank.com/legal/terms. Prices in HTML.
- **Thunder Compute** https://api.thundercompute.com:8443/v1/pricing: Section 28 allows automation via own account; still bars what "scrapes or harvests data". https://www.thundercompute.com/terms-and-conditions. JSON answered without a key.
- **TensorWave** https://tensorwave.com/: Site licence is "solely for your own personal, noncommercial use". https://tensorwave.com/terms. No prices seen; /pricing is 404.

### Key, login or account required

- Google Cloud Billing Catalog API https://cloudbilling.googleapis.com/v1/services : HTTP 403 without a key.
- Hyperstack pricebook API https://infrahub-api.nexgencloud.com/v1/pricebook : HTTP 401 (public pricing page is listed above).
- SF Compute market prices https://sfcompute.com/ : /pricing redirects to sign-in; /api disallowed by robots.
- AWS spot price history: the EC2 API needs credentials; not in the bulk price list.
- Prime Intellect, Lambda, RunPod and similar account APIs were not tried.

### Blocked, gone or no public price (not worked around)

- TensorDock: https://dashboard.tensordock.com/api/v2/hostnodes returns HTTP 410, API shut down (moved to Lightning AI).
- Fluidstack https://www.fluidstack.io/pricing : HTTP 429 on first request.
- Koyeb https://www.koyeb.com/pricing, Vultr https://www.vultr.com/pricing/, Scaleway https://www.scaleway.com/en/pricing/gpu/ : HTTP 403.
- Cudo https://www.cudocompute.com/pricing : "Quote on request".
- Genesis Cloud https://www.genesiscloud.com : TLS error. Alibaba Cloud: host did not resolve.
- Nscale /pricing, io.net /pricing: HTTP 404. IBM, Radiant (ex Ori) pages: no prices found.

## History and backfill
- AWS: versioned price list since 2015 (large files).
- SkyPilot: git history since 2022-07-22 (licence unstated).
- Everything else: history starts at our first collection. Internet Archive copies of pricing pages were not checked.
