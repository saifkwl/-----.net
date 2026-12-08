# Lessons learned — what went wrong on the first live site, and the rule that prevents it

Source: the first portfolio site built with this kit (Dec 2026, 30 pages, 5 review batches + 1 design review).
Every row was a real failure found by the independent reviewer or the design review. Read this file at the start
of Phase 2 and before every batch. If a new mistake repeats twice, add a row here AND a QA rule (CLAUDE.md §2 step 6).

## A. Truth / claims (most failed pages were here)

| # | What happened | How often | Rule now (where enforced) |
|---|---|---|---|
| A1 | Plausible **process claims** written without the owner's yes: "we take photos of every problem", "each finding graded fine / watch / fix", "replacement only when the roof is past repair", "you don't need to be home", "no same-day pressure", "work agreed in writing before it starts", "the estimate lists work, materials and permits" | 6 pages FAIL in batch 1, back in batches 2–5 | Only claims whose `process_claims.<key>` is `"yes"` in `site.config.yaml` may appear. Ask the owner the questions in Phase 0/2. (QA `unconfirmed-claim`, rubric auto-FAIL) |
| A2 | **Offer stretched**: "every inspection type is free" when the owner had only said "free roof inspection" | batches 1–2 | Write an offer exactly as config words it. If the scope of an offer is unclear, ask; never widen it. (rubric auto-FAIL) |
| A3 | A **component default** (`CtaBand` text "We inspect your roof for free…") put the same unconfirmed claim on every page that forgot to pass its own text | 4 pages at once | Components never carry claim text as a default. `CtaBand` needs `title` + `text`. Labels/nav text (`labels.ts`) count as content: "Roof maintenance plans" claimed a product that does not exist |
| A4 | **Services not offered** were planned or built (drone + infrared inspections, mobile-home roofs), then removed with a 301 | Phase 1–3 | Ask "what do you NOT do?" before mapping. List it in `scope.services_not_offered`; keywords for it are excluded. (QA `service-not-offered`) |
| A5 | **Facts not in the research note** (a mechanism, a "most NYC buildings…" statistic, "rust spreads from the fastener") | 3–8 fixes in every batch | Before marking a page built, check each sentence with a fact against the note; add the source or delete the sentence (research-protocol §8) |
| A6 | **Absolute statements** that are only usually true ("checking for leaks is done by eye", "roof replacements must meet…") | several | Use "generally", "usually", "in most cases" unless the source says always |
| A7 | **Response time / timing** implied ("we tell you when to expect it", "this week") | batch 1 | No time promise unless `lead_capture.response_time` is set. (QA `unconfirmed-claim`) |
| A9 | Kit default **"No obligation"** in the form micro-line and "we install both, so no reason to push either" read as the unconfirmed `no_pressure` claim (metalroofing.nyc batch 1) | Removed from reference `EstimateForm.astro`; neutral wording only ("We install both X and Y") |
| A10 | "One free estimate can price both" / quick answers listing what the estimate covers = offer widened + `written_estimate_contents` | Say "ask for a free written estimate"; never describe what it contains or covers |
| A11 | After the owner confirmed process claims, the same claim sentences were pasted word for word on 5 pages, "same-day" appeared 4× on one page and once as a promise ("same day when you need it"), and the research notes still said "NOT <claim>" (metalroofing.nyc batch-1 upgrade review) | Add a confirmed claim once or twice per page, in the config meaning but varied wording; "same-day" = "available", never a guarantee; update the page's research-note Claims line in the same commit |
| A12 | Area pages said "<County> requires home improvement contractors to be licensed." followed by the trust statement — reads as "we hold the county license" (metalroofing.nyc batch-4 review) | State the county rule as advice to the reader ("ask any contractor for proof of license and insurance"); keep the trust statement away from county licensing lines |
| A8 | "Repair or replace … ourselves" while some areas use partner teams | batch 5 | Say what config says; when the owner uses partner teams, never say "only our own crew" |

## B. SEO / content

| # | What happened | Rule now |
|---|---|---|
| B1 | Registry primary keyword missing from the **H1** (3 pages) | Primary keyword in H1 and title (QA `keyword-h1` = error) |
| B2 | **Meta descriptions** 156–159 chars (5 pages) | ≤ 155 (QA `desc-length` = error) |
| B3 | **Thin money pages** (~600 words); the 8 batch-2 pages had to be deepened to 900+ later | Money pages 900+ words of researched content on the first write (QA `thin-money-page`: < 700 error, < 900 warning) |
| B4 | Pages with **no NYC-specific content** (shingle, metal, certification) | Every research note has an "NYC specifics" section with ≥ 2 sourced local facts (QA `no-nyc-content`) |
| B5 | The **same FAQ** ("how often should a roof be inspected?") on 9 pages; benefits page repeated the cost page's "is it worth it?" argument | Each question has ONE owner page (registry `questions`). Other pages ask a different question (QA `duplicate-faq`) |
| B6 | A **hub built before its children** would have been thin and linked to nothing | Hubs come in the same batch as (or after) ≥ 2 of their children |
| B7 | **Photo did not match the topic**: tile/slate page showed an asphalt roof; alt text said "new coping" on old coping | `state/image-catalog.md` records material + what is visible for every photo. No matching photo → no photo |

