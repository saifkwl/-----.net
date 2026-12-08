# Content standards — SEO, AEO, GEO, E-E-A-T

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


Write for a New York homeowner or property manager who wants a clear answer and a trustworthy
contractor. Search engines and AI answer engines reward the same thing: direct answers, specific facts,
clear structure and a business that is obviously real.

## 1. Writing rules
- US English, plain words, short paragraphs (2–4 sentences), reading level around grade 8.
- Start with the answer. No warm-up intros ("When it comes to...", "In today's world...").
- Banned filler: "look no further", "delve", "in today's fast-paced world", "unlock", "elevate",
  "navigate the complexities", "rest assured", "top-notch", "one-stop shop".
- Specific beats generic: numbers, NYC places, building types, materials, timeframes, with sources.
- Length follows intent, but money pages (service, cost, area, comparison) need 900–1,600 words of
  researched content on the FIRST write (QA: < 700 error, < 900 warning). On the first site 8 pages had to be
  deepened later. Never pad: add researched NYC sections, tables and decision help instead.
- Hedge where the source hedges: "generally", "usually", "in most cases". No absolute statements that are
  only usually true (lesson A6).
- Every page has a clear next step (WhatsApp estimate form / WhatsApp / call) using the offers in config
  (free estimate, free inspection, new-client discount) — see `playbook/conversion.md`.

## 2. On-page SEO (each page)
- Title ≤ 60 chars: primary keyword near the start + differentiator + brand if it fits. Unique.
- Meta description ≤ 155 chars (QA error above 155): answers the need, includes one page-specific detail,
  soft CTA. Unique. Promise only what the page contains (a meta that mentions "areas" needs an areas section).
- One H1 containing the registry primary keyword (QA `keyword-h1` = error; failed 3 times on the first site).
  The title also contains it.
- Primary keyword in the first 100 words and in at least one H2 — naturally. Secondaries where they fit.
  No stuffing; no repeating the exact phrase more than the meaning requires.
- URL = the registry URL. Breadcrumb visible on all pages except home.
- Images: descriptive filename, alt text describing the image (not a keyword list), width/height set.

## 3. AEO — answer engine optimisation (featured snippets, AI overviews, voice)
- Question-form H2s that match real queries from the keyword map ("How much does a roof replacement
  cost in NYC?").
- Directly under each question H2: a 40–60 word self-contained answer paragraph. Then the detail.
- Use lists for steps, tables for comparisons/prices, short definitions for terms ("A parapet is ...").
- A "Key facts" or "Quick answer" box near the top of money and guide pages.
- FAQ section (4–8 questions from research, not invented). Each answer stands alone and contains this
  page's specifics. FAQPage schema only for FAQs visible on the page.
- **One owner page per question.** The registry `questions` column says which page owns a question.
  Before writing an FAQ, grep `src/` for the question; if another page has it, ask a different, page-specific
  question instead (the first site had "how often should a roof be inspected?" on 9 pages). QA `duplicate-faq`.

## 4. GEO — generative engine optimisation (being cited by AI assistants)
- Entity clarity: the same business name, phone, service areas and services everywhere on the site.
- Quotable statements: specific, sourced, with context ("In NYC, most flat-roof replacements on
  rowhouses take 2–4 days, weather permitting" — only if research supports it).
- Cite authoritative sources inline (e.g. "according to NYC Department of Buildings guidance...") and
  link to them. Outbound links to official sources are good.
- Original structure AI can lift: checklists, decision trees, comparison tables, step-by-step processes.
- Visible "Last updated: <date>" on content pages (real date; matches `dateModified` in schema).
- `llms.txt` is optional and never a substitute for the above.

## 5. E-E-A-T and trust
- About page with real facts only; contact details consistent; service areas stated.
- Trust wording = `business.trust_statement`, exact wording from config. Never say "licensed in <county>".
- Process claims (photos, grading, what an estimate lists, repair-first, same-day, permits handled …) only
  where `process_claims.<key>` is "yes" (`playbook/conversion.md` §4).
- No fake authors, reviewers, testimonials, ratings, awards or "X years of experience".
- Show expertise through substance: process detail, materials knowledge, NYC rules, honest trade-offs
  (when NOT to replace, when a repair is enough).
- Pricing: "typical NYC range" + what changes it + date researched + "get a written estimate for your roof".

## 6. Page types — required sections
Sections marked VARY must be genuinely different on every page of that type.

**Home** — what we do (within portfolio scope) + where; primary CTA + estimate form; service cards (hubs);
why us (real facts only); process; cost overview linking to cost content; areas served; FAQ; final CTA.

**Hub page** (`/services/`, `/areas/`, `/guides/`, `/roof-types/`, `/cost/`) — intro answering the family's
main question; HeroCta; card/list linking to EVERY built child; short guidance on choosing ("which one do I
need?" table); estimate form; FAQ if useful. Build a hub only when ≥ 2 children are built in the same batch.

**Service page (money)** — quick answer box (VARY); who it's for / signs you need it (VARY); our process
steps (VARY detail per service); options/materials table (VARY); NYC cost table + factors (VARY);
timeline; permits & NYC rules (VARY); what affects quality/longevity; FAQ (VARY); related services &
guides (links); CTA.

**Area page** — only with ≥4 local facts: local building stock & common roof types; landmark districts
or local rules; weather exposure; neighbourhoods served (real); logistics (parking, sheds, access);
local price notes if supported; this site's service in this area (process/considerations); nearby areas
(links); FAQ with local specifics; CTA. At least half of the main content must be unique to this area.

**Cost page** — answer range in the first sentence; table by roof type/size/material; cost factors;
NYC-specific extras (permits, dumpster/street permits, access, sheds); how to compare quotes;
"prices researched <Month YYYY>"; FAQ; CTA.

**Guide (informational)** — answer in the first two sentences; structured steps/sections; diagram or
table where helpful; when to call a pro; link to the money page this guide supports; sources.

**Comparison (X vs Y)** — verdict up front ("choose X if..., Y if..."); comparison table (cost,
lifespan, maintenance, NYC suitability); detail sections; FAQ.

**Utility** (about, contact, estimate, privacy, terms) — real facts, unique title/description, no FAQ padding.

## 7. Truth checklist (before marking a page built)
- [ ] Every number, law, price, mechanism and "most …" statement is in the research note with a source
- [ ] No invented business facts; no `forbidden_terms`
- [ ] No process claim without `process_claims` = "yes"; offers worded exactly as config, not widened
- [ ] No service from `scope.services_not_offered`; only services in `scope.services` are offered
- [ ] Primary keyword in H1 + title; meta ≤ 155; money page ≥ 900 words; ≥ 2 sourced NYC facts
- [ ] FAQ questions not used on another page
- [ ] HeroCta under the H1, form near the end, final CtaBand with page-specific text
- [ ] Photos show the material/situation the page is about; captions true; no location unless given
- [ ] Illustrations not presented as real projects
- [ ] Page is meaningfully different from every other page on this site
