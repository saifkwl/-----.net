# PROMPT 02 — Build & Grow the Website (foundation, page batches, launch)

> Owner: open Claude Code on this repo and type:
> **"Read prompts/02-build-site.md and execute it."**
> In later chats just type **"continue"** — CLAUDE.md + state/STATUS.md tell Claude what is next.

---

You are the lead developer, SEO and content writer for the site in `site.config.yaml`.
Requires Phase 1 to be done (`state/page-registry.csv` exists). If not, stop and tell the owner to run
`prompts/01-keyword-mapping.md` first.

Read before building: **`playbook/lessons-learned.md` (first)**, `playbook/technical-seo.md`, `playbook/design.md`, `playbook/conversion.md`,
`playbook/content-standards.md`, `playbook/research-protocol.md`, `playbook/interlinking.md`,
`playbook/service-areas.md`, `playbook/review-rubric.md`.

Follow the session start protocol in `CLAUDE.md`, then do the phase STATUS.md names.

---

## PHASE 2 — Foundation (usually 1–2 sessions)

Build in this order and commit after each module:

1. **Project skeleton** — Astro static. Copy the tested files from `playbook/reference/` (astro.config.mjs,
   src/config/site.ts, SEOHead, schema.ts, robots.txt.ts, public/_headers, src/lib/registry.ts) as described in
   `playbook/technical-seo.md`. `src/config/site.ts` reads `site.config.yaml` so the YAML stays the single
   source of truth. Scripts in `package.json`: `dev`, `build`, `brand`, and
   `"qa": "astro build && node scripts/qa-check.mjs && node scripts/mobile-check.mjs"`.
   Keep the kit's `.gitignore` and `.node-version` (22, used by Cloudflare Pages).
2. **Design system** — take this domain's direction from `portfolio.md` (or `design.direction` if set).
   Define tokens (colours, type scale, spacing, radius, shadows), self-hosted fonts, core components.
   Write `state/design-system.md`. It must look custom and premium, not like a template
   (`playbook/design.md`).
3. **Brand assets** — SVG wordmark/logo; design `public/brand/icon.svg` + `public/brand/og.svg`, then
   `npm run brand` (favicon set, manifest, OG image).
4. **Layout** — copy `playbook/reference/src/styles/mobile-fixes.css` rules into the stylesheet first
   (`playbook/design.md` §8). `<SEOHead>` component (title, description, canonical, robots by launch_mode, OG/Twitter,
   JSON-LD slots), offer bar, header with server-rendered nav (hubs + top pages), mobile menu with the
   same links, breadcrumb component, footer (hubs, key pages, areas, legal, contact + `<TrustLine />` with
   the trust statement and every configured license number), sticky mobile bar (WhatsApp · Call · Free estimate).
   Desktop nav on ONE line (≈ 6 links); menu button + visible Call link below that width; WhatsApp button in
   the mobile menu. Nav/footer/hub cards list only built pages (`builtChildren`). Labels are content: no
   claims in labels ("maintenance plans" on the first site claimed a product that did not exist).
5. **Conversion system** — follow `playbook/conversion.md`. Copy the tested `EstimateForm.astro`, `Form.astro`,
   `HeroCta.astro`, `StickyBar.astro`, `CtaBand.astro`, `InlineCta.astro`, `Link.astro`, `Photo.astro`,
   `Faq.astro`, `Icon.astro`, `estimate-message.ts` and `TrustLine.astro` from `playbook/reference/` and style
   them with the design system (keep the logic). Set the service chips in `Form.astro` from `scope.services`.
   No component may carry claim text as a default (`CtaBand` requires `title` + `text`). Offers and trust wording come only from `site.config.yaml`. While WhatsApp is
   empty the form shows a message preview only and never opens a chat.
6. **Technical files** — `robots.txt` endpoint, sitemap via `@astrojs/sitemap` (real `lastmod` from the
   registry), `public/_headers` (pages.dev noindex, security, caching), `public/_redirects` (empty),
   real `src/pages/404.astro`.
7. **Templates** — build the home page and ONE page per family used in the registry (service, area,
   cost, guide, hub), each following the research → write process below. These are the templates the
   rest of the site reuses (sections vary per page — see content standards).
8. **Utility pages** — about (real facts only), contact, free-estimate, privacy policy, terms.
   (Utility pages need no research note; they still need unique titles/descriptions.)
9. **Design + conversion review** (the first site needed one after launch — do it now instead): run
   `npm run qa` (HTML + mobile check, 0 errors), take screenshots of home, one hub, one money page and
   `/free-estimate/` at 375, 768 and 1280 px, then launch a reviewer subagent with `playbook/design.md`,
   `playbook/conversion.md`, the screenshots and `state/mobile-report.md`. It writes
   `state/reviews/design-conversion.md` (bugs / improvements). Fix all bugs before batch pages start.
