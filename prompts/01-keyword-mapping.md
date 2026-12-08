# PROMPT 01 — Keyword Mapping & Site Architecture

> Owner: open Claude Code on this repo and type:
> **"Read prompts/01-keyword-mapping.md and execute it."**
> For new keywords later (Phase 5), type: **"Run prompts/01-keyword-mapping.md in DELTA mode."**
> No keyword file yet? It still works: Claude plans the site from the services + its own research
> ("SEED mode" below), and your keyword file is added later with DELTA mode.

---

You are the SEO architect for the site defined in `site.config.yaml`. Your job in this session is to
turn the owner's keyword file(s) into a decided, conflict-free page plan. You do NOT build pages in
this session.

## Inputs
- `keywords/raw/*` — owner's keyword exports (CSV/XLSX, every sheet is read; Ahrefs/Semrush/Keyword Planner) — optional
- `playbook/lessons-learned.md` §A4 and §D — mapping mistakes from the first site
- `site.config.yaml` — domain, service areas, business facts
- `portfolio.md` — this domain's scope, sister sites, tie-break rules
- `keywords/cluster_rules.roofing.json` — first-pass topic rules
- `keywords/areas.csv` + `playbook/service-areas.md` — NYC + nearby areas (tiers, license gate), far places
- In DELTA mode also: existing `state/keyword-map.csv` and `state/page-registry.csv`

## Working rules
- Do the heavy lifting with scripts (Python/pandas). Never print the whole keyword file into the chat;
  review it in chunks (by cluster, by volume band).
- Nothing is deleted. Every keyword ends with exactly one decision.
- Volume/KD are tool estimates. Never sum them into a traffic forecast.
- If the session runs low, save partial work, write which clusters are done in `state/STATUS.md`,
  commit, and stop. The next session continues from there.

## Steps

### Step 1 — Start protocol
Follow the session start protocol in `CLAUDE.md`. Confirm the domain, `site.core_topic`, `scope.scope_mode`
and its row in `portfolio.md`. If `keywords/raw/` is empty → do **SEED mode** (end of this file) instead of
Steps 2–2b, then continue from Step 3.

### Step 1b — Owner intake (ask ONCE, in one short message, before mapping)
Ask only what is still empty in `site.config.yaml`, in simple English / Roman Urdu, as a numbered list the
owner can answer with yes/no:
1. "Is there any roofing work you do NOT do?" (examples: gutters, solar, green roofs, copper, skylights,
   commercial flat roofs) → `scope.services_not_offered`. On the first site drone/infrared/mobile-home pages
   were planned and had to be removed later (lesson A4).
2. Each empty `process_claims` key as a yes/no question (photos during inspection, fine/watch/fix
   explanation, estimate lists work/materials/permits, repair before replace, inspection without owner at
   home, work agreed in writing, same-day service, clean-up included, permits handled, maintenance plans,
   insurance-claim help, no pressure).
3. Response time on WhatsApp if they want one shown (`lead_capture.response_time`), else none.
Do not wait for answers to start mapping: keywords for a service that may not be offered are mapped as
`deferred` ("waiting for owner: service offered?"). Record answers in config + `state/decisions.md`.

### Step 2 — Normalize
Run:
```
python3 scripts/normalize_keywords.py keywords/raw/* --rules keywords/cluster_rules.roofing.json --out keywords/keywords_normalized
```
The script reads EVERY sheet of an xlsx, UTF-16 Keyword Planner exports, header typos ("Serach Volume",
"Search vol") and drops spreadsheet errors ("#NAME?"). Check its file report: one line per file/sheet with a
row count. If a sheet shows "no keyword header found" or a "no volume column" warning, fix it (do not
lose a sheet silently). Keep the original upload in `keywords/source/` if you convert it.
Write a short "Evidence & limitations" section at the top of `state/site-architecture.md`:
files + sheets, raw rows, unique keywords, what was cleaned, column caveats (e.g. unknown geography).

### Step 2b — Remove junk and far locations (automatic first pass)
Run `python3 scripts/filter_keywords.py`. It writes `keywords/keywords_filtered.csv` (every keyword with
`auto_flag`) and `keywords/removed_keywords.csv` (junk / far / brand — for the owner to see).
- `junk` → excluded ("junk: <reason>") · `far` → excluded ("out-of-market: <place>") · `brand` →
  confirm, then excluded ("competitor-brand")
