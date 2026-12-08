# Research protocol — before writing ANY content page

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


Goal: every page answers the searcher's real need better than what already ranks, with facts that are
true, sourced and specific to New York City. Research is written down so the next session (and the
reviewer) can check it.

## 1. Load the page brief
From `state/page-registry.csv`: URL, page type, primary keyword, secondary keywords, questions, parent.
From `state/keyword-map.csv`: every keyword whose `target_url` is this page (all of them must be served).

## 2. Overlap check (stop early if duplicate)
- Search the registry and built pages (`grep -ri` in `src/`) for the same intent.
- If an existing page already answers this need → do not write; mark as merged (see prompt 02).
- Note which existing pages are closest — they become internal-link partners, and this page must
  say something different from them.

## 3. Search-intent check
Web-search the primary keyword (and 1–2 secondaries). Record:
- What kind of pages rank (service page, cost guide, checklist, comparison, local directory)?
  Our page type must match the dominant intent.
- Which questions and subtopics the top results cover; which they miss or answer badly.
- Formats that win (tables, steps, calculators, checklists, photos, diagrams).
Never copy their wording or structure — the point is to find gaps.

## 4. User needs (jobs to be done)
Write 4–8 needs of the person searching, e.g. "know a realistic price before calling",
"know if a permit is needed", "decide repair vs replace", "know what happens on install day".
The page outline must satisfy every need.

## 5. Facts with sources
Collect facts from authoritative sources first:
- NYC government: NYC Department of Buildings (permits, Construction Codes, local laws), NYC.gov,
  Landmarks Preservation Commission (historic districts), NYC Emergency Management (storms).
- Industry/manufacturers: NRCA, product manufacturers' technical data and warranty terms.
- Weather/climate: NOAA / National Weather Service.
- Cost data: several current cost guides/surveys → give a RANGE, the date researched, and what drives it.
Every fact gets a URL. If two sources disagree, say so or use the conservative figure.

NYC research cues (verify each one before using — rules change):
- When roof work needs a DOB permit, and who files it
- Local Laws on sustainable / cool roofs (e.g. requirements for solar, green or reflective roofing on
  certain roof replacements and new buildings)
- Parapets and facade inspection rules (FISP / Local Law 11) where relevant
- Landmark district approvals (LPC) for visible roof work on historic buildings
- Building stock: brownstones, rowhouses with flat roofs, prewar co-ops, detached homes in
  Staten Island / eastern Queens, typical materials per area
- Climate stress: freeze–thaw cycles, nor'easters, coastal wind (Rockaways, Staten Island), heavy rain
- Logistics: sidewalk sheds, street permits for dumpsters, parking, rooftop access in attached homes

## 6. Information gain
Write 2–4 things this page will offer that the top results don't: a decision checklist, a NYC-specific
cost table with factors, a permit flowchart, a leak-source diagram, a comparison table, a borough-
specific note. This is what makes the page worth indexing.

## 6b. NYC specifics (required)
Collect at least 2 sourced NYC/nearby facts that change what THIS page says (a rule, a building type, a
climate fact, a logistics fact, a local price driver). Pages without them failed review on the first site.

## 6c. Claims check
List in the note every statement about OUR business the page will make, and the config key that allows it
(`offers.*`, `business.*`, `process_claims.*` = "yes", `scope.services`). Anything without a key is not
written; if it matters, add it as a question for the owner in STATUS.md blockers.

## 7. Outline + links + schema
- H1, then H2/H3 outline; question-form H2s for real questions; where tables/steps/FAQ go.
- Internal links out (built pages only) and pages that should link in.
- Schema types for the page.

## Research note template — `state/research/<slug>.md`

```markdown
# <URL> — research note
Primary: <keyword> | Secondary: ... | Researched: <YYYY-MM-DD>

## Intent & SERP
Dominant intent: ... | Ranking page types: ... | Gaps in top results: ...

## User needs
1. ...

## Facts (with sources)
- <fact> — <source URL> (accessed <date>)

## Prices (if relevant)
| Item | NYC typical range | Basis / sources | Date |

## Information gain
- ...

## NYC specifics (≥ 2, sourced)
- ...

## Claims about our business (each with its config key)
- "Free roof inspection" — offers.free_inspection
- ...

## FAQ questions (checked: not on another page)
- ...

## Overlap check
Closest existing pages: ... | How this page differs: ...

## Outline
H1: ...
- H2: ...

## Internal links
Out: ... | In (backfill): ...

## Schema
...
```

## 8. Self-check after writing (before status `built`)
Read the page top to bottom against the note: every factual sentence must match a line in "Facts" or
"Prices"; every sentence about our business must match a line in "Claims". Fix or delete the rest. This
step would have prevented 3–8 reviewer fixes per batch on the first site.

If a fact cannot be verified, leave it out. If web access to a source fails, use another authoritative
source — never fill gaps from memory for numbers, laws or prices.
