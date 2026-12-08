# Decisions (non-obvious choices) — newest last

| # | Date | Decision | Why |
|---|---|---|---|
| D-01 | 2026-12-08 | Brand name = domain words "فني تكييف الكويت" | Owner gave no brand name; exact-match domain; change in site.config.yaml if the owner gives one |
| D-02 | 2026-12-08 | Canonical, sitemap, robots, og:url, schema use punycode `https://xn-----dtdkc7kcpdjp6ardag.net`; Arabic domain only for display + WhatsApp message | One form avoids canonical/sitemap mismatch (lesson F5) |
| D-03 | 2026-12-08 | URL slugs in Latin (`/services/ac-repair/`) not Arabic | Arabic slugs become long %-encoded strings when shared; Arabic keywords sit in H1/title/content |
| D-04 | 2026-12-08 | Unanswered owner questions = NOT confirmed: no free/discount/offer, no same-day/arrival time, no warranty, no original parts, no price-before-work, no contracts | Kit truth rule; QA blocks Arabic patterns |
| D-05 | 2026-12-08 | "24 ساعة" means the phone/WhatsApp line is open 24/7 — never an arrival time | Owner said 24-hour service; arrival time not given |
| D-06 | 2026-12-08 | Stock images only as illustrations (captions say توضيحية), collages as transparent PNG with HTML overlay chips (text stays crawlable) | Not real job photos (lesson A-truth, F7) |
| D-07 | 2026-12-08 | 1-step form: problem + governorate (required), name + details optional, no phone field; submit opens WhatsApp with "أُرسلت من: domain/path" | Owner asked for a short 1-step form; WhatsApp shows the number (F6) |
| D-08 | 2026-12-08 | Prices shown = Kuwaiti market listings (Dec 2026) with date and basis, competitors not linked; no capacitor price (none published) | Kit price rule; no invented numbers |
| D-09 | 2026-12-08 | Appliance repair (washing machine, fridge), car AC, home electrician, unit sales = not offered and stated plainly on /services/ | services_not_offered until the owner says otherwise |
| D-10 | 2026-12-08 | Brand keywords (Coolex, Al-Ghanim, LG …) and nationality keywords deferred, English keywords deferred (Arabic-only site) | Owner unanswered; avoid "agent" impression |
| D-11 | 2026-12-08 | Launch set = batches 1–3 (32 pages incl. 6 governorate pages); 15 single-area pages only with ≥ 4 local facts each (batch 5) | Owner: ~30 pages at launch, rest slowly, keywords on merit |
| D-12 | 2026-12-08 | Initial kit commit pushed straight to empty `main` (no base branch existed for a PR); all site work via PR | Repo was empty |
| D-13 | 2026-12-08 | Phone numbers in Arabic text use U+00A0 between digit groups | RTL bidi reversed "9808 2881" (lesson F9) |
| D-14 | 2026-12-08 | Owner "14 repair work warranty" written as 14 days on repair work; new parts per manufacturer | Sister business card says 14 days; confirm with owner |
| D-15 | 2026-12-08 | Real work media from owner's other repo used after cropping its brand watermark (ffmpeg crop) | No sister-brand marks on this site (portfolio §4) |
| D-16 | 2026-12-08 | Washing machine + fridge repair now offered → 2 service pages; D-09 superseded for appliances | Owner answer |
| D-17 | 2026-12-08 | Governorate pages = one template + per-governorate data (intro, facts, homes, AC list, extra, tip, FAQs) | Unique ratio 0.6–0.7, avoids swapped-name doorway pages |
| D-18 | 2026-12-08 | No prices on appliance pages (no researched Kuwait range yet); only "price before work" | Never invent prices |
| D-19 | 2026-12-08 | AC topical authority first; appliance pages kept but no new ones until AC registry is built | Owner instruction |
| D-20 | 2026-12-08 | 13 AC pages without keyword-file volume added (source=claude-research) for topic coverage; 7 brand pages + hub | Owner: cover AC fully; brand keywords had volume (Coolex 1000) |
| D-21 | 2026-12-08 | Nationality pages say "team includes", never guarantee a nationality per visit | Owner: "both indian, pakistan as team" |
| D-22 | 2026-12-08 | Site launched (live) with 41 indexable pages before batch 4 part 2 | Owner: "abhi site launch krwaao"; QA 0 errors |
