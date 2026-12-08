# STATUS — فني-تكييف-الكويت.net (punycode xn-----dtdkc7kcpdjp6ardag.net)

**Phase:** 3 — page batches (foundation done, batches 1–2 built). `launch_mode: preview` (noindex).
**Branch:** `claude/eager-darwin-2v7vze` (PR to `main`). Last QA: 0 errors, 0 warnings · mobile 0/0 (19 pages).

## Progress
| | Count |
|---|---|
| Pages planned (registry) | 59 |
| Built | 19 (batches 1 + 2) |
| Launch set (batches 1–3) | 32 → **13 left** (batch 3) |
| Keywords mapped | 643 (included 409 · excluded 143 · deferred 91) |
| Research notes | 19 + `_shared-kuwait.md` |

## Next up (do in this order)
1. Review `state/reviews/batch-1-2.md`: all MUST-fix items were fixed 2026-12-08. Remaining SHOULD-fix (do when touching those pages): trim repeated stats/R-22 block across pages, reduce visit-fee row repetition, de-duplicate FAQ overlap (split vs not-cooling, ac-repair vs window), Arabic polish list in the review file, add inbound links to package-unit and gas-refill pages.
2. **Batch 3 (launch set, 13 pages)** — research note first for each (`playbook/research-protocol.md` + `playbook/arabic-kuwait.md` §4):
   `/services/split-ac-cleaning/`, `/services/ac-compressor-repair/`, `/services/duct-cleaning/`, `/problems/ac-tripping/`,
   `/prices/` hub, `/prices/ac-cleaning-price/`, `/areas/` hub, and the 6 governorate pages
   (`/areas/capital/`, `/areas/hawalli/`, `/areas/farwaniya/`, `/areas/ahmadi/`, `/areas/jahra/`, `/areas/mubarak-al-kabeer/`).
   Area pages: each needs ≥ 4 researched LOCAL facts (housing type, block/area list from `keywords/areas.csv`, typical AC
   types there, distance/roads, sea/dust exposure) — never the same text with the name swapped (`playbook/service-areas.md`).
3. After batch 3: link backfill (home "المناطق" cards and footer switch on automatically via `Link`/registry; check hub
   cards), QA, independent review, then ask the owner about launch (Phase 4 checklist `playbook/release-checklist.md`).
4. Batches 4–5 after launch (registry `batch` column): more problems, central prices, guides, 15 single-area pages.

## Blockers / owner questions (asked 2026-12-08, no answer → treated as NOT confirmed)
- [ ] Free check-up / visit fee? · same-day visit? · warranty? · original parts? · price before work? (process_claims all "")
- [ ] Washing machine / fridge repair — offered or not? (currently NOT offered; 41 keywords excluded)
- [ ] Which AC brands are serviced? (49 brand keywords deferred; never claim "agent")
- [ ] Technician nationality pages (فني تكييف باكستاني/هندي)? (6 keywords deferred)
- [ ] Brand/business name if different from the domain (now: "فني تكييف الكويت")
- [ ] Email address (optional) · response time for WhatsApp (empty → no promise)
- [ ] **Images:** the 18 photos are Adobe Stock *preview* files (comp licence). License them before `launch_mode: live`
      (IDs in `scripts/make-images.py` PHOTOS map / `state/image-catalog.md`) or replace with own photos.
- [ ] Owner to read privacy-policy and terms pages.
- [ ] Cloudflare Pages: connect repo, custom domain فني-تكييف-الكويت.net (punycode), www → root redirect (`playbook/cloudflare-setup.md`).

## Session log
| Date | What | Branch / commit |
|---|---|---|
| 2026-12-08 | Kit copied from NYC roofing repo and adapted (v3-ar: Arabic/RTL/Kuwait, IDN, 1-step form, Arabic QA). Keyword mapping (Semrush + Keyword Planner) → 59 pages. Images → edited photos + collages + OG. | main 45f9378 |
| 2026-12-08 | Independent review batch 1–2 → must-fix items fixed (softened claims, 24h wording, Kigali, capacitor/condenser terms, empty cards); QA rule + lesson F11. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Astro RTL foundation (Gulf Frost design), batch 1 (10 pages) + batch 2 (9 pages) with research notes; QA 0/0; phone-order bidi fix + QA rule. | claude/eager-darwin-2v7vze 445fdd7, 7ce1b1d |