- `gated` → deferred ("<license> not marked in site.config.yaml") — becomes pages once the owner marks it (number or "held")
- `review-geo` → decide: usually excluded, or merged into a specific area page that is allowed
- `in-area` / `no-place` → continue to Step 3
Known traps from the first site (lesson D4–D7), handle them here:
- Place names that exist in many states (summit, freeport, oceanside, long beach, glendale, williamsburg,
  elmhurst, richmond hill, lawrence, huntington, chelsea, …) WITHOUT a borough/state in the keyword →
  out-of-market (their volume is national).
- Generic words are not places (checking, final, spring, yearly, selling, surveys, evaluation …).
- Inspection/roofing company brands (certaroof, keller, hardy, nrcia, …) → competitor-brand.
- Florida/insurer programs (citizens, fortified, wind mitigation), engineer/forensic intents,
  contractor-side intents (estimating software, templates, jobs/salary) → excluded.
- Anything in `scope.services_not_offered` → excluded ("service not offered").
Spot-check the removed list: every row with volume ≥ 100 plus a random 50. Fix false positives by hand
(and improve the patterns in the script or `areas.csv` if a whole group is wrong). If a keyword names a
place missing from `areas.csv`, check its driving distance from Midtown with web search and add a row
(≤ ~45 miles → near/outer with license key; farther → far).

### Step 3 — Scope filter
**If `scope.scope_mode: independent`** (default for new sites): every roofing keyword for a service in
`scope.services` is `in-scope`, also when `portfolio.md` §1 gives that topic to a sister site. Do NOT use the
`sister:<domain>` value. The site's `core_topic` gets the first batches and the home page focus; other
services get their own family (e.g. `/services/`) after the core set. Still exclude: not offered, far,
gated, brand, junk.
**If `scope.scope_mode: portfolio`**, for every keyword set `scope` to one of:
- `in-scope` — belongs to this domain per `portfolio.md`
- `sister:<domain>` — belongs to another portfolio site (apply the tie-break rules in order)
- `out-of-market` — `far` places, and `gated` places while their license is not marked (deferred, not excluded)
- `competitor-brand` — another company's name
- `adjacent` — related intent this site doesn't serve but could explain in a guide without false claims
- `junk` — nonsense, wrong language, irrelevant
Only `in-scope` (and carefully chosen `adjacent`) keywords can become pages.

### Step 4 — Intent
Classify each in-scope keyword: `transactional` (hire/book), `commercial` (cost, best, compare),
`informational` (how/what/why/signs), `local` (place modifier), `navigational`.

### Step 5 — Cluster by intent (one cluster = one page)
- Start from the rule-based cluster, then group keywords that a single page should answer.
- Same searcher need = same page (e.g. "roof replacement cost nyc", "how much is a new roof in nyc",
  "roof replacement price" → one cost page).
- Different need = different page even if words overlap (e.g. "flat roof replacement" vs "shingle roof replacement"
  if each has distinct content and volume).
- For the top ~40 ambiguous cluster pairs (by volume), check live search results with web search:
  if the same URLs rank for both, merge; if results differ, keep separate. Note the evidence.
- Long-tail questions become FAQ items or H2 sections of the cluster's page, not separate pages.

### Step 6 — Page decisions
For each cluster create a page row: URL, page type, family, parent hub, primary keyword (the clearest,
highest-fit keyword — not always the highest volume), secondary keywords, questions to answer,
intent, priority, batch.

URL rules: lowercase, hyphenated, trailing slash, max two segments. Families (use only those needed):
`/` home · `/services/` service hub + leaves · `/roof-types/` materials/systems · `/areas/` boroughs and
real nearby areas · `/cost/` cost pages (or under services if few) · `/guides/` informational ·
`/faq/` · trust & utility pages (`/about/`, `/contact/`, `/free-estimate/`, `/privacy-policy/`, `/terms/`).
Every family with children has a hub page at its prefix.

Location pages follow `playbook/service-areas.md`: boroughs first, then county pages for licensed nearby
counties, then town/neighbourhood pages only for high-income or high-volume places with keyword evidence
for this site's service AND at least four researched local facts. Otherwise the place is a section of its
borough/county page or of `/areas/`. Never a find-and-replace set of town pages.

