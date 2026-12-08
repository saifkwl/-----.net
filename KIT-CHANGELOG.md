# KIT CHANGELOG

When the kit changes, copy these files to EVERY site repo (they are identical everywhere):
`CLAUDE.md`, `START-HERE.md`, `portfolio.md`, `KIT-CHANGELOG.md`, `.node-version`, `prompts/`, `playbook/`,
`scripts/`, `keywords/cluster_rules.roofing.json`, `keywords/areas.csv`.
Never copy `site.config.yaml` values or `state/` between sites (only add NEW config fields).



## v3-ar — 2026-12-08 (Arabic / RTL / Kuwait AC fork — فني-تكييف-الكويت.net)
Fork of the NYC roofing kit v2.7 for Arabic AC-repair sites in Kuwait. Copy only to Arabic/Kuwait repos.
- New `playbook/arabic-kuwait.md` (RTL/IDN, Arabic writing, Arabic claim patterns, Kuwait sources, 1-step form); `playbook/service-areas.md` rewritten for Kuwait governorates; override notes at the top of the other playbook files.
- `keywords/areas.csv` = Kuwait gazetteer (118 areas + far places); `scripts/map_keywords.py` (Arabic normalisation, commercial-intent page plan); `scripts/make-images.py` (stock → edited photos, collages, OG with Arabic text).
- `scripts/qa-check.mjs`: punycode domain, Unicode word count + Arabic shingles, Arabic claim/offer/banned/forbidden rules, Kuwait-place check, Arabic FAQ + keyword-H1 normalisation, license gate removed.
- `scripts/mobile-check.mjs`: RTL left overflow, 1-step form flow, `phone-reversed` (bidi).
- Components: RTL `Page.astro` layout, 1-step `EstimateForm`, `StockImage` with overlay chip, `PriceTable`, `Related`, `Updated`.
- lessons-learned §F (F1–F10).

## v2.7 — 2026-12-07 (metalroofing.nyc mobile readability review)
- lessons-learned C13.
- `scripts/qa-check.mjs`: new warning `long-paragraph` (<p> over 70 words in main).

## v2.6 — 2026-12-07 (metalroofing.nyc pre-launch design review)
- lessons-learned C12 (icon default size, dark-section cards, table notes outside scroll, header CTA gap, 1024 px screenshots).
- `playbook/reference/src/components/Icon.astro`: `class="icon"` (add `.icon{width:1.1em;height:1.1em;flex:none}` to the site CSS).

## v2.5 — 2026-12-07 (metalroofing.nyc batch 4 review)
- lessons-learned A12: county licensing lines on area pages must not sit next to the trust statement.

## v2.4 — 2026-12-07 (metalroofing.nyc batch-1 claims upgrade review)
- lessons-learned A11: confirmed claims — vary wording, no guarantees, update research notes.

## v2.3 — 2026-12-07 (metalroofing.nyc batch 2 review)
- `playbook/reference/src/components/CtaBand.astro`: discount line only when `formOnPage` is false (offer shown 3× otherwise).
- lessons-learned C11.

## v2.2 — 2026-12-07 (metalroofing.nyc batch 1 review)
- `playbook/reference/src/components/EstimateForm.astro`: removed "No obligation" (unconfirmed no-pressure claim).
- lessons-learned A9 (no-pressure wording), A10 (estimate contents / widened estimate), D11 (YAML quotes in config).

## v2.1 — 2026-12-07 (from metalroofing.nyc Phase 1)
- `scripts/filter_keywords.py`: a keyword whose ONLY place match is the state word "ny"/"new york" plus another
  unknown word ("metal roofing batavia ny", "eastern states metal roofing clymer ny") is now `review-geo`, not
  `in-area`. On metalroofing.nyc ~240 upstate/other-state keywords had passed as NYC.
- `playbook/lessons-learned.md` D9 + D10 added (state-word false locals; national product/DIY exports).
- Copy `scripts/filter_keywords.py`, `playbook/lessons-learned.md` and this file to every repo.

## v2 — 2026-12-07 (lessons from roofinspection.nyc, the first live site)

Built from 5 independent review batches + 1 design/conversion review of the first site (30 pages, live
2026-12-06). Full list with the rule for each mistake: `playbook/lessons-learned.md`.

