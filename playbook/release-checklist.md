# Release checklist (Phase 4) — record PASS / FAIL / N/A in `state/release-check.md`

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


Items marked (B) block launch.

## Content & truth
- (B) Business name, phone/WhatsApp, email, hours and service areas are real and confirmed in config
- (B) No `[OWNER TO CONFIRM]`, "lorem", "TODO" anywhere in `dist/`
- (B) No invented license, insurance details, reviews, ratings, awards, years or response-time promises
- (B) No `forbidden_terms`; no services or areas outside config/portfolio scope
- (B) Illustrations not presented as real projects or staff
- Prices show "researched <Month YYYY>" and are less than 12 months old

## Architecture
- (B) Every page in `dist/` is in `state/page-registry.csv` (status built/reviewed)
- (B) No orphans; every page ≤ 3 clicks from home (`state/link-graph.csv`)
- (B) `launch_minimum_pages` pages have status `reviewed`
- Each family has a hub that links to all children; breadcrumbs on every page except home
- Every page ≥ 3 inbound internal links, ≥ 1 contextual

## Technical SEO
- (B) `npm run qa` → 0 errors with `launch_mode: live`
- (B) Unique title + meta description per page; one H1 per page
- (B) Canonical on every page = absolute https URL on the production domain with trailing slash,
  identical to the sitemap `<loc>`
- (B) Sitemap lists only 200, canonical, indexable pages; `robots.txt` allows crawling and lists the sitemap
- (B) No `noindex` anywhere except 404 / thank-you pages
- (B) `public/_headers` sets `X-Robots-Tag: noindex` for `*.pages.dev` hosts
- (B) `404.html` exists (without it Cloudflare Pages serves the homepage for unknown URLs)
- Structured data parses; RoofingContractor/Service/BreadcrumbList/FAQPage truthful
- Favicon set (SVG + 48/96/192/512 PNG + apple-touch-icon + favicon.ico) and OG image present
- Content, nav and links present in the static HTML (view-source shows them)

## UX, performance, accessibility
- (B) `node scripts/mobile-check.mjs`: 0 errors (no overflow at 375 px, CTA in first screen, sticky bar, form step 2 opens in view)
- (B) Screenshots of home, one hub, one money page, /free-estimate/ at 375 / 768 / 1280 px looked at; design review bugs fixed
- Images sized and compressed; no layout shift from fonts/images
- Contrast, focus states, labels, keyboard navigation
- Lighthouse (if available in the session): Performance ≥ 90, SEO 100, Accessibility ≥ 95, Best Practices ≥ 95

## Licensing & offers
- (B) If `display_license_numbers: true`: every number appears in the footer of every page (QA `license-display`).
  If `false`: the owner's decision is recorded in `state/decisions.md` (QA keeps a `license-not-displayed` warning)
- (B) No page targets an area whose license is not marked held (QA `gated-area`)
- (B) Offers (free estimate, free inspection, new-client discount + fine print) worded exactly as config, everywhere
- (B) No financing offers, fake urgency or unprovable superlatives (QA `banned-claim`)
- (B) No unconfirmed process claims or response-time promises (QA `unconfirmed-claim` = 0); no service from `services_not_offered` (QA `service-not-offered` = 0)
- (B) Offers worded exactly as config, never widened

## Lead capture
- (B) Form validation + summary work; WhatsApp link encodes the message correctly (inspect the URL —
  do not send a real test message unless the owner asks)
- (B) Real WhatsApp/phone configured
- WhatsApp message ends with `Sent from: <domain><path>` (lead source per site/page)
- (B) Every content page has HeroCta + estimate form + final CTA (QA `no-hero-cta`, `no-form`, `no-conversion-path` = 0)

## Owner launch steps (Claude lists these; owner does them)
1. Merge the PR → Cloudflare Pages deploys `main`
2. Custom domain attached; `www` → root 301 redirect; HTTPS active (steps: `playbook/cloudflare-setup.md`)
3. Google Search Console: add Domain property, submit `https://<domain>/sitemap-index.xml`
4. Bing Webmaster Tools: import from Search Console
5. Cloudflare: turn on Web Analytics (and Crawler Hints, which notifies search engines via IndexNow)
6. URL Inspection → Request indexing for home + top 5 money pages only
7. Expect gradual indexing over days to weeks; keep publishing batches
