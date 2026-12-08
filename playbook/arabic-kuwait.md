# Arabic · RTL · Kuwait rules (kit v3-ar) — read with `lessons-learned.md`

The NYC kit was English/LTR/New York. Everything below overrides the NYC wording in the other playbook files
wherever they disagree (e.g. "NYC specifics" = "Kuwait specifics", "$" = "د.ك", "DOB" = Kuwait authorities).

## 1. Technical: language, direction, domain
- `<html lang="ar-KW" dir="rtl">` on every page. `og:locale` = `ar_KW`. No hreflang until an English version exists
  (then `ar-KW` ↔ `en-KW` + `x-default`).
- **IDN domain.** Display form `فني-تكييف-الكويت.net`; technical form (punycode) `xn-----dtdkc7kcpdjp6ardag.net`.
  Canonical, sitemap `<loc>`, robots `Sitemap:` and `og:url` ALL use the punycode form (one consistent string;
  Google shows the Arabic form in results anyway). `site.domain_ascii` in config; QA compares against it.
- **Slugs are Latin** (`/services/ac-repair/`) — decision D-03: no percent-encoding mismatches between canonical,
  sitemap and links, short WhatsApp-shareable URLs; the Arabic keyword is already in the domain, title, H1 and body.
- Text direction inside RTL: phone numbers, prices with Latin digits, brand names and URLs are wrapped in
  `<bdi>` or `<span dir="ltr">` so "9808 2881" never renders reversed. Use `font-variant-numeric: tabular-nums` in tables.
- Use CSS logical properties only (`margin-inline-start`, `padding-inline`, `inset-inline-end`, `text-align: start`).
  Never `left/right` for layout. Icons that point (arrows, chevrons) are mirrored with `[dir=rtl] .icon-arrow{transform:scaleX(-1)}`;
  icons that are not directional (phone, WhatsApp, check) are never mirrored.
- **RTL overflow is on the LEFT.** An element sticking out of a 375 px phone makes `scrollWidth` grow just like LTR,
  but the offending element has a negative `left`. `scripts/mobile-check.mjs` checks both sides.
- Fonts: Arabic-capable, self-hosted (@fontsource), subset `arabic` + `latin`, `font-display: swap`, max 2 families.
  Arabic needs a larger size and taller line-height than Latin: body ≥ 17 px, line-height 1.8–1.9; headings 1.35–1.5.
  Never letter-spacing on Arabic (it breaks letter joining). No italics for Arabic (use weight or colour).

## 2. Writing Arabic that reads easily and converts
- Modern Standard Arabic (فصحى مبسطة), short sentences (≤ 20 words), paragraphs ≤ 45 words (QA `long-paragraph` uses
  Arabic word counts). Start with the answer.
- Kuwait trade words people actually search — use them, and explain once in brackets where needed:
  سبليت (split), شباك/وندو (window), سنترال/مركزي (central), وحدات/باكج (package units), دكت (duct), كونسيلد (concealed),
  فريون (refrigerant gas), كمبروسر/كباس (compressor), كباستر (capacitor), ثرموستات, كويل (coil), طن (cooling ton).
- Spelling variants (فني/فنى، صيانة/صيانه، مركزي/مركزى، سبليت/سبلت) are the SAME keyword for Google's matching; write the
  correct form in headings and let variants appear naturally once in body/FAQ — never stuff misspellings.
- Banned filler (Arabic AI clichés): "لا تبحث بعد الآن", "في عالمنا المتسارع", "نحن الأفضل", "رقم 1", "الأرخص في الكويت",
  "خدمة لا مثيل لها", "نضمن لك", "بكل احترافية ودقة متناهية", "فريق من الخبراء المعتمدين" (unless config confirms).
- Numbers: Western digits (0–9) everywhere (prices, tons, temperatures, phone). Currency: "د.ك" after the number
  ("15–25 د.ك"). Dates: "ديسمبر 2026" (Gregorian month names used in Kuwait).
- Headings: question H2s in the words people search ("لماذا المكيف لا يبرد؟"), then a 40–60 word direct answer.
- Tone: helpful technician, honest trade-offs (when a cheap fix is enough, when replacing is wiser). No fear selling.

## 3. Claims in Arabic (QA `unconfirmed-claim` patterns — keep in sync with `scripts/qa-check.mjs`)
Not allowed unless the matching `process_claims` key is "yes":
| Key | Arabic wording that triggers it |
|---|---|
| free_diagnosis | فحص مجاني، كشف مجاني، معاينة مجانية، الفحص مجانا |
| same_day_service | في نفس اليوم، نفس اليوم، خلال ساعة، نصلك خلال |
| repair_warranty | ضمان على التصليح، كفالة، ضمان لمدة، مع الضمان |
| original_parts | قطع غيار أصلية، قطع أصلية، قطع وكالة |
| price_before_work | نخبرك بالسعر قبل، السعر قبل البدء، بدون رسوم مخفية |
| cleanup_included | ننظف المكان بعد |
| maintenance_contracts | عقود صيانة، عقد صيانة سنوي |
| no_pressure | بدون ضغط، بلا إلزام |
| (offers empty) | مجاني/مجانا (for our services), خصم، عرض خاص، أرخص سعر |
Allowed now (owner "yes"): زيارة منزلية / الفني يأتي إلى بيتك · نعمل 24 ساعة / على مدار الساعة · جميع أنواع المكيفات وجميع الأعطال.
Advice to the reader is fine ("اطلب من أي فني أن يخبرك بالسعر قبل البدء") when it cannot be read as our promise.

## 4. Kuwait specifics (each page needs ≥ 2, sourced — replaces "NYC specifics")
Good sources: Kuwait Meteorological Department (met.gov.kw), Ministry of Electricity, Water & Renewable Energy (mew.gov.kw),
KISR (kisr.edu.kw), PACI (paci.gov.kw), Environment Public Authority (epa.org.kw), Kuwait News Agency KUNA (kuna.net.kw),
Kuwait Times / Arab Times / Al-Qabas for dated news, manufacturer manuals for maintenance intervals, Montreal Protocol /
UNEP for refrigerant phase-out. Cues: extreme summer heat and dust storms; summer peak electricity load and outages; AC
share of household electricity; villas vs apartments; roof-mounted package units and central systems in villas;
refrigerant rules (R22 phase-out); salty humid coastal air (corrosion) in seaside areas.

## 5. Prices (KWD)
Kuwait has no official price list. Use several current public sources (competitor price pages, classified listings,
news), give a RANGE, the month researched and what changes it. Never present a range as our price. If sources are
too thin, say "يختلف السعر حسب …" and give factors without numbers.

## 6. Images (owner stock previews)
- `images-source/` holds the owner's 21 Adobe Stock previews (file names `240_F_<id>`). They are watermark-free
  previews licensed for comps only: **license each used image in full resolution before launch** (STATUS blocker).
  The ID in the file name finds the image on Adobe Stock.
- Previews are only 240 px tall → never show one larger than ~400 px wide. Use them in collages, small tiles and
  duotone backgrounds (`scripts/make-images.py`), with text in HTML (not baked into the image) so it stays sharp and indexable.
- Some photos show US-style houses (lawns, siding). Use them only cropped to the AC unit, never as "a home in Kuwait".
- Captions/alt describe what is visible ("فني يقيس ضغط الفريون بساعات القياس"), never "our technician" or a place.

## 7. Form (owner: 1-step)
One screen: problem/service (select) · area (select, 6 governorates + other) · name (optional) → "أرسل على واتساب".
No phone field (WhatsApp shows the number). Message: greeting, service, area, name, "أُرسلت من: <domain><path>".
