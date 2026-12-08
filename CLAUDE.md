# CLAUDE.md — Kuwait Arabic Service-Site Kit v3-ar (read automatically every session)

Kit v3-ar (2026-12-08) = the NYC roofing kit v2.7 (all its lessons in `playbook/lessons-learned.md` §A–E) adapted
for an **Arabic, right-to-left, Kuwait** home-service site. Arabic/RTL/Kuwait rules: `playbook/arabic-kuwait.md`
(lessons §F). This repo = ONE site: **فني-تكييف-الكويت.net** (AC repair, Kuwait). Identity: `site.config.yaml`.
Everything you need to continue is in `state/`. Do not rely on chat history — rely on these files.

## 1. Session start protocol (do this before anything else)

1. Read `state/STATUS.md` (current phase, "Next up", blockers).
2. Read `site.config.yaml` (note `process_claims`, `offers` (empty = no offers), `scope.services_not_offered`) and
   `portfolio.md`. Before any build or batch work, read `playbook/lessons-learned.md` and `playbook/arabic-kuwait.md`.
3. Run `git fetch --all` and `git branch -r`. If a remote `claude/*` branch has a newer `state/STATUS.md` than your
   branch, previous work was not merged: tell the owner in one line, then merge that branch into yours and continue.
4. If the owner only says "continue" (or "aage chalo"), do the "Next up" items in `state/STATUS.md`.
   If the owner names a prompt file, read and follow it.
5. State in one line which phase you are in and what you will do this session.

## 2. Session end protocol (never skip)

1. `npm run qa` → 0 errors in BOTH reports (`state/qa-report.md`, `state/mobile-report.md`). Fix errors first.
2. Update `state/page-registry.csv` (status of every page touched) — source of truth.
3. Update `state/STATUS.md`: phase, "Next up" (numbered), blockers, counts, one session-log line.
4. Record non-obvious choices in `state/decisions.md`.
5. Commit, push, open a PR to `main` for your branch and **merge it yourself once QA shows 0 errors**
   (`gh api -X PUT repos/<owner>/<repo>/pulls/<n>/merge -f merge_method=squash`). Merge ONLY your own branch's PR.
   Never merge with QA errors. Tell the owner in one line what went live.
6. **Lessons → kit.** A mistake that could happen on any site → row in `playbook/lessons-learned.md` (+ QA rule in
   `scripts/qa-check.mjs` when checkable) + a line in `KIT-CHANGELOG.md`.

Commit after every finished page or small group of pages. If the session runs low, stop early and do the end protocol.

## 3. Phases (STATUS.md always names one)

| Phase | What | Prompt |
|---|---|---|
| 0 | Kit installed; business facts in `site.config.yaml` | — |
| 1 | Keyword mapping → `state/keyword-map.csv`, `state/page-registry.csv`, `state/site-architecture.md` (`python3 scripts/map_keywords.py` + `check_map.py`) | `prompts/01-keyword-mapping.md` |
| 2 | Foundation: RTL design system, layout, technical SEO, 1-step WhatsApp form, home + one template per family | `prompts/02-build-site.md` |
| 3 | Page batches: research → write (Arabic) → link backfill → QA → independent review | `prompts/02-build-site.md` |
| 4 | Launch: blockers cleared, images licensed, `launch_mode: live`, release checklist | `prompts/02-build-site.md` |
| 5 | Growth: new keyword files → `map_keywords.py` (edit PAGES/RULES) → new batches | `prompts/01-keyword-mapping.md` |

## 4. Hard rules (every phase)

**Truth**
- Never invent business facts: phone, address, licence numbers, years, reviews, ratings, warranties, prices for OUR
  work, arrival times, team names, nationalities, brands. Use only `site.config.yaml`. Missing → leave it out (or
  `[OWNER TO CONFIRM]` where a value is required) + a blocker line in STATUS.md.
- **Process claims** appear only where `process_claims.<key>` is "yes" (currently: `home_visit`, `open_24_hours`,
  `all_ac_types`). NOT confirmed (never write, not even softened): free check-up/diagnosis, visit fee, same-day visit,
  warranty, original parts, price before work, clean-up, maintenance contracts, "no pressure". QA `unconfirmed-claim`
  checks Arabic + English wording.
- "24 ساعة" = we are open/answer 24 hours. It is NEVER an arrival time ("نصلك خلال 30 دقيقة" is forbidden unless
  `lead_capture.response_time` says so).