## C. Conversion / design (one design review found 9 bugs + 17 improvements)

| # | What happened | Rule now (where) |
|---|---|---|
| C1 | Hubs, guides and the cost hub had **no estimate form** | Form near the end of EVERY content page (QA `no-form`) |
| C2 | No WhatsApp/Call button **in the first screen** on most pages (only the sticky bar) | `HeroCta` under the H1/quick answer on every page; Call first on urgent pages (QA `no-hero-cta`, mobile-check `cta-below-fold`) |
| C3 | On mobile the **hero photo pushed the CTA** below the fold | Mobile order: H1 → answer → CTA → trust → photo; photo max 220 px high (`mobile-fixes.css` §2) |
| C4 | Form **"Next" opened step 2 off-screen** | Tested `EstimateForm.astro` scrolls + focuses (mobile-check `form-flow`) |
| C5 | **Footer 48 px wider than the phone** (grid `1fr` + long email) | `minmax(0, 1fr)` everywhere, `overflow-wrap: anywhere` (mobile-check `overflow`) |
| C6 | **Tap targets** 30–38 px (chips, footer and contact links) | ≥ 44 px (`mobile-fixes.css` §3, mobile-check `tap-target`) |
| C7 | Sticky "Free estimate" sent people to another page although the form was on the page | Link to `#estimate` (`StickyBar.astro`) |
| C8 | Desktop nav wrapped to two lines; tables overflowed; decorative arcs overflowed; very long pages on mobile | `mobile-fixes.css` §6–9 |
| C9 | The same offers repeated 3 times in the hero (offer bar + chips + form badges) | Offers once in the offer bar, once in the form; not a third time in the hero |
| C11 | End-of-page view showed each offer 3× (form badge + form fine print + CtaBand discount line; FormSection label "Free written estimate") — metalroofing.nyc batch 2 review | Reference `CtaBand.astro` shows the discount line only when the page has no form; keep section labels neutral |
| C10 | Footer logo text had too little contrast on the dark footer | Check contrast of every logo/brand variant on its background (≥ 4.5:1) |
| C12 | Pre-launch screenshots (metalroofing.nyc): an `<Icon>` inside a card grew to 300 px (global `svg{max-width:100%}`, no default size); white cards inside a dark section inherited white headings (white on white) and copper links failed contrast on dark; wide calculator tables hid the dated "not a quote" caption off-screen on phones; header CTA hidden between the nav breakpoint and the sticky-bar breakpoint | Icon has a default `.icon` size (1.1em); style `.section--dark .card` text dark and dark-section links light; put table source notes in a `.table-note` paragraph outside the scroll area + swipe hint; keep the header CTA visible until the sticky bar appears; always screenshot home/hub/money/contact at 375/768/1024/1280 before launch |
| C13 | Owner on a real Android phone: "not easy to read". Measured: stacked tables 200–310 px per row (UPPERCASE label line above every value), hero buttons under the sticky bar on 29/34 pages at 360×740 (QA viewport too tall), 133 paragraphs of 9+ lines, 2,059 px footer, a 3-group step 1 in the form, and trust facts hidden by the offer bar on phones (metalroofing.nyc) | Stacked tables: inline "Label: value" + bold row title + muted notes; compact hero at ≤600 px (H1 ≤2rem, lead 1.06rem, full-width buttons, date after buttons); paragraphs ≤70 words (QA `long-paragraph`); footer links wrap inline on phones; form step 1 = service + property + area only; show trust items under the hero buttons on phones; check first screen at 360×740 |

## D. Keyword pipeline

| # | What happened | Rule now |
|---|---|---|
| D1 | `normalize_keywords.py` read only the **first sheet** of an xlsx (owner files have one sheet per topic) | Reads every sheet (kit v2) |
| D2 | Header typos ("Serach Volume", "Search vol") → volumes lost | Typos + fuzzy "vol" header match (kit v2) |
| D3 | Keyword Planner exports are **UTF-16** with 2 title rows | Handled; check the "Evidence & limitations" counts per file/sheet |
| D4 | Place names that exist in many states (Summit, Freeport, Oceanside, Long Beach, Glendale, Williamsburg, Elmhurst, Richmond Hill, Lawrence, Huntington, Chelsea …) were read as local | Without a state/borough in the keyword → out-of-market (national volume) |
| D5 | Generic words read as places ("checking", "final", "spring", "yearly", "selling", "surveys") | Keep a stop-list of generic words in the mapping script |
| D6 | Competitor/brand names in keywords (CertaRoof, Keller, NRCIA …) | → `competitor-brand`, excluded |
| D7 | Florida/insurer programs (Citizens, FORTIFIED, wind-mitigation) and engineer/forensic intents | Excluded as not offered / not local |
| D8 | Excel errors ("#NAME?") and leading dots in keywords | Dropped / cleaned by the normalizer (kit v2) |
| D9 | "<upstate town> ny" keywords (Batavia, Clymer, Penn Yan …) matched only the state word "ny" and were flagged in-area (~240 rows on metalroofing.nyc) | `filter_keywords.py` (kit v2.1): state word alone + another unknown word → `review-geo`; Claude excludes as out-of-market unless it is an NYC-area place |
| D11 | Owner quote added inside a YAML list item (`item (owner: "…")`) broke the config parser → Astro build failed | Put owner notes in `# comments`, never `: "` inside a plain YAML value |
| D10 | Owner exports can be mostly **national product/DIY demand** (sheets, screws, suppliers, sheds, barns, calculators) | Exclude shopping/DIY intents with a reason; plan pages only for contractor intents (hire, cost, compare, decide, diagnose). Keep the mapping as a re-runnable script (`scripts/map_keywords.py` on metalroofing.nyc) |

