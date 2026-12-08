# Independent review rubric (for the reviewer subagent)

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


You are reviewing pages you did NOT write. Be strict and specific. You receive: this rubric, the page
source files, their research notes (`state/research/<slug>.md`) and `state/qa-report.md`.
Write results to `state/reviews/batch-<N>.md`.

## Score each page 1–5 on each item (5 = excellent)

| # | Item | What to check |
|---|---|---|
| 1 | Intent match | Does the page satisfy the primary keyword's dominant intent and every user need in the research note? |
| 2 | Answer-first | Quick answer near the top; question H2s followed by 40–60 word direct answers |
| 3 | Information gain | Contains the research note's "information gain" items; better than generic content |
| 4 | NYC specificity | Real NYC details (rules, building types, areas, logistics) that are correct and sourced |
| 5 | Fact accuracy | Every number/law/price matches the research note and its source |
| 6 | Uniqueness | Not a reworded copy of another page on this site; sections marked VARY really vary |
| 7 | On-page SEO | Title/meta quality and length, H1, keyword use natural, headings logical |
| 8 | Internal links | Contextual links relevant, descriptive anchors, hub + related pages linked, nothing broken |
| 9 | Readability | Short paragraphs, plain language, no filler/banned phrases, scannable |
| 10 | Conversion | Clear CTA, form/phone reachable, honest tone |
| 11 | Schema | Correct types, matches visible content (FAQ only if visible), dates real |
| 12 | Conversion | Offer bar, hero CTA, form placement, inline CTAs, final CTA per `playbook/conversion.md`; offers worded exactly as config; no dead ends |

## Automatic FAIL (any one = page fails, regardless of scores)
- Invented business fact (phone, address, license number, years, reviews, ratings, awards, warranty)
- Any `forbidden_terms` word, competitor name used as a target, or link to a sister site
- A price, law or statistic with no source in the research note
- Service or area claimed outside `site.config.yaml` / portfolio scope
- Illustration presented as a real project or team
- Copied text from a ranking competitor (compare with the SERP notes)
- `[OWNER TO CONFIRM]` placeholder while `launch_mode: live`
- Offering or arranging financing; fake urgency/scarcity; offers or conditions not in config
- Targeting an area (title/H1/URL) whose license is not marked in config, or "licensed in <county>" claims on the site
- A process claim (photos, fine/watch/fix grading, estimate contents, repair-first, owner-not-home, same-day,
  permits handled, clean-up, maintenance plans, insurance-claim help, "no pressure") whose
  `process_claims.<key>` is not "yes" — anywhere: body, FAQ, labels, alt text, component defaults
- An offer widened beyond config wording (e.g. "every inspection type is free")
- A service from `scope.services_not_offered` presented as offered

## Patterns that failed most on the first site (check every page for these)
1. Process claims creeping back in softened form ("we explain what is fine and what to watch")
2. Component defaults / shared labels carrying a claim onto many pages (check `CtaBand`, labels, nav, footer)
3. Primary keyword missing from the H1 · meta description > 155 chars
4. A mechanism or "most NYC buildings …" statement with no source in the note
5. The same FAQ question as another page; two pages answering "is it worth it?" the same way
6. No form on hubs/guides/cost pages; no WhatsApp/Call row near the top
7. A photo that shows a different roof type than the page is about; captions naming places
8. Absolute wording where the source says "usually"
9. No NYC-specific content on a material/type page

## Output format
```markdown
# Review — batch <N> — <date>
| URL | Scores 1–12 | Result | Must fix |
|---|---|---|---|
| /services/x/ | 5 4 4 5 5 5 4 4 5 4 5 5 | PASS | — |
| /areas/y/ | 4 3 2 3 5 2 4 4 4 4 4 3 | FIX | Area facts too generic; sections 2–4 near-identical to /areas/z/ |

## Details
### /areas/y/
- Item 3: ... (specific, actionable)
```
The author fixes every FAIL and every item scored below 4, then marks those pages `reviewed` in the registry.
