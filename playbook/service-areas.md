# Service areas — Kuwait (kit v3-ar)

Source of truth: `keywords/areas.csv` — every Kuwait area with Arabic + English name, governorate, tier, type
(residential / industrial) and spelling aliases (e.g. كبد / جبد, الجهراء / جهراء). Places in other countries are
`far` (excluded). Owner 2026-12-08: the business serves **all of Kuwait** (6 governorates).

## 1. Page strategy (avoid doorway pages)
1. `/areas/` hub — the 6 governorates with a specific paragraph each and the areas inside them.
2. Governorate pages (launch set): `/areas/capital/`, `/areas/hawalli/`, `/areas/farwaniya/`, `/areas/ahmadi/`,
   `/areas/jahra/`, `/areas/mubarak-al-kabeer/`. Each names its residential areas and has ≥ 4 researched local facts
   (location/coast or inland, housing type — villas, apartments, older vs newer areas, industrial zones nearby,
   dust/humidity exposure, typical AC systems in that housing).
3. Single-area pages (`/areas/salmiya/` …, batch 5) — ONLY for areas with keyword evidence AND ≥ 4 researched local
   facts. Otherwise the area is a line on its governorate page. Never a find-and-replace set (QA < 30 % unique = error).
4. Same-name areas: الجهراء = governorate + city → one page (`/areas/jahra/`); same for حولي، الفروانية، الأحمدي، مبارك الكبير.

## 2. Licensing
Kuwait businesses hold a commercial licence (Ministry of Commerce and Industry). The owner has not given a number,
so the site shows no licence claim at all. Never write "مرخص" / "licensed" until `business.licenses` has a value.

## 3. What is removed before mapping
`scripts/map_keywords.py` excludes: other countries (Saudi places like الأحساء، brands sold in Saudi), appliances that
are not AC (washing machines, fridges), electricians, car AC, DIY products (cleaning bags/sprays), brand-agent and
company-name searches, one-word ambiguous searches (سنترال الجهراء = telephone exchange, صناعية الجهراء = industrial
area). Everything stays in `state/keyword-map.csv` with a reason; `keywords/removed_keywords.csv` lists them.
