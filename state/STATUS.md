# STATUS — فني-تكييف-الكويت.net (punycode xn-----dtdkc7kcpdjp6ardag.net)

**Phase:** 3 — page batches (foundation + batches 1–2 + batch 3 part A built). `launch_mode: preview` (noindex).
**Branch:** `claude/eager-darwin-2v7vze` (restarted from main after PR #1 merged). Last QA: 0 errors, 6 warnings (area pages 735–858 words, aim 900) · mobile 0/0 (28 pages).

## Progress
| | Count |
|---|---|
| Pages planned (registry) | 63 |
| Built | 28 (batches 1–2 + areas hub, 6 governorates, washing machine, fridge) |
| Launch set left (batch 3) | 6: split-ac-cleaning, ac-compressor-repair, duct-cleaning, ac-tripping, /prices/, /prices/ac-cleaning-price/ |
| Keywords mapped | 643 (included 444 · excluded 114 · deferred 85) |
| Research notes | 28 + `_shared-kuwait.md` |

## Next up (do in this order)
1. Fix any MUST items in `state/reviews/batch-3a.md` (if not already marked fixed).
2. **Batch 3 rest (6 pages)** — research note first: `/services/split-ac-cleaning/`, `/services/ac-compressor-repair/`,
   `/services/duct-cleaning/`, `/problems/ac-tripping/`, `/prices/` hub, `/prices/ac-cleaning-price/`.
3. Optional: lift governorate pages to 900+ words with more researched local facts (edit `src/data/governorates.ts` + notes).
4. QA, review, then ask the owner about launch (Phase 4 `playbook/release-checklist.md`).
5. Batch 4+: nationality pages (after owner confirms which), brand pages ("all brands", never "agent"), central prices, guides,
   15 single-area pages (≥ 4 local facts each).
6. Old SHOULD-fix items from `state/reviews/batch-1-2.md` when touching those pages.

## Owner answers 2026-12-08 (now in site.config.yaml)
Visit fee: discussed on phone, depends on distance (never a number, never "free") · same-day: yes · warranty: 14 on repair work,
parts per manufacturer · original parts: yes · price before work: yes · washing machine + fridge: yes · all AC brands + central ·
nationality pages: yes · business name = domain · real work videos/photos from owner's other repo: use (watermark cropped) ·
stock images: commercially licensed, no comment needed.

## Blockers / owner questions
- [ ] Confirm "14" warranty = **14 days** (site says ضمان 14 يومًا على عمل التصليح).
- [ ] Which technician nationalities to show (Pakistani / Indian / other) before writing those pages.
- [ ] Email (optional) · WhatsApp response time (empty → no promise).
- [ ] Owner to read privacy-policy and terms pages.
- [ ] Cloudflare Pages: connect repo, custom domain (punycode), www → root redirect (`playbook/cloudflare-setup.md`).

## Session log
| Date | What | Branch / commit |
|---|---|---|
| 2026-12-08 | Owner answers applied (config, claims, offer bar, terms); real work clips + photos (watermark cropped); appliance + nationality pages added to registry; batch 3A: /areas/ hub, 6 governorate pages (data-driven, unique text), washing machine + fridge pages; QA 0 errors. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Kit copied from NYC roofing repo and adapted (v3-ar: Arabic/RTL/Kuwait, IDN, 1-step form, Arabic QA). Keyword mapping (Semrush + Keyword Planner) → 59 pages. Images → edited photos + collages + OG. | main 45f9378 |
| 2026-12-08 | Independent review batch 1–2 → must-fix items fixed (softened claims, 24h wording, Kigali, capacitor/condenser terms, empty cards); QA rule + lesson F11. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Astro RTL foundation (Gulf Frost design), batch 1 (10 pages) + batch 2 (9 pages) with research notes; QA 0/0; phone-order bidi fix + QA rule. | claude/eager-darwin-2v7vze 445fdd7, 7ce1b1d |
