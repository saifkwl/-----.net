# Conversion playbook — turn visitors into WhatsApp estimate requests

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


Goal: every page makes it easy and attractive to send a WhatsApp estimate request, using only true
offers and claims. Offers and trust wording come from `site.config.yaml` (`offers`, `business.trust_statement`,
`lead_capture.response_time`) — never hard-code different wording.

## 1. The offer stack (always read from config — never copy wording from this file)
1. `offers.free_estimate` → "Free written estimate"
2. `offers.free_inspection` → "Free roof inspection"
3. `offers.first_client_discount` (+ `offers.offer_fine_print`)
4. `business.trust_statement` (exact wording)
5. `business.years_in_business`, `business.warranty_terms` — exact wording, only if filled
6. License numbers — only if `business.display_license_numbers` is true (footer via `<TrustLine />`)
`offer_bar_items` gives the order for the offer bar.

Use them consistently, everywhere. Do not add conditions, deadlines or extra offers the config doesn't
contain, and **never widen an offer**: "Free roof inspection" does not mean "every inspection type is free"
unless config says so (lesson A2). Show each offer once in the offer bar and once in the form — not a
third time as hero chips (lesson C9).

## 2. Where conversion elements go (every page)
| Element | Placement | Notes |
|---|---|---|
| Offer bar | Very top of every page, one line | "Free estimate · Free roof inspection · New clients save 10%" |
| Hero CTA row (`HeroCta.astro`) | Directly under the H1 / quick answer on EVERY page (hubs, guides, cost, areas, FAQ too) — inside the first mobile screen, above any hero photo | WhatsApp + Call buttons; Call first on urgent pages (leak, emergency). QA `no-hero-cta`, mobile-check `cta-below-fold` |
| WhatsApp estimate form | Hero on home/money pages, and near the end of EVERY content page incl. hubs, guides, cost and FAQ | Section 3. QA `no-form` |
| Inline CTA | After the first major section and after the cost table | One sentence + button, matched to the section ("Want a price for your roof? Get a free estimate on WhatsApp") |
| Sticky mobile bar (`StickyBar.astro`) | All pages, ≤ 980 px | [WhatsApp] [Call] [Free estimate → `#estimate` on the same page] — ≥ 44 px (60 px used). Emergency site: Call first |
| Trust strip | ONE trust row under the hero (not two) | Items from config only: trust statement, offers, years, warranty, areas |
| FAQ conversion answers | FAQ on money pages | "Is the estimate free?" "Do you charge for inspections?" "How does the 10% new-client discount work?" "Can I see proof of insurance?" — answers straight from config |
| Final CTA (`CtaBand.astro`) | End of every page | No dead ends. `title` + `text` written per page from config facts — the component has NO default text (lesson A3) |

