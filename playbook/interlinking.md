# Internal linking — rules and process

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


The sitemap tells Google a page exists; internal links tell Google it matters and how pages relate.
The QA script measures this on every build (`state/link-graph.csv`).

## 1. Structure: hub → spoke → cross-links

```
Home ─┬─ /services/ (hub) ── /services/<service>/ ...
      ├─ /roof-types/ (hub) ── /roof-types/<type>/ ...
      ├─ /cost/ (hub) ── /cost/<topic>/ ...
      ├─ /areas/ (hub) ── /areas/<borough>/ ...
      ├─ /guides/ (hub) ── /guides/<topic>/ ...
      └─ /about/ /contact/ /free-estimate/ /faq/ ...
```
- Home links to every hub and to the top money pages.
- Every hub links to ALL of its children (cards or list in the main content, not only the menu).
- Every child links up to its hub (breadcrumb + one contextual link).

## 2. Required link blocks on every content page
1. **Global nav** (server-rendered `<a href>`): hubs + top money pages. Mobile menu = same links.
2. **Breadcrumb**: Home → Hub → Page, with BreadcrumbList schema.
3. **Contextual in-body links** (most valuable): 3–6 links inside paragraphs to closely related built
   pages, where the reader would naturally want them.
4. **Related block** near the end: 3–5 related pages (siblings + cross-family).
5. **Cross-family links**:
   - Guides → the money page they support (at least one, with a descriptive anchor)
   - Money pages → 2–3 supporting guides/cost pages
   - Area pages → the main service pages; service pages → `/areas/` and the most relevant areas
   - Cost pages ↔ the matching service page
6. **Footer**: hubs, key pages, contact, legal. Keep it lean — the footer is not the link strategy.

## 3. Targets (QA enforces or warns)
- Every page reachable from home in ≤ 3 clicks.
- No orphans: every page except home has inbound links.
- Every page ≥ 3 inbound internal links from other pages, at least 1 contextual (inside `<main>`).
- No broken internal links; every internal link uses the trailing-slash URL (no redirect hops).
- No links to sister sites (portfolio.md). External links only to genuinely useful sources.

## 4. Anchor text
- Descriptive and natural: "flat roof replacement costs in Brooklyn", not "click here".
- Vary anchors pointing to the same page; avoid the exact primary keyword on every link.
- One anchor phrase → one target. Never use the same anchor text for two different URLs.

## 5. Process for every new page (link backfill)
Pages are built over many sessions, so links are added in two directions:
1. **Out-links now**: link the new page to its hub and to related pages that are already built.
2. **In-links now (backfill)**: edit the hub (add the card/list entry) and at least 2 related BUILT pages
   to add a contextual link to the new page. Use the registry `links_needed_from` column as the list.
3. **Future in-links**: if a related page is not built yet, leave a note in that page's registry row
   (`notes`: "link to /x/ when built"). Never link to a page that does not exist yet.
4. After the batch, run `npm run qa` and check `state/link-graph.csv` for pages with
   `inbound_total < 3` or `inbound_contextual = 0` and fix them.

## 5b. Automatic backfill with `Link.astro` (tested on the first site)
Copy `playbook/reference/src/components/Link.astro` + `src/lib/registry.ts`. Write internal links as
`<Link to="/cost/roof-repair-cost/">roof repair prices</Link>`: the anchor is rendered only when the target's
registry status is `built`/`reviewed`, otherwise it stays plain text. Nav, footer and hub cards list only
built pages (`builtChildren(parent)`). So a page can mention future pages today, and its links switch on by
themselves when the target is built — no broken links, and backfill cannot be forgotten. Still read the
context sentences in the parent and related pages when a new page goes live.

## 6. What not to do
- Sitewide footer lists of every location or every keyword page.
- Exact-match anchor spam, hidden links, or links in JS-only widgets.
- "Related posts" that are random — relatedness must be real.
- Linking to the same page several times from one paragraph.
