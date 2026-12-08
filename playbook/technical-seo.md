# Technical SEO — Astro + Cloudflare Pages (indexing-safe by default)

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


Tested reference files are in `playbook/reference/` (built and QA-checked with Astro 7.4 and
@astrojs/sitemap 3.7). Copy them into the project and adapt — do not rewrite them from memory.

| Reference file | Copy to | What it does |
|---|---|---|
| `astro.config.mjs` | repo root | domain from site.config.yaml, `trailingSlash: 'always'`, directory build, sitemap with real lastmod from the registry |
| `src/config/site.ts` | `src/config/` | reads `site.config.yaml` (single source of truth), `isLive`, `orPlaceholder()` |
| `src/components/SEOHead.astro` | `src/components/` | title, description, canonical, robots by launch_mode, favicons, OG/Twitter, JSON-LD |
| `src/lib/schema.ts` | `src/lib/` | RoofingContractor, BreadcrumbList, Service, FAQPage, Article builders (real facts only) |
| `src/pages/robots.txt.ts` | `src/pages/` | robots.txt with the sitemap line on the right domain |
| `public/_headers` | `public/` | noindex on *.pages.dev hosts, security headers, long cache for /_astro/ |
| `src/components/EstimateForm.astro` + `src/lib/estimate-message.ts` | same paths | 2-step WhatsApp estimate form (browser-tested): validation, preview when no number, `Sent from` attribution |
| `src/components/TrustLine.astro` | `src/components/` | trust statement (+ license numbers only if `display_license_numbers: true`) — footer of every page |

Install: `npm create astro@latest` (empty, TypeScript strict) → `npm i @astrojs/sitemap yaml` →
`npm i -D sharp` if not present. `package.json` scripts:
```json
"dev": "astro dev", "build": "astro build", "qa": "astro build && node scripts/qa-check.mjs && node scripts/mobile-check.mjs",
"brand": "node scripts/make-brand-assets.mjs"
```
Cloudflare Pages build settings: build command `npm run build`, output directory `dist`, production branch `main`.

## 1. URLs and canonicals
- `trailingSlash: 'always'` + `build.format: 'directory'` → every page is `/path/` and Cloudflare Pages
  serves `/path/index.html`, redirecting `/path` → `/path/`.
- Canonical = `https://<domain>` + pathname with trailing slash. Identical to the sitemap `<loc>` and `og:url`.
- Every internal link is written with the trailing slash (`/services/flat-roof-replacement/`) — no redirect hops.
- Never `www`, never `http`, never query strings in internal links.
- `www` → root redirect is done in Cloudflare (owner step), not in code.

## 2. Indexing controls
- `launch_mode: preview` → SEOHead outputs `noindex, follow` on every page. robots.txt still ALLOWS
  crawling (a blocked page can't show its noindex). `live` → `index, follow, max-snippet:-1, ...`.
- 404 and thank-you pages are always noindex and never in the sitemap.
- `public/_headers` sends `X-Robots-Tag: noindex` on `*.pages.dev` and preview hosts so the duplicate
  Cloudflare copy of the site is never indexed (only the custom domain is).
- `src/pages/404.astro` must exist → `dist/404.html`. Without it Cloudflare Pages treats the project as a
  single-page app and serves the homepage with status 200 for every unknown URL (soft 404s).

## 3. Sitemap and robots
- `@astrojs/sitemap` writes `sitemap-index.xml` + `sitemap-0.xml` with every built page, excluding
  404/thank-you. `lastmod` comes from the registry `updated` column — set it to the real date whenever a
  page's content meaningfully changes.
- `robots.txt`: `User-agent: * / Allow: /` + `Sitemap: https://<domain>/sitemap-index.xml`. Nothing else
  unless there is a real reason. Never `Disallow: /`.
- The owner submits `https://<domain>/sitemap-index.xml` in Search Console at launch.

## 4. Head block (per page — SEOHead)
Unique `<title>` (≤ 60) and meta description (≤ 155), canonical, robots, `<html lang="en-US">`, viewport,
favicons, OG/Twitter tags with an absolute og:image, JSON-LD. One `<h1>` in the page body.

## 5. Structured data (schema.ts) — truthful and matching visible content
| Page | Schema |
|---|---|
| All pages | `RoofingContractor` (site-wide entity, `@id` = `https://<domain>/#business`) |
| All except home | `BreadcrumbList` matching the visible breadcrumb |
| Service pages | `Service` with `provider` → business `@id` |
| Pages with a visible FAQ | `FAQPage` with exactly the visible questions/answers |
| Guides, cost pages | `Article` with real `datePublished` / `dateModified` |
Never add `AggregateRating`/`Review` unless real reviews are on the page; never add a phone, address or
opening hours that are not in `site.config.yaml`. (FAQ rich results are limited by Google these days;
FAQPage is still useful for machine understanding — keep it honest.)

## 6. Rendering & performance
- Pure static HTML. All content, nav, breadcrumbs and links in the HTML source (no client-only rendering).
- Only the estimate form is a JS island (`client:visible` or a small inline script).
- `astro:assets` for images (AVIF/WebP, width/height, lazy below the fold, hero eager + `fetchpriority="high"`).
- Self-hosted fonts via @fontsource with `font-display: swap`; preload the heading font.
- Long cache for `/_astro/*` via `_headers`; HTML stays revalidated (Cloudflare default).

## 7. Brand assets
Design `public/brand/icon.svg` (square mark, readable at 16 px) and `public/brand/og.svg` (1200×630),
then run `npm run brand` → favicon.svg, favicon.ico (16/32/48), favicon-48x48.png, favicon-96x96.png,
apple-touch-icon.png, icon-192.png, icon-512.png, site.webmanifest, og-default.png. Google shows
favicons that are square and a multiple of 48 px — the 48/96 PNGs cover that.

## 8. Redirects
- Slugs are permanent. If one must change: add `/old/ /new/ 301` to `public/_redirects`, update every
  internal link, update the registry `url` and the keyword map `target_url`, note it in decisions.md.

## 9. Automated QA — `npm run qa`
`scripts/qa-check.mjs` checks the built `dist/` and writes `state/qa-report.md` + `state/link-graph.csv`;
`scripts/mobile-check.mjs` opens every page at 375 px in Chromium and writes `state/mobile-report.md` (kit v2).
Errors (must be 0 before commit): missing/duplicate titles and descriptions, H1 count, canonical
mismatch, noindex in live mode, broken internal links, orphans, unreachable pages, sitemap ↔ page
mismatch, robots.txt problems, missing 404, missing pages.dev noindex header, invalid JSON-LD, images
without alt, forbidden terms, links to sister sites, near-duplicate pages (≥ 60% shared text), pages with
< 30% unique content, registry says built but page missing, a page targeting an area whose license number
is not marked (`gated-area`), a license number missing from any page while `display_license_numbers` is
true (`license-display`), financing offers (`banned-claim`).
Warnings (fix when they affect indexing): title/description length, < 3 inbound links, no contextual
inbound link, click depth > 3, thin content (< 300 words), 40–60% overlap, missing schema/OG/favicon,
links without trailing slash, placeholders in preview mode, registry out of date, pages with no WhatsApp/
phone/form (`no-conversion-path`), fake urgency or superlatives.

After launch, `python3 scripts/audit_live.py https://<domain>` crawls the LIVE site (status codes,
redirects, canonicals, sitemap coverage, inbound links) — needs `pip install requests beautifulsoup4 lxml`.
