# Jarvis Labs terms of service

- **Verdict: silent** on automated collection of public pages and on republishing prices. Silence is not a licence.
- **Text is at:** https://jarvislabs.ai/termsandservice/page.md (titled "Terms of Services")
- **Retrieved:** 2026-12-28 (server Last-Modified: 2026-12-28 22:00 GMT)
- **Plain HTTP GET:** yes. 200, `text/markdown`, 38,568 bytes, no login.
- **Why the monitor saw only a banner:** the HTML at `/termsandservice` holds navigation, banner and footer. The browser then fetches the markdown file by JavaScript. The monitor should use the `.md` URL.
- **robots.txt:** disallows only `/settings/*` and `/dashboard/*` (plus a malformed line for `accounts.jarvislabs.ai`). The terms and pricing pages are allowed.
- **Pricing page:** https://jarvislabs.ai/pricing returned 200 to a plain GET.

## Relevant clauses

No clause mentions scraping, crawling, robots, automated access, data extraction or republication.

- Acceptance: "By visiting, accessing or using Jarvislabs.ai, you accept" the agreement.
- Acceptable Use: "resell or sublicense the Services or access credentials"; no use that would "harm or impair" the Services. "Services" are defined as cloud resources accessed through authorized accounts.
- Ownership: Jarvislabs owns "the Services and any related software"; "Your rights to use the Services are limited to those expressly granted". No clause addresses website content or prices.
- Confidential Information: includes "all user visible aspects of the Services", but excludes information that "is or becomes generally available to the public". Our reading: publicly posted prices fall under the exclusion. Prices seen only inside an account might not.

## Limits

This covers the terms document only, not the Sanctioned Country Policy or applicable law (the terms choose the law of India). It is not legal advice.