## E. Process / git

| # | What happened | Rule now |
|---|---|---|
| E1 | A PR from **another chat** (different design) was merged by mistake, then fully reverted | Merge only the PR of your own branch; before merging check no other open PR touches the same files (CLAUDE.md §2) |
| E2 | Review lessons stayed in one repo's `state/` and never reached the kit | Session end step: lesson → `playbook/lessons-learned.md` + QA rule, and tell the owner to copy the kit to the other repos |
| E3 | Owner rule "Claude merges its own PR when QA = 0 errors" was added mid-project | Built into CLAUDE.md §2 from the start |
| E4 | Cloudflare setup, `.node-version` and the www→root redirect had to be worked out during launch | `playbook/cloudflare-setup.md` + `.node-version` (22) in the kit |

## F. Arabic / RTL / Kuwait (kit v3-ar, 2026-12-08 — found while adapting the kit, before the first Arabic page)

| # | Problem in the NYC kit | Rule now (where) |
|---|---|---|
| F1 | QA counted words with `[A-Za-z0-9]` → every Arabic page = 0 words; thin/duplicate/unique checks were blind | Unicode word count (`\p{L}\p{N}`) and Arabic-aware shingles in `scripts/qa-check.mjs` |
| F2 | Primary keyword ↔ H1 check compared raw strings → فني/فنى, صيانة/صيانه, أ/ا would fail or pass wrongly | Arabic normalisation (alef forms, ى/ي, ة/ه, harakat, tatweel, Arabic digits) before matching (QA `keyword-h1`) |
| F3 | Claim/urgency/superlative rules were English regexes only | Arabic patterns added (`playbook/arabic-kuwait.md` §3, QA `unconfirmed-claim`, `unconfirmed-offer`, `banned-claim`) |
| F4 | Mobile overflow check looked only at elements sticking out on the RIGHT | RTL: offenders are on the LEFT (`b.left < 0`) — mobile-check checks both sides |
| F5 | IDN domain: canonical/sitemap/robots in Unicode vs punycode would mismatch | One form everywhere: punycode `site.domain_ascii`; Unicode only for display |
| F6 | Owner wanted a 1-step form; kit form was 2-step with a phone field | `EstimateForm` = 1 step, no phone field (WhatsApp shows the number); mobile-check `form-flow` tests 1 step |
| F7 | Owner's photos were 240 px Adobe Stock previews (comp licence only) | Use small/collaged, text in HTML, never as "our job"; license before launch (STATUS blocker) |
| F8 | Competitor list contained a domain almost identical to ours (فني-تكييف-الكويت.com) | Never reuse its wording/structure/images; research notes record "how this page differs" |
| F9 | Phone "9808 2881" with a normal space showed as "2881 9808" inside Arabic sentences (two LTR digit groups + neutral space in an RTL paragraph) | Phone numbers use a no-break space (U+00A0, bidi class CS → one number) or `<bdi dir="ltr">`; `phoneLocal` in site.ts uses U+00A0; mobile-check `phone-reversed` |
| F10 | Arabic number ranges ("5–10 د.ك") display right-to-left (10–5 visually) — that is correct for Arabic readers; do NOT force them LTR | Only phone numbers are isolated; ranges stay in the Arabic flow |
| F11 | Review batch 1–2: softened claims ("يصلح بعد موافقتك", "والقرار لك", "يخبرك بأي قطعة بدأت تضعف") imply price-before-work / no-pressure / findings grading; "المكثف" used for both capacitor and condenser; Kigali described as an R-22 rule | QA patterns added (price_before_work, no_pressure); terms: المكثف (الكبستور) = capacitor, الكويل الخارجي (الكوندنسر) = condenser; Kigali = HFC phase-down |
| F12 | Review batch 3A: a stock photo of gauges over a car engine bay was used as hero on a home-AC area page (car AC = not offered); place name put in stock-image alt text | Look at every stock image before use; alt describes what the image shows, never a place; tag off-scope images in image-catalog as "do not use" |