## 3. WhatsApp estimate form (2 steps, ~30 seconds)
**Step 1 — the job** (big tappable chips, no typing): service needed (this site's services) · property type
(house / brownstone-rowhouse / co-op-condo / multi-family) · area (from `service_areas`, plus "Other") ·
urgency (emergency / this week / this month / just pricing).
**Step 2 — contact**: name · phone · optional: ZIP, roof type, short description, "I can send photos".
Button: **"Get My Free Estimate on WhatsApp"**. Under it: "Takes 30 seconds · No obligation · New clients
save 10%" + privacy link. If `response_time` is set, show it; otherwise say nothing about speed.

On submit build this message, `encodeURIComponent` it, open `https://wa.me/<whatsapp digits>?text=...`:
```
Hi! I'd like a FREE estimate.
Service: {service} | Property: {type} | Area: {area} {zip}
Urgency: {urgency}
Name: {name} | Phone: {phone}
Details: {details}
New-client 10% discount: yes
Sent from: {domain}{page path}
```
"Sent from" tells the owner which of the 8 sites and which page produced the lead.
Rules: progress indicator ("Step 1 of 2"), keep answers if the user goes back, validate phone format
gently, works with JavaScript only for the form (everything else static), accessible labels and errors.
If `business.whatsapp` is empty: show the message preview + "WhatsApp number not configured yet" and
never open a chat. Direct WhatsApp buttons (without the form) open a short prefilled message:
"Hi, I'd like a free roof estimate ({domain}{path})".

## 4. Copy that converts (allowed words)
- Action CTAs: "Get My Free Estimate", "Book a Free Roof Inspection" (only if `offers.free_inspection`),
  "Send Photos on WhatsApp", "Claim <first_client_discount>", "Talk to a Roofer Now" (only if phone set).
- Benefit language that needs NO confirmation: free written estimate / free inspection (as config words
  them), no obligation, researched price ranges, local NYC + nearby areas from `service_areas`,
  `business.trust_statement`, years and warranty exactly as config.
- **Process claims need the owner's "yes"** in `site.config.yaml → process_claims` before they appear
  anywhere (page text, FAQ, labels, alt text, schema). This was the #1 reason pages failed review on the
  first site (lesson A1). Keys: `photos_of_findings` · `findings_graded` (fine/watch/fix) ·
  `written_estimate_contents` · `repair_before_replace` · `inspect_without_owner` · `work_agreed_in_writing` ·
  `same_day_service` · `cleanup_included` · `permits_handled` · `maintenance_plans` · `insurance_claim_help` ·
  `no_pressure`. Not "yes" → do not write it, not even softened ("we usually…"). QA `unconfirmed-claim`.
- Advice to the reader is fine ("ask any roofer for a written estimate that lists materials"), but word it
  so it cannot be read as our promise.
- Reassurance microcopy next to buttons: "No obligation", "Takes 30 seconds", "We reply on WhatsApp",
  "Your details are only used for your estimate".
- Specificity converts better than hype: "Flat roof replacement for Brooklyn rowhouses — typical range
  $X–$Y (researched Dec 2026)".
- Headlines: lead with the outcome + place ("A dry, solid roof in Queens — get a free estimate today").
- Emergency site: call first, short sentences, "What to do right now" steps before the form.
- Inspection site: the free inspection IS the hero offer; explain what the inspection covers. On "roof
  inspection cost" pages, show researched market prices as context and state plainly that ours is free.

## 5. Never write (trust killers and legal risks)
- Fake urgency/scarcity: "only 2 slots left", countdown timers, "offer ends tonight" (no deadline exists)
- Unprovable superlatives: "#1", "best in NYC", "top-rated", "guaranteed lowest price"
- Response-time or completion promises that `response_time` doesn't contain ("we arrive in 30 minutes",
  "we tell you when to expect it", "this week")
- Any process claim whose `process_claims` key is not "yes" (section 4)
- A service listed in `scope.services_not_offered`, even as "ask us about it"
- Warranty, years in business, review stars, awards, certifications that config doesn't contain
- "Licensed in [county]" without that license number in config
- **"Financing available" / arranging loans** — NYC tells consumers that home improvement contractors
  are not allowed to arrange or offer home improvement loan financing
  (https://www.nyc.gov/assets/dca/downloads/pdf/consumers/Home-Improvement-Contractor-Tips.pdf)
- Any name in `forbidden_terms`

## 6. Page-type conversion notes
- **Home**: offer stack + form in hero; service cards each with a CTA; "How it works" in 3 steps built ONLY
  from config facts (e.g. Send details on WhatsApp → Free inspection / free written estimate → New clients
  save 10% on the work). Every extra step detail needs a `process_claims` yes.
- **Service (money)**: price table → inline CTA directly under it; "Signs you need this" → CTA.
- **Cost pages**: highest intent — form right after the price table; "Get your exact price free".
- **Area pages**: local proof (real local facts), area-specific CTA ("Free roof inspection in Scarsdale").
- **Guides & hubs**: HeroCta at the top, soft CTA mid-article ("Not sure? Send us photos on WhatsApp"),
  the estimate form near the end, final CTA. Hubs/guides without a form failed review on the first site.
- **Urgent pages** (leak, emergency, storm): Call button first and primary; short "what to do now" steps
  before the form.

## 7. Measuring (lightweight)
- Every WhatsApp link carries `Sent from: domain + path`, so the owner can count leads per site/page.
- Cloudflare Web Analytics for traffic (owner turns it on). No heavy tracking scripts.
- QA errors: `no-conversion-path`, `no-form`, `no-hero-cta`, `unconfirmed-claim`. Mobile check errors:
  `cta-below-fold`, `no-sticky-bar`, `form-flow` (`scripts/mobile-check.mjs`).
