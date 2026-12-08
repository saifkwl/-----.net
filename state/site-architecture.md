# Site architecture — فني-تكييف-الكويت.net

## Evidence & limitations
- Keywords: Semrush competitor export (Dec 2026) + Google Keyword Planner Kuwait CSV → 643 unique keywords after Arabic
  normalisation (`scripts/map_keywords.py`). Volumes are Semrush/KP estimates; Arabic spelling variants merged (فني/فنى, ة/ه).
- No Search Console data yet (new domain). Competitor pages reviewed manually; competitors are never linked or copied.

## Families & URL tree (59 pages; ★ = launch set)
```
/ ★                                   فني تكييف الكويت
/services/ ★  ac-repair ★ · ac-technician-24-hours ★ · central-ac-repair ★ · ac-maintenance ★ · central-ac-maintenance ★
              ac-cleaning ★ · split-ac-repair ★ · window-ac-repair ★ · package-unit-repair ★ · ac-gas-refill ★
              split-ac-cleaning ★ · ac-compressor-repair ★ · duct-cleaning ★ · desert-cooler-repair · concealed-ac-repair · ac-installation
/problems/ ★  ac-not-cooling ★ · ac-water-leak ★ · ac-tripping ★ · ac-noise · ac-bad-smell · ac-freezing · ac-not-turning-on
/prices/ ★    ac-cleaning-price ★ · central-ac-prices
/guides/      best-ac-units-kuwait · central-ac-types · ac-filter-cleaning
/areas/ ★     capital ★ · hawalli ★ · farwaniya ★ · ahmadi ★ · jahra ★ · mubarak-al-kabeer ★
              + 15 single areas (salmiya, sabah-al-salem, salwa, fahaheel, qurain, jaber-al-ali, andalus, ferdous, naseem,
                shuwaikh, kabd, ardiya, khairan, wafra, jleeb-al-shuyoukh) — batch 5, only with ≥ 4 local facts
/about/ ★ · /contact/ ★ · /privacy-policy/ ★ · /terms/ ★
```
Max 2 URL segments, trailing slash, Latin slugs (D-03).

## Top pages by mapped search volume
`/` 9,330 · `/services/ac-repair/` 3,520 · `/services/central-ac-repair/` 2,490 · `/services/ac-technician-24-hours/` 1,750 ·
`/services/ac-maintenance/` 950 · `/guides/best-ac-units-kuwait/` 850 · `/guides/central-ac-types/` 700 · `/areas/jahra/` 570.

## Link plan
- Home → service hub + top 4 services + symptom cards (problem pages when built) + 6 governorate cards + prices.
- Every service page → parent hub, 4–7 related services/problems (`Related`), contextual links in body; problems ↔ services.
- Area pages (batch 3) → home, /areas/, top services; services link to areas only from the hub/footer (no doorway grids).
- `Link.astro` renders a plain span until the target is built → links switch on automatically; QA checks orphans/depth.

## Excluded / deferred (see state/keyword-map.csv `reason`)
- Excluded 143: DIY/shopping 57 · appliance repair (not AC) 41 · competitor brand/agent 14 · Saudi/out-of-market 14 ·
  home electrician 7 · ambiguous 6 · car AC 4.
- Deferred 91: brands 49 · English 30 · technician nationality 6 · unverified informal area 3 · maintenance contracts 3.

## Competitor gaps we cover
Honest "24 hours" meaning; symptom → cause tables; capacitor/contactor explained; leak-before-refill for gas; R-22/R-410A/R-32;
repair-vs-replace; window AC tilt; central vents myth; dated market price ranges with basis; safety steps.
