# STATUS — فني-تكييف-الكويت.net (punycode xn-----dtdkc7kcpdjp6ardag.net)

**Phase:** 3 — page batches. **LIVE since 2026-12-08** (`launch_mode: live`).
**Branch:** `claude/eager-darwin-2v7vze`. Last QA: 0 errors, 18 warnings (word-count aims) · mobile 0/0 (41 pages). Launch set complete + batch 4 part 1.

## Progress
| | Count |
|---|---|
| Pages planned (registry) | 84 (added 2026-12-08: 13 AC topical-authority pages + /brands/ hub + 7 brand pages) |
| Built | 41 (launch set + batch 4 part 1: inverter, capacitor, fan motor, leak detection, error codes) |
| Keywords mapped | see `python3 scripts/check_map.py` |

## Owner priority (2026-12-08)
**AC topical authority first.** Cover the AC topic fully before any more appliance pages. Washing machine + fridge pages stay
(owner: keep if no SEO harm) but build NO more appliance pages until all AC pages in the registry are built.

## Next up (do in this order)
1. **Launched 2026-12-08.** Cloudflare done (build Astro/dist, NODE_VERSION 22.23.5, www→root 301, http→https, SSL Full strict,
   TLS 1.2, Rocket Loader off, Crawler Hints on, Web Analytics on, AI bots allowed, managed robots.txt off).
   Search Console: URL-prefix property verified with HTML file `public/googlebc5e9d34dce07042.html` (never delete it);
   sitemap `sitemap-index.xml` submitted 2026-12-08. URL-inspection "Request indexing" quota was used up by another site →
   owner may request home + /services/ac-repair/, /services/central-ac-repair/, /services/ac-technician-24-hours/,
   /areas/, /services/ac-cleaning/ on a later day. Bing Webmaster: import from Search Console (not done yet).
   **Indexing check 2026-12-08 (live):** home, /services/ac-repair/, /areas/ → 200, `index, follow`, canonical = self,
   robots.txt `Allow: /` + Sitemap line, sitemap has 41 URLs. Nothing blocks indexing; Google just needs time.
   Competitor study: `state/research/competitor-same-name-com.md` (topic gaps for later batches).
2. **Batch 4 part 2 (AC authority)** — research note first, then page, ≥ 900 words, link backfill:
   `/guides/` hub (build first, guides need it), `/guides/ac-tonnage-guide/`, `/guides/repair-or-replace-ac/`,
   `/guides/ac-electricity-saving/` (find a PRIMARY energy.gov / Kuwait MEW source; 78 °F figure is disputed — do not use it unsourced),
   `/guides/best-ac-units-kuwait/`, `/guides/central-ac-types/`, `/services/cassette-ac-repair/`, `/services/concealed-ac-repair/`,
   `/services/desert-cooler-repair/`, `/problems/ac-noise/`, `/problems/ac-bad-smell/`, `/problems/ac-freezing/`,
   `/problems/ac-not-turning-on/`, `/prices/central-ac-prices/` (then re-add its link on /prices/).
3. Batch 5: `/brands/` hub + coolex, gree, lg, samsung, general, midea, york (never "وكيل"; say we are not the agent),
   thermostat, remote, refrigerant types, summer checklist, single-area pages (≥ 4 local facts).
4. Then ask the owner about launch (Phase 4 `playbook/release-checklist.md`).

## Owner answers 2026-12-08 (now in site.config.yaml)
Visit fee: discussed on phone, depends on distance (never a number, never "free") · same-day: yes · warranty: 14 on repair work,
parts per manufacturer · original parts: yes · price before work: yes · washing machine + fridge: yes · all AC brands + central ·
nationality pages: yes · business name = domain · real work videos/photos from owner's other repo: use (watermark cropped) ·
stock images: commercially licensed, no comment needed.

## Blockers / owner questions
- [ ] Email (optional) · WhatsApp response time (empty → no promise).
- [ ] Owner to read privacy-policy and terms pages.
- [ ] Cloudflare Pages: connect repo, custom domain (punycode), www → root redirect (`playbook/cloudflare-setup.md`).

## Session log
- 2026-12-08 (late): live indexing re-checked (all OK). Side task for owner: fannialkuwait.com repo got a PRIORITY #1 note (AC design/conversion audit, next chat there) + patterns-only reference doc (saifkwl/fannialkuwait.com PRs #39, #40). No change to this site.
| Date | What | Branch / commit |
|---|---|---|
| 2026-12-08 | Search Console verified (HTML file, QA skips google*.html), sitemap submitted; handoff updated. Next chat: batch 4 part 2. | claude/eager-darwin-2v7vze |
| 2026-12-08 | LAUNCH: launch_mode live, QA 0 errors (41 indexable pages in sitemap); Cloudflare setup finished via Chrome agent; competitor .com sitemap studied. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Cloudflare Chrome prompt (prompts/04). Batch 4 part 1: inverter, capacitor, fan motor (3 real clips), leak detection, error codes + link backfill; independent review. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Batch 3 rest: split AC cleaning, compressor, duct cleaning, AC tripping, /prices/, cleaning price; review 3B fixes; ac-cleaning de-duplicated vs split page. Launch set complete (36 pages). | claude/eager-darwin-2v7vze |
| 2026-12-08 | Owner: 14 days confirmed, Pakistani + Indian team, AC authority first. Registry +21 AC/brand pages; Pakistani + Indian technician pages built + reviewed; QA 0 errors. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Owner answers applied (config, claims, offer bar, terms); real work clips + photos (watermark cropped); appliance + nationality pages added to registry; batch 3A: /areas/ hub, 6 governorate pages (data-driven, unique text), washing machine + fridge pages; QA 0 errors. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Kit copied from NYC roofing repo and adapted (v3-ar: Arabic/RTL/Kuwait, IDN, 1-step form, Arabic QA). Keyword mapping (Semrush + Keyword Planner) → 59 pages. Images → edited photos + collages + OG. | main 45f9378 |
| 2026-12-08 | Independent review batch 1–2 → must-fix items fixed (softened claims, 24h wording, Kigali, capacitor/condenser terms, empty cards); QA rule + lesson F11. | claude/eager-darwin-2v7vze |
| 2026-12-08 | Astro RTL foundation (Gulf Frost design), batch 1 (10 pages) + batch 2 (9 pages) with research notes; QA 0/0; phone-order bidi fix + QA rule. | claude/eager-darwin-2v7vze 445fdd7, 7ce1b1d |