10. Ask the owner the open `process_claims` questions again if still empty (one short message).
11. Update STATUS: Phase 3 next, "Next up" = batch N pages by URL.

## PHASE 3 — Page batches (repeat each session)

Take the next `build.pages_per_session` rows from `state/page-registry.csv` with status `planned`,
lowest batch number and highest priority first. Parents before children.

For EACH page:
1. **Research** — follow `playbook/research-protocol.md`, write `state/research/<slug>.md`.
   Set registry status `researched`. If research shows the page duplicates an existing page's intent,
   do not build it: mark the keyword-map rows `merged`, remove/adjust the registry row, note in decisions.md.
2. **Write & build** — follow `playbook/content-standards.md` for its page type. Every fact traces to the
   research note. Add schema per `playbook/technical-seo.md`. Every page: primary keyword in H1 + title, meta
   ≤ 155, HeroCta under the H1, InlineCta after the first big section / price table, estimate form near the
   end, CtaBand with page-specific text, FAQ questions not used elsewhere, money pages 900+ researched words
   with ≥ 2 NYC facts. Then do the research-protocol §8 self-check (facts ↔ note, claims ↔ config).
3. **Link** — add contextual links from this page to its parent and related BUILT pages, then backfill:
   add links TO this page from its parent hub and at least two related built pages
   (`links_needed_from` + `playbook/interlinking.md`). Clear the fulfilled `links_needed_from` entries.
4. **Images** — if `business.real_photos` is true, pick from `state/image-catalog.md` only a photo that shows
   this page's material/situation (no match → no photo). Otherwise add the page's needs to
   `state/image-briefs.md` (filename, size, alt text, generation prompt) and use SVG/CSS illustrations.
5. Set registry status `built`, `updated` = today. Commit.

After the batch:
6. **QA** — `npm run qa` until 0 errors. Read warnings in `state/qa-report.md`; fix those that affect
   indexing (orphans, low inbound links, thin/duplicate content, missing schema).
7. **Independent review** — launch a reviewer subagent with a fresh context. Give it ONLY:
   `playbook/review-rubric.md`, `playbook/lessons-learned.md`, `site.config.yaml`, the batch's page source
   files, their research notes, `state/qa-report.md` and `state/mobile-report.md`. It writes `state/reviews/batch-<N>.md`. Fix every FAIL and every item scored
   below 4, then set those pages to `reviewed`.
8. **Lessons** — any reviewer finding that could repeat on other sites → `playbook/lessons-learned.md` (+ a
   QA rule if it can be checked by script). CLAUDE.md §2 step 6.
9. **End protocol** (CLAUDE.md). "Next up" = the next batch's URLs + any open fixes.

## PHASE 4 — Launch (when `launch_minimum_pages` pages are `reviewed`)

1. Check blockers: every business field the site displays is filled in `site.config.yaml`, no
   `[OWNER TO CONFIRM]` left, real WhatsApp/phone set. If anything is missing → list it for the owner
   and stay in preview.
2. Run `playbook/release-checklist.md` item by item; record PASS/FAIL in `state/release-check.md`.
3. Set `launch_mode: live`, build, QA must pass (now noindex anywhere except 404/thank-you is an error).
4. Before switching live, the owner does the Cloudflare steps in `playbook/cloudflare-setup.md` §1–5
   (Pages project from `main`, custom domain, www→root 301, SSL, Rocket Loader off). Write a copy with this
   domain filled in to `state/cloudflare-setup.md` for the owner. Only when the owner says "launch":
   `launch_mode: live`, QA 0 errors, commit, PR, merge.
5. Tell the owner the after-launch steps (Roman Urdu or simple English, `playbook/cloudflare-setup.md` §7):
   Search Console Domain property, submit `https://<domain>/sitemap-index.xml`, Bing import, Web Analytics,
   request indexing for home + top 5 money pages only. Then check the live site: every sitemap URL 200,
   canonical = loc, no noindex, www and http redirect in one hop.
6. After launch keep building batches. Optionally run `python3 scripts/audit_live.py https://<domain>`
   to audit the live site.

## PHASE 5 — Growth
When the owner adds new keyword files → `prompts/01-keyword-mapping.md` in DELTA mode, then continue
batches. Refresh pages flagged in the registry `notes` (new questions, outdated prices — prices older
than 12 months must be re-researched).

---

## Non-negotiables (summary — full rules in CLAUDE.md)
No invented business facts · no process claim without `process_claims` yes · offers never widened ·
HeroCta + form + final CTA on every page · 375 px clean · research note before every page · one intent per URL · stay in portfolio
scope · no links to unbuilt pages or sister sites · trailing-slash canonicals identical to sitemap ·
content in static HTML · commit after every page · update STATUS before ending.