Priority score (1–5): business value (transactional > commercial > informational) × fit × volume,
adjusted down for very high KD. Money pages and their hubs go in the first batches.
Batch size = `build.pages_per_session` from config. Batch 1 = home + main hubs + top money pages.
**Launch set** = the first `build.launch_minimum_pages` pages, all on the `core_topic` (+ utility pages);
other services come after launch, one batch per session (owner's choice on the first site).
- A hub goes in the same batch as (or after) at least 2 of its children — never a hub with nothing to list.
- `questions`: each question belongs to ONE page only (it becomes that page's FAQ/H2). Do not give the same
  question to two pages (lesson B5: one FAQ was on 9 pages).
- No page for a service in `scope.services_not_offered`, and no page that depends on an unanswered
  `process_claims` question (defer it with that reason).

### Step 7 — Decision register
Every keyword gets: `included` (it is the primary/secondary/question of a target URL), `merged`
(covered inside another URL — say which), `deferred` (reason + trigger to revisit, e.g. "needs real
project photos"), or `excluded` (reason — e.g. "sister:roofleakrepair.nyc", "out-of-market").

### Step 8 — Claude's own gap research (in scope only)
After mapping the owner's file, find missing subtopics with web search: People-also-ask style
questions, what top-ranking NYC pages cover that our plan lacks, NYC-specific topics (DOB permits,
landmark districts, local laws, building types). Add them as rows with `source = claude-research`
and `volume = unknown`. Never invent volumes. Add them to existing pages as sections/FAQs unless they
clearly deserve their own page.

### Step 9 — Write outputs
1. `state/keyword-map.csv` with columns exactly:
   `keyword,volume,kd,cpc,source,intent,scope,cluster_id,role,decision,target_url,reason`
   (`role` = primary | secondary | question | none)
2. `state/page-registry.csv` with columns exactly:
   `url,page_type,family,parent_url,primary_keyword,secondary_keywords,questions,intent,cluster_id,priority,batch,status,research_file,updated,links_needed_from,notes`
   (`page_type` = home | hub | service | area | cost | guide | comparison | utility | legal;
   `status` = planned for all new rows; `secondary_keywords` and `questions` separated by ` | `;
   `links_needed_from` = existing or planned URLs that should link to this page)
3. `state/site-architecture.md`: evidence & limitations, scope summary (counts per scope), URL tree
   with families and hubs, top 15 priorities, internal link plan (hub → leaf, cross-family links),
   excluded/sister counts, open questions for the owner.
4. `state/decisions.md`: merges, tie-breaks and other judgement calls.

### Step 10 — Verify (must pass)
Run `python3 scripts/check_map.py` and fix every error. It checks: every normalized keyword appears
exactly once, every included/merged keyword points to a URL in the registry, one primary keyword per
URL, no duplicate URLs or primary keywords, valid URL format, every page has an existing parent,
every family has a hub.

Then do a final self-check and report: no two URLs answer the same need; no page outside scope;
no area page without four local facts available; batch 1 is sensible.

### Step 11 — End protocol
Update `state/STATUS.md`: Phase 1 done, Phase 2 next, "Next up" = foundation build tasks, blockers for
the owner (missing config facts), counts (keywords, pages planned per family). Commit, push, PR.
Report to the owner in 5–8 lines: pages planned per family, top 10 pages, what was excluded and why,
blockers.

---

## SEED mode (no keyword file yet)
The owner may add keywords later; the site can still be planned now.
1. Build the keyword list yourself from: `scope.services` + `core_topic` × modifiers (cost, near me, NYC,
   each borough, repair/replace/install, materials, building types: brownstone, rowhouse, co-op, flat roof),
   People-also-ask questions and the headings of the top NYC results for 10–15 core searches (web search).
2. Write them to `keywords/raw/claude-seed-<date>.csv` (`keyword,volume,kd`) with `volume` EMPTY (never
   invent volumes) and `source = claude-research` in the keyword map.
3. Continue with Step 2 (normalize) → Step 11. Priority uses business value × fit (volume unknown).
4. In STATUS.md add: "Owner: add a keyword export when you have one → DELTA mode". When it arrives, DELTA mode
   adds volumes, new pages and refresh notes; existing URLs never change.

## DELTA mode (new keywords after launch)
1. Owner puts new files in `keywords/raw/` (keep old files). Normalize everything again.
2. Process only keywords not already in `state/keyword-map.csv`.
3. For each new keyword: if an existing page already answers it → `merged`/`included` as secondary or
   question (and add a "refresh" note to that page's registry row). Create a new page only for a new need.
4. Append new rows (status `planned`, next batch number). Never change existing URLs.
5. Run `check_map.py`, update STATUS ("Next up" = build new batch + refresh listed pages), commit.