- `offers` is empty → no "free", no discount, no "offer" wording anywhere (QA `unconfirmed-offer`).
- Never write `forbidden_terms`. Never claim to be a brand's agent / authorised service centre.
- Stock / AI images are never captioned as our jobs, our technicians or our van (`playbook/arabic-kuwait.md` §6).
- Prices = researched Kuwait market ranges in KWD with month + basis, never our quote.

**Geography** — all of Kuwait (6 governorates, `keywords/areas.csv`). Places outside Kuwait (Saudi, UAE …) are excluded.
Single-area pages only with ≥ 4 researched local facts (no doorway pages).

**Language** — Modern Standard Arabic, plain and short, Kuwaiti-familiar trade words (سبليت، سنترال، وحدات، فريون،
كمبروسر، كباستر، دكت) explained once. Western digits (0-9) for numbers and prices. `<html lang="ar-KW" dir="rtl">`.
Full rules: `playbook/arabic-kuwait.md` §2–3.

**Conversion** — every page: offer bar (confirmed facts only), Call + WhatsApp row under the H1 (`HeroCta`, first
mobile screen), 1-step WhatsApp form near the end (`#estimate`), sticky mobile bar (Call first — urgent service),
final CTA with page-specific text. QA `no-hero-cta` / `no-form`, mobile `cta-below-fold`.
Mobile at 360–375 px: no horizontal scroll (RTL overflow is on the LEFT), tap targets ≥ 44 px.

**Research before writing** — no page without `state/research/<slug>.md` (`playbook/research-protocol.md`). Facts
trace to the note. Never copy competitor text (the competitor list is in `state/site-architecture.md`).

**Architecture & indexing**
- `state/page-registry.csv` is the list of pages (generated by `scripts/map_keywords.py` — edit PAGES there, rerun).
- One primary keyword per URL; two URLs never target the same intent.
- URLs: Latin, lowercase, hyphenated, trailing slash, max 2 segments (`/services/ac-repair/`) — decision D-03.
  A published slug never changes; if it must, 301 in `public/_redirects`.
- Canonical / sitemap / og:url use the punycode host `https://xn-----dtdkc7kcpdjp6ardag.net` (`site.domain_ascii`).
  The Arabic form is for display only.
- Never link to an unbuilt page (`Link.astro`), never to sister sites (`portfolio.md`).
- Content, links and metadata in static HTML.

## 5. Where things are

| Path | Purpose |
|---|---|
| `site.config.yaml` | Identity, business facts, claims, lead method, launch mode |
| `portfolio.md` | Sister sites (never link, never copy), design-direction rule |
| `prompts/` | 01 keyword mapping · 02 build/continue · 03 short continue prompt |
| `playbook/arabic-kuwait.md` | **Arabic / RTL / Kuwait rules (read with lessons-learned)** |
| `playbook/` | lessons-learned, research protocol, content standards, conversion, service areas, interlinking, technical SEO, design, review rubric, release checklist, cloudflare-setup |
| `keywords/raw/` | Owner keyword files (competitor Semrush xlsx, Keyword Planner csv) |
| `keywords/areas.csv` | Kuwait areas: Arabic + English name, governorate, aliases; far places (other countries) |
| `scripts/map_keywords.py` | Page plan (PAGES) + mapping rules (RULES/SVC); writes keyword map + registry |
| `state/` | STATUS, registry, keyword map, architecture, research notes, reviews, QA reports, image catalog |
| `images-source/` | Owner's original uploaded photos (input of `scripts/make-images.py`) |
| `src/assets/stock/` | Edited photos + collages (output), catalogued in `state/image-catalog.md` |
| `playbook/reference/` | Original tested Astro components (English/LTR). The site's RTL versions live in `src/` |
| `KIT-CHANGELOG.md` | What changed in the kit and why |

## 6. Commands

- `python3 scripts/map_keywords.py && python3 scripts/check_map.py` — mapping + validation
- `npm run qa` — `astro build` + `scripts/qa-check.mjs` (Arabic-aware) + `scripts/mobile-check.mjs` (RTL, 375 px)
- `npm run images` — rebuild edited photos/collages from `images-source/` (`scripts/make-images.py`)
- `npm run brand` — favicon set, manifest, OG image from `public/brand/icon.svg` + `og.svg`
- `python3 scripts/audit_live.py https://xn-----dtdkc7kcpdjp6ardag.net` — live audit after launch

## 7. Owner context

The owner does not review code or content line by line. Self-verify: scripts first, then an independent reviewer
subagent (`playbook/review-rubric.md`). Report plainly, including what could not be verified. Talk to the owner
briefly in Roman Urdu or simple English.