### Business facts and scope (site.config.yaml)
- Owner's confirmed facts pre-filled: phone/WhatsApp +1 929-412-6597, email, Open 24/7, all nearby licenses
  "held" (numbers hidden), "Licensed & insured. Proof of license and insurance provided on request.", 9 years,
  "20-year material warranty on new roofs", offer bar (Free written estimate · Free roof inspection · New clients
  save 10% · Licensed & insured · 9 years · warranty), brand = domain.
- `scope.scope_mode: independent` by default: the site is a stand-alone business site, sister-site topics are
  allowed with unique content. Still no links to sister sites, no copied text, own design.
- `scope.services` = owner's service list; NEW `scope.services_not_offered` (drone, infrared/thermal, mobile home).
- NEW `process_claims` (12 yes/no owner questions). Only "yes" claims may appear on the site.
- NEW `site.core_topic`, `business.partner_teams`, `lead_capture.whatsapp_greeting`; `launch_minimum_pages: 30`.

### Truth rules (biggest cause of failed pages)
- Process claims (photos, fine/watch/fix, estimate contents, repair-first, same-day, permits, clean-up …) need
  the owner's yes — CLAUDE.md, conversion.md, content-standards.md, review-rubric.md (auto-FAIL), QA error.
- `conversion.md` no longer suggests "we explain your options / repair-or-replace honesty / photos-first quote /
  clean-up / permits" as copy — those phrases caused the invented claims.
- Offers are never widened ("free inspection" ≠ "every inspection type free"); components carry no default
  claim text (`CtaBand` requires title + text); labels count as content.

### Conversion + design (9 mobile bugs on the first site)
- HeroCta (WhatsApp + Call) under the H1 on EVERY page; estimate form near the end of EVERY content page
  (hubs, guides, cost, FAQ too); sticky bar "Free estimate" jumps to `#estimate`; Call first on urgent pages.
- `playbook/design.md` §8 mobile rules + `playbook/reference/src/styles/mobile-fixes.css` (footer overflow,
  hero photo above CTA, 44 px tap targets, form step 2 off-screen, tables, nav wrap, decoration overflow).
- Design + conversion review moved INTO Phase 2 (before batches), not after launch.
- New tested reference components: HeroCta, StickyBar, CtaBand, InlineCta, Form, Link (+ registry.ts:
  links switch on automatically when a page is built), Photo, Faq, Icon, updated EstimateForm (area dropdown,
  preselect, step-2 scroll + focus), site.ts helpers (phone display, tel/wa links, claimOk).

### QA (scripts)
- `qa-check.mjs` new errors: `unconfirmed-claim`, `service-not-offered`, `no-form`, `no-hero-cta`,
  `keyword-h1`, `desc-length` (> 155), `thin-money-page` (< 700 words); new warnings: `duplicate-faq`
  (error on 3+ pages), `no-nyc-content`, `thin-money-page` (< 900). `no-conversion-path` is now an error.
  Tested on the live first site: it found 5 errors the old QA and the reviewer had missed.
- NEW `mobile-check.mjs`: opens every page at 375 × 812 in Chromium — overflow, CTA below the first screen,
  missing sticky bar, form step-2 flow (errors); tap targets < 44 px, console errors (warnings).
  `npm run qa` = `astro build && node scripts/qa-check.mjs && node scripts/mobile-check.mjs`.
- `normalize_keywords.py`: reads EVERY xlsx sheet (was: first only), header typos ("Serach Volume",
  "Search vol"), fuzzy volume column, drops "#NAME?" / formula rows and leading dots.
- `filter_keywords.py`: place names that exist in many states (Long Beach, Summit, Freeport, Chelsea …)
  without NY/NJ/CT context → review-geo; generic words (checking, final, spring …) are not places.

### Process
- Prompt 01: owner intake questions first (not-offered services, process claims, response time); SEED mode
  when there is no keyword file yet (keywords can be added later with DELTA mode); independent scope step;
  one owner page per FAQ question; hubs only with ≥ 2 children; launch set = core topic first.
- Prompt 02: copy reference components + mobile CSS on day one; per-page checklist; reviewer also gets
  lessons-learned + config + mobile report; Cloudflare steps in `playbook/cloudflare-setup.md`; `.node-version` 22.
- CLAUDE.md: auto-merge own PR when QA = 0 (owner rule), never merge another chat's PR; new end step
  "lessons → kit"; independent scope rule; process-claims rule; mobile rule.

## v1 — 2026-12-03
Initial kit (prompts, playbook, state handoff files, scripts).
