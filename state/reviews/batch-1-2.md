# Review — batches 1 + 2 (19 pages) — 2026-12-08

Reviewer: independent subagent (I did not write these pages). Inputs: `playbook/review-rubric.md`, `playbook/arabic-kuwait.md` §2/3/7,
`site.config.yaml`, `state/research/*.md` (incl. `_shared-kuwait.md`), page sources, shared components, `dist/` HTML, `state/qa-report.md`
(0 errors), `state/mobile-report.md` (0 errors).

## Summary verdict

**Not ready to mark `reviewed`. 9 of 19 pages FAIL on one automatic-fail rule: a softened process claim.** The wording "the technician
explains, then repairs after your approval / tells you if it is worth it / the decision is yours" appears on 9 pages. It implies
`price_before_work` (explain → approve → start) and `no_pressure` (honest advice, "القرار لك"). Neither is confirmed. The terms note
itself says: "not confirmed → say 'agreed directly with the technician'". This is the same failure as rubric pattern #1 on the first site.
QA does not catch it because none of the exact trigger strings are used.

Everything else is in good shape. All titles are ≤ 60 characters and all meta descriptions ≤ 155. Every H1 contains its registry primary
keyword. FAQ schema matches the visible FAQs. Services not offered are stated plainly and never offered. "24 ساعة" is explained honestly on
almost every page. Safety advice is correct. The content is much more useful than a typical competitor page: symptom → cause → check
tables, a refrigerant-type table, dated price ranges with a basis, and "what to check before calling".

The remaining problems are smaller:
- two titles/descriptions where "24 ساعة" can read as a visit time
- one "nearest technician" phrase that implies a team
- a few facts misquoted from their source, plus one wrong framing of Kigali
- "المكثف" used for both the capacitor and the condenser
- one typo in a table header
- 6 empty card texts on the services hub
- some repetition across pages

## Scores (rubric items 1–12)
| URL | 1 2 3 4 5 6 7 8 9 10 11 12 | Result | Must fix (detail below) |
|---|---|---|---|
| / | 5 5 4 5 4 4 5 4 5 4 5 5 | **FAIL** | M1 (3×), M3 |
| /services/ | 4 4 3 3 5 4 5 4 4 4 5 5 | FIX | M7 (6 empty card texts) |
| /services/ac-repair/ | 5 5 5 4 3 4 5 5 4 4 5 5 | **FAIL** | M1, M2 (title), M4, M5 |
| /services/ac-technician-24-hours/ | 5 5 5 4 3 5 5 4 4 5 5 5 | FIX | S1 (night claim), A3, minor `القرار لك` |
| /services/central-ac-repair/ | 5 5 5 3 4 4 5 4 4 4 5 5 | **FAIL** | M1, M6 (term) |
| /services/ac-maintenance/ | 5 5 4 4 4 3 5 5 4 4 5 5 | **FAIL** | M1 (3×) |
| /services/central-ac-maintenance/ | 5 5 4 3 4 4 5 4 4 4 5 5 | **FAIL** | M1 |
| /services/ac-cleaning/ | 5 5 4 4 4 4 5 4 4 4 5 5 | PASS (minor) | S2 |
| /services/split-ac-repair/ | 5 5 5 3 4 3 5 4 4 4 5 5 | **FAIL** | M1, M2 (description), S5 |
| /services/window-ac-repair/ | 5 5 5 4 3 3 5 4 4 4 5 5 | **FAIL** | M1 (2×), M4, M5 |
| /services/package-unit-repair/ | 5 5 5 3 3 4 5 3 4 4 5 5 | **FAIL** | M1, S3 |
| /services/ac-gas-refill/ | 5 5 5 4 4 4 5 3 5 4 5 5 | **FAIL** | M1 |
| /problems/ | 4 4 3 3 4 3 5 4 4 4 5 5 | FIX | M8 (typo) |
| /problems/ac-not-cooling/ | 5 5 5 4 4 3 5 5 5 4 5 5 | PASS (minor) | S2, S5 |
| /problems/ac-water-leak/ | 5 5 5 3 5 4 5 4 5 4 5 5 | PASS | — |
| /about/ | 4 5 3 2 5 4 5 3 5 4 5 5 | PASS | — |
| /contact/ | 5 5 3 3 5 4 5 4 5 5 5 5 | PASS | — |
| /privacy-policy/ | 5 5 3 2 5 5 5 3 5 4 5 4 | PASS | (A6) |
| /terms/ | 5 5 3 2 5 5 5 3 5 4 5 4 | PASS (minor) | "لفنيينا" (N9) |

Item 4 (Kuwait specificity) is low on utility/legal pages by design; that is fine.

---

## Prioritised fix list

### MUST FIX (blocks `reviewed`)

**M1 — Softened process claims (`price_before_work`, `no_pressure`, findings grading). Automatic fail.** Remove, or ask the owner to
confirm a new `process_claims` key (e.g. `explain_before_work: yes`) and only then keep them. Exact quotes:

| Page | Quote | Problem |
|---|---|---|
| / (answer) | "ويفحص العطل ويصلحه بعد موافقتك" | explain → approve → start = price_before_work |
| / (service card) | "ثم الإصلاح بعد موافقتك" | same |
| / (step 4) | "يشرح لك سبب المشكلة والحل المقترح، ويبدأ العمل بعد موافقتك" | same |
| /services/ac-repair/ (answer) | "ثم يشرح لك سبب العطل ويصلحه بعد موافقتك" | same |
| /services/ac-repair/ (step 5) | "يشرح لك الفني السبب والقطعة المطلوبة، ثم يصلح بعد موافقتك" | same |
| /services/ac-repair/ (FAQ 3) | "يشرح لك الفني إن كان الإصلاح يستحق التكلفة أم لا قبل البدء" | cost advice before start |
| /services/ac-repair/ | "الفني يشرح لك الخيارين بصراحة بعد الفحص، والقرار لك" | honest advice / no pressure |
| /services/central-ac-repair/ | "بعدها يشرح لك الفني العطل والقطعة المطلوبة، ويبدأ بعد موافقتك" | price_before_work |
| /services/central-ac-repair/ | "الفني يشرح لك الخيارين بعد الفحص" | repair-vs-replace advice promise |
| /services/ac-maintenance/ | "والفني يخبرك إن لاحظ قطعة بدأت تضعف، مثل مكثف قراءته أقل من المطلوب، قبل أن تتوقف" | fine/watch/fix grading |
| /services/ac-maintenance/ | "إذا وجد الفني أثناء الصيانة عطلًا يحتاج تصليح، يخبرك به أولًا" | tells you before work |
| /services/ac-maintenance/ | "في نهاية الصيانة يجب أن ترى فرقًا: هواء أقوى… وصوت أهدأ" | outcome promise (soften) |
| /services/central-ac-maintenance/ | "الفني يخبرك بأي قطعة بدأت تضعف قبل تبديلها، والقرار لك" | grading + price-before + no-pressure |
| /services/split-ac-repair/ (answer) | "الفني يفحص في بيتك ويصلح بعد موافقتك" | price_before_work |
| /services/window-ac-repair/ (answer) | "ويخبرك إن كان التصليح يستحق في المكيفات القديمة" | advice promise |
| /services/window-ac-repair/ | "الفني يشرح لك الخيارين بعد الفحص، والقرار لك" | no_pressure |
| /services/package-unit-repair/ | "بعدها يشرح لك العطل والحل، ويبدأ بعد موافقتك" | price_before_work |
| /services/ac-gas-refill/ (last ¶) | "فالفني يشرح لك إن كان الإصلاح يستحق أم التبديل" | advice promise |

Safe replacements: write it as reader advice, which arabic-kuwait.md §3 allows. Examples: "اسأل أي فني عن السبب والقطعة المطلوبة
وسعرها قبل أن يبدأ" / "قارن تكلفة التصليح بسعر مكيف جديد قبل أن تقرر". Or simply delete the sentence. Price wording stays as
"يُتفق عليه مباشرة مع الفني".

**M2 — "24 ساعة" next to "يزورك" can read as a visit time or "within 24 hours".**
- /services/ac-repair/ title: "تصليح مكيفات في الكويت | فني يزورك في البيت 24 ساعة" → "تصليح مكيفات في الكويت | زيارة منزلية والخط 24 ساعة" (49 chars).
- /services/split-ac-repair/ description: "الفني يزورك 24 ساعة: 9808 2881" → "زيارة منزلية والخط يعمل 24 ساعة: 9808 2881".

**M3 — Team/dispatch implication (`partner_teams` unknown).** / FAQ "ما المناطق التي تغطونها؟": "ليصلك الفني الأقرب" → "ليُرتَّب موعد الزيارة".
It implies several technicians dispatched by distance, and hints at speed.

**M4 — Kigali framed as an R-22 rule (factual error).** /services/ac-repair/ and /services/window-ac-repair/ say, inside the R-22 paragraph:
"والكويت صادقت على تعديل كيغالي للتخلص التدريجي من غازات التبريد". Kigali is a **phase-down of HFCs** (e.g. R-410A), not R-22 (an HCFC).
"التخلص التدريجي" also overstates it. Use the correct wording already on /services/ac-gas-refill/: "تعديل كيغالي الذي يقضي بالتخفيض التدريجي
لغازات التبريد ذات الأثر الكبير على المناخ". Or move the sentence out of the R-22 bullet.

**M5 — "R-22 توقف إنتاجه في أسواق كثيرة" has no source.** It appears in the ac-repair FAQ 2, central-ac-repair (last ¶) and window FAQ 1.
T5 covers the US only. Either write "في الولايات المتحدة منذ 2020" or add a Montreal Protocol (UNEP) row to `_shared-kuwait.md`. The same
paragraph is also near-verbatim on ac-repair and window (see S6).

**M6 — "المكثف" is used for two different parts (capacitor and condenser).** A reader cannot tell which one is meant.
Examples:
- /services/central-ac-repair/: the intro says "مروحة المكثف" (condenser fan), while the table says "المكثف والكونتاكتور… يشغلان الكمبروسر" (capacitor).
- /services/ac-maintenance/ steps: "غسيل كويل المكثف" next to "فحص المكثف (الكبستور)".
- /services/package-unit-repair/: "مراوح المكثف، البلاور، المكثف الكهربائي".
- Home alt text "الفلتر والكويل والمكثف والتصريف" and the /problems/ac-not-cooling/ description "المروحة الخارجية والمكثف" are ambiguous.

Rule to apply site-wide:
- **Capacitor** = "المكثف (الكبستور)" at first mention on each page, then "المكثف".
- **Condenser** = "كويل الوحدة الخارجية" / "مروحة الوحدة الخارجية". Never "كويل المكثف" or "مروحة المكثف".

The playbook spells the capacitor "كباستر" while the pages use "كبستور". Pick one, put the other once in brackets, and update `arabic-kuwait.md` §2.

**M7 — /services/: 6 of 10 service cards have an empty `<p></p>`.** The `blurbs` map only covers batch 1. Empty cards: ac-cleaning, split,
central-maintenance, window, package, gas-refill. Add one line each (e.g. gas: "قياس الضغط وإصلاح التسريب قبل التعبئة بالنوع الصحيح").
Better: make an empty blurb a QA warning.

**M8 — Typo, /problems/ table header:** "أوقف وتصل بفني إذا" → "أوقف المكيف واتصل بفني إذا".

### SHOULD FIX (accuracy and sourcing; rubric items 4/5/8)

- **S1 — Unsourced claims about Kuwait or our own volume** (rubric pattern 4):
  - 24h H2 "لماذا تزيد أعطال المكيفات في الليل والصيف؟", "ولا تنخفض حرارة الليل كثيرًا", "لذلك تأتي كثير من مكالمات الليل بعد يوم حار جدًا". Night-time failures and our call volume have no source. Change the H2 to "…في الصيف؟" and phrase the rest with "قد".
  - Also fix the 24h research note: it says "Kuwait 50 °C+ nights", which is wrong. K1 is a daytime record.
  - 24h "المكثف (الكبستور) يضعف مع الحرارة": add a source to T8 (manufacturer page on heat and capacitor failure) or soften it.
  - central-maintenance "أكثر أعطال الصيف تبدأ هنا" (electrical) → "كثير من أعطال الصيف تبدأ هنا".
  - package "السبب الأول" and "أشهر شكوى هي فصل الوحدة في الظهر" → "من أشهر…".
  - not-cooling "أكثر شكوى في صيف الكويت" → "من أكثر الشكاوى".
  - ac-repair "أكثر ما نراه" and "هذا من أكثر الأسئلة التي تصلنا", central "هذه أكثر شكوى نسمعها": these imply a track record. Use neutral "أكثر الأعطال شيوعًا".
  - Prevalence claims with no note: split "الأكثر انتشارًا في شقق وبيوت الكويت"; window "منتشرًا في البيوت القديمة والملاحق وغرف الخدم"; package "كثير من البيوت والفلل… تعتمد على وحدات باكج… الوحدة الواحدة قد تبرد طابقًا"; central-maintenance and /problems/ "من مايو حتى أكتوبر". Add a source or soften to "في كثير من البيوت".
- **S2 — T1 misquoted (rubric pattern 8).** The source says "every ~2 weeks, **more often** in dusty places". The pages say "كل أسبوعين تقريبًا **في الأماكن المغبرة**" on home, not-cooling, ac-cleaning ("كما تنصح… دايكن للأماكن المغبرة") and the ac-maintenance FAQ. The /services/ac-maintenance/ body has it right: copy that wording.
- **S3 — 46 °C overstated.** K2 is an *average* daily high ≈ 46 °C.
  - package FAQ "في الظهر تتجاوز الحرارة الخارجية 46 درجة في أواخر يوليو" → "يصل متوسط الحرارة العظمى إلى نحو 46 درجة". The page body already says this, so the page is currently inconsistent.
  - ac-repair "في صيف تتجاوز فيه الحرارة 46 درجة في المتوسط" is garbled; use the same fix.
- **S4 — /problems/: "72%… وهذا يعني أن المكيف يعمل بأقصى طاقته بالضبط حين تكون الحرارة أعلى".** A share of peak electricity does not mean units run at full capacity. Rephrase as "التكييف هو أكبر حمل على الكهرباء وقت الذروة".
- **S5 — FAQ overlap between pages (rubric pattern 5):**
  - split FAQ "لماذا يشتغل السبليت ولا يبرد؟" overlaps the whole /problems/ac-not-cooling/ page and its FAQ 2, with almost the same cause list. Make it split-specific (inverter error codes / outdoor fan) and link to the guide.
  - ac-repair FAQ "هل تصلحون مكيفات الشباك القديمة؟" duplicates window FAQ "هل يستحق مكيف الشباك القديم التصليح؟". Replace it (e.g. "هل تصلحون المكيف الكونسيلد والكاسيت؟").
  - Inside a page, an H2 repeats a FAQ almost word for word on: central (thermostat; uneven rooms; the vent-closing ¶ = FAQ 3), window (worth repairing; dripping), package (noon trip), gas (R-types), not-cooling (noon). Use those FAQ slots for the registry's secondary questions instead.
- **S6 — Copied blocks across pages (uniqueness):**
  - The R-22 + Kigali + 67% bullet set is near-identical on ac-repair and window.
  - "الفني يشرح لك الخيارين بعد الفحص، والقرار لك" appears on 2 pages (it goes anyway under M1).
  - "اضبط الثرموستات على 24 درجة بدل 18… حتى 30% حسب مختص نقلت عنه كويت تايمز" appears on 3 pages (ac-maintenance, central-maintenance, package). It also mixes a 6 °C change with a "2–3 °C → 30%" stat, which reads as more than the source says.
  - "67% من كهرباء البيوت" appears on 6 pages; "5–15%" on 6; "ثماني عواصف" on 3. Keep each stat on its 1–2 most relevant pages and vary the rest.
- **S7 — Visit-fee row.** "زيارة وفحص 5–10 د.ك" is in 8 price tables, including the home page. It is labelled as a market range, but `visit_fee` is blank and readers may take it as our fee. Rename it "رسوم زيارة لدى شركات السوق" and keep it only on pages where it helps (home + ac-repair).
- **S8 — Internal links.** /services/package-unit-repair/ (4 inbound) and /services/ac-gas-refill/ (5) are the weakest pages. The footer `slice(0, 8)` drops exactly these two. The home services grid shows only 4 services. Raise the footer limit to 10, or add a link from the home price table ("تعبئة فريون سبليت" → gas page) and from /services/central-ac-repair/ body → package.
- **S9 — Inconsistent thermostat tip:** central "أقل بدرجتين على الأقل", split "بثلاث درجات على الأقل", not-cooling "22–24 درجة". Pick one; none of them is in a note.
- **S10 — /services/ac-maintenance/ price H2 "كم تكلف صيانة المكيف؟" has no maintenance price.** Say "لم نجد سعرًا منشورًا لصيانة شاملة؛ هذه أقرب البنود" (the same honest pattern as the capacitor note on ac-repair). Its FAQ "كم مكيفًا يصونه الفني في الزيارة الواحدة؟" does not answer the question: replace it.

### NICE TO HAVE (Arabic polish, wording)

- **N1 Grammar (accusative).** "تحتاج فني الآن؟" (Page aside, every page) → "تحتاج فنيًّا الآن؟"; "اطلب فني لمكيف لا يبرد / اطلب فني في أي ساعة" → "اطلب فنيًّا…"; "اطلب فني" (StickyBar) → "اطلب فنيًّا". Construct forms ("اطلب فني تكييف") are fine. "ضع وعاء" (water-leak ×3, 24h table) → "ضع وعاءً".
- **N2 Illogical sentence, 24h:** "إذا كان عندك أكثر من مكيف، لا ترفع حرارة البيت كله بتشغيل كل شيء على أقل درجة؛ ركّز على غرفة واحدة." → "إذا كان عندك مكيف آخر يعمل، لا تشغّله على أقل درجة لتعويض البيت كله؛ ركّز التبريد في غرفة واحدة وأغلق بابها."
- **N3 ac-repair intro:** "يعني توقف المكيف بيتًا لا يُحتمل خلال ساعات" → "فإن توقف المكيف يجعل البيت لا يُحتمل خلال ساعات".
- **N4 window FAQ 1 broken parallel structure:** "إذا كان العطل في المكثف أو الثرموستات أو مفتاح التشغيل أو تنظيف" → "…أو مفتاح التشغيل، أو كان المكيف يحتاج تنظيفًا فقط".
- **N5 Consistent terms:** "باكيج" (services hub, ac-repair, 24h) vs "باكج" (package page, playbook) → use "باكج". "رمان بلي" vs "البيرنغ" (central-maintenance) → "رمان بلي (البيرنغ)" once, then one form. Tanween: "صوتاً عالياً"/"دائماً" (split and not-cooling FAQ) vs "صوتًا/فورًا" elsewhere → unify on "ـًا".
- **N6 Dialect inside MSA:** "إذا كان طايح أرجعه" (24h) → "إذا كان القاطع قد فصل (طاح) فأرجعه"; CtaBand "المكيف وقف الآن؟" → "توقف". Keeping search words like "يطيح" is fine when explained once.
- **N7** contact "استعد الفني أفضل" → "استعد الفني بشكل أفضل". Services hub intro "اختيار الخدمة الصحيحة يوفر وقتك…" is filler: start with the table instead.
- **N8** window "غرف الخدم" → "الملاحق وغرف العمالة المنزلية" (more neutral). "ربع إلى نصف إنش" → add "(نحو 6–12 ملم)".
- **N9** terms "ليست صورًا لأعمالنا أو لفنيينا" implies several technicians → "ليست صورًا لأعمالنا أو لبيوت عملائنا".
- **N10** `Updated.astro` prints "المعلومات من مصادر مذكورة في الصفحة" on contact/privacy/terms/services hub, where no sources are given. Show it only on content pages. Also consider an Arabic date ("8 ديسمبر 2026") instead of ISO, per arabic-kuwait.md §2.

### Safety wording (all correct; small additions)
- A1 ac-repair "ما تستطيع فعله قبل وصول الفني" step 3 (filter wash): add "بعد إطفاء المكيف" (ac-maintenance already does).
- A2 water-leak "أطفئ المكيف إذا كان الماء قريبًا من مقبس": add "من القاطع، ولا تلمس مقبسًا مبللًا".
- A3 24h FAQ 3 "وإن لم يناسبك فالقرار لك": delete (no-pressure tone; it adds nothing).
- A4 gas step "التفريغ… عند الحاجة": after opening the circuit for a leak repair, vacuuming is standard. Write "بعد أي فتح للدورة" instead of "عند الحاجة".
- A5 Optional: home "نخبرك بما يحتاجه الفني للوصول إلى الوحدات" and "ومعه أدوات الفحص مثل ساعات قياس الضغط" are mild process/equipment claims. They are low risk, but you could rephrase them as "اذكر لنا…".
- A6 privacy: Cloudflare hosting and "no analytics" are in the note, and no tracking scripts were found in `dist/`. OK. Owner review is still pending, as the note says.

---

## Per-page check tables
Checks: 1 Truth · 2 Unconfirmed claims · 3 Not-offered services · 4 Arabic · 5 SEO · 6 Usefulness · 7 Safety.

### / (home)
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS* | 53.9° (K1), 67%/72% (K3), 5–15% (T2), ≈8 storms (K6) all traced. Governorate area lists are correct but have no source in home.md | Add PACI/governorate source to home.md; S2 "كل أسبوعين… في الأماكن المغبرة" |
| 2 | **FAIL** | "ويصلحه بعد موافقتك" · "ثم الإصلاح بعد موافقتك" · "ويبدأ العمل بعد موافقتك" · "ليصلك الفني الأقرب" | M1, M3; S7 visit-fee row |
| 3 | PASS | "لا نبيع مكيفات أو قطعًا منفصلة، ولا نصلح الغسالات أو الثلاجات أو مكيفات السيارات" | — |
| 4 | PASS* | Natural; "الكبستور" vs alt "الفلتر والكويل والمكثف" ambiguous | M6 |
| 5 | PASS | Title 57, desc 127, H1 has "فني تكييف الكويت"; FAQ unique | S8 links to package/gas |
| 6 | PASS | Symptom router, stats with sources, 4 checks before calling, price table | — |
| 7 | PASS | Breaker reset once; capacitor charge; burning smell → breaker off | — |

### /services/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS | Scope list matches config | — |
| 2 | PASS | "نتفق معك على موعد" | — |
| 3 | PASS | "ما لا نقدمه" section lists all 5 excluded items | — |
| 4 | PASS* | "وحدات باكيج" | N5 |
| 5 | PASS | Title 54, desc 135, H1 has primary keyword | — |
| 6 | **FAIL** | 6 cards with empty `<p></p>`; intro "اختيار الخدمة الصحيحة يوفر وقتك…" is filler | M7, N7 |
| 7 | n/a | — | — |

### /services/ac-repair/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | **FAIL** | "كيغالي للتخلص التدريجي من غازات التبريد" (R-22 context); "R-22 الذي توقف إنتاجه في أسواق كثيرة"; "تتجاوز فيه الحرارة 46 درجة في المتوسط" | M4, M5, S3 |
| 2 | **FAIL** | answer + step 5 "يصلح بعد موافقتك"; FAQ "قبل البدء"; "بصراحة… والقرار لك"; title "فني يزورك في البيت 24 ساعة" | M1, M2 |
| 3 | PASS | — | — |
| 4 | PASS* | "يعني توقف المكيف بيتًا لا يُحتمل"; capacitor = "مكثف (كبستور)" OK | N3, M6 |
| 5 | PASS* | Desc 139, H1 OK; FAQ 3 duplicates window | S5 |
| 6 | PASS | Symptom/cause/check table; repair vs replace; honest "no published capacitor price" | S1 "أكثر ما نراه" |
| 7 | PASS | Frozen coil: cooling off, fan on; capacitor charge; breaker twice → leave off | A1 |

### /services/ac-technician-24-hours/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | FIX | 17,540 MW (K5), 72% (K3), 46 °C (K2) OK; "لماذا تزيد أعطال المكيفات في الليل"; "تأتي كثير من مكالمات الليل" have no source | S1 |
| 2 | PASS* | Best "24h" handling on the site: "لا نعد بوقت وصول ثابت" · "لا نذكر رقمًا لا نضمنه". Minor: "وإن لم يناسبك فالقرار لك" | A3 |
| 3 | PASS | — | — |
| 4 | FIX | "لا ترفع حرارة البيت كله بتشغيل كل شيء على أقل درجة" (illogical); "إذا كان طايح" | N2, N6 |
| 5 | PASS | Title 51, desc 134, H1 OK | — |
| 6 | PASS | "First 10 minutes" + keep-cool list + night table: real information gain | — |
| 7 | PASS | Burning smell → breaker, no restart; frozen pipes → fan only | — |

### /services/central-ac-repair/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS* | Prices traced; "أقل بدرجتين على الأقل" and the thermostat-in-sun cue are not in the note; "أسواق كثيرة" | S9, M5 |
| 2 | **FAIL** | "ويبدأ بعد موافقتك"; "الفني يشرح لك الخيارين بعد الفحص" | M1 |
| 3 | PASS | — | — |
| 4 | **FAIL** | "مروحة المكثف" (condenser) vs "المكثف والكونتاكتور… يشغلان الكمبروسر" (capacitor) on the same page | M6 |
| 5 | PASS | Title 51, desc 141, H1 OK | — |
| 6 | PASS* | Part/symptom table, thermostat test. Vent-closing ¶ repeats FAQ 3; two H2 = FAQ; "أكثر شكوى نسمعها" | S5, S1 |
| 7 | PASS | — | — |

### /services/ac-maintenance/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS* | T1/T2/T4/K3/K4/K6 traced; FAQ 1 misquotes T1; "24 بدل 18" next to the "2–3 °C → 30%" stat | S2, S6 |
| 2 | **FAIL** | "يخبرك إن لاحظ قطعة بدأت تضعف… قبل أن تتوقف"; "يخبرك به أولًا"; "يجب أن ترى فرقًا" | M1 |
| 3 | PASS | No contracts offered | — |
| 4 | PASS* | "كويل المكثف" next to "المكثف (الكبستور)" | M6 |
| 5 | PASS | Title 46, desc 139, H1 OK | — |
| 6 | FIX | Price H2 has no maintenance price; FAQ 4 non-answer; DIY filter steps also on cleaning page | S10 |
| 7 | PASS | "أطفئ المكيف من الريموت ثم من القاطع"; no spraying the PCB | — |

### /services/central-ac-maintenance/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | FIX | "أكثر أعطال الصيف تبدأ هنا"; "من مايو حتى أكتوبر دون توقف" have no source; monthly filter (energy.gov) OK | S1 |
| 2 | **FAIL** | "الفني يخبرك بأي قطعة بدأت تضعف قبل تبديلها، والقرار لك" | M1 |
| 3 | PASS | — | — |
| 4 | PASS* | "البيرنغ" vs "رمان بلي" elsewhere; "كويل المكثف" | N5, M6 |
| 5 | PASS | Title 49, desc 140, H1 OK; FAQs distinct from ac-maintenance | — |
| 6 | PASS | Component table with "why it matters" is strong | S6 thermostat repeat |
| 7 | PASS | — | — |

### /services/ac-cleaning/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS* | "كما تنصح الشركات المصنعة مثل دايكن للأماكن المغبرة" misquotes T1 | S2 |
| 2 | PASS | Method steps ("تغطية الجدار والأرض") describe the cleaning method, not a clean-up promise | — |
| 3 | PASS | — | — |
| 4 | PASS* | "كويل المكثف" | M6 |
| 5 | PASS | Title 48, desc 136, H1 OK | — |
| 6 | PASS | In place vs removal table; per-type section; prep checklist | — |
| 7 | PASS | Low-pressure water; no water on PCB; dry on fan after wash | — |

### /services/split-ac-repair/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS* | "الأكثر انتشارًا في شقق وبيوت الكويت" and "بثلاث درجات على الأقل" not in note | S1, S9 |
| 2 | **FAIL** | "ويصلح بعد موافقتك"; description "الفني يزورك 24 ساعة" | M1, M2 |
| 3 | PASS | — | — |
| 4 | PASS* | "صوتاً عالياً"; description "اللوحة والمكثف" ambiguous | N5, M6 |
| 5 | FIX | FAQ 1 overlaps /problems/ac-not-cooling/ | S5 |
| 6 | PASS | Part table, noise → meaning list, inverter note, "what to send" | — |
| 7 | PASS | Capacitor charge; switch off on hum | — |

### /services/window-ac-repair/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | **FAIL** | Kigali in R-22 bullet; "أسواق كثيرة"; T13 tilt ¼–½ inch OK | M4, M5 |
| 2 | **FAIL** | answer "ويخبرك إن كان التصليح يستحق"; "يشرح لك الخيارين… والقرار لك" | M1 |
| 3 | PASS | "إذا قررت التبديل" gives advice only, no selling | — |
| 4 | FIX | FAQ 1 "…أو مفتاح التشغيل أو تنظيف"; "غرف الخدم" | N4, N8 |
| 5 | PASS* | Title 47, desc 142, H1 OK; H2 "أسعار مرتبطة" vague; 2 H2 = FAQ | S5 |
| 6 | PASS* | Good mistakes list; R-22 block copied from ac-repair | S6 |
| 7 | PASS | Wait before restart; towel; no water on switches | — |

### /services/package-unit-repair/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | FIX | FAQ "تتجاوز الحرارة الخارجية 46 درجة"; "السبب الأول"; "كثير من البيوت والفلل… تعتمد على وحدات باكج" | S3, S1 |
| 2 | **FAIL** | "ويبدأ بعد موافقتك" | M1 |
| 3 | PASS | — | — |
| 4 | PASS* | Uses "المكثف الكهربائي" to disambiguate, but "مراوح المكثف" is in the same sentence | M6 |
| 5 | PASS | Title 49, desc 145, H1 OK; only 4 inbound links | S8 |
| 6 | PASS | Package vs split-duct table; noon-trip mechanism (T12, K2, T8) | — |
| 7 | PASS | No repeated restarts; roof access | — |

### /services/ac-gas-refill/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS | T5/T6/T9/T10/T11 traced; Kigali framed correctly here | — |
| 2 | **FAIL** | "فالفني يشرح لك إن كان الإصلاح يستحق أم التبديل" | M1 |
| 3 | PASS | No selling of gas/parts | — |
| 4 | PASS | Clear; "القاعدة الذهبية" fine | — |
| 5 | PASS | Title 48, desc 139, H1 OK; 5 inbound | S8 |
| 6 | PASS | Best page: "questions to ask any technician" is real information gain | — |
| 7 | PASS* | "التفريغ… عند الحاجة" | A4 |

### /problems/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | FIX | "72%… يعني أن المكيف يعمل بأقصى طاقته"; "من مايو إلى أكتوبر" | S4, S1 |
| 2 | PASS | — | — |
| 3 | PASS | — | — |
| 4 | **FAIL** | "أوقف وتصل بفني إذا" | M8 |
| 5 | PASS | Title 50, desc 137, H1 OK | — |
| 6 | PASS* | Thin until more guides exist; symptom table + safety rules are useful | — |
| 7 | PASS | Correct safety list | — |

### /problems/ac-not-cooling/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS* | T1 misquote; "أكثر شكوى في صيف الكويت" | S2, S1 |
| 2 | PASS | — | — |
| 3 | PASS | — | — |
| 4 | PASS* | "دائماً"; description "المروحة الخارجية والمكثف" ambiguous | N5, M6 |
| 5 | PASS | Title 41, desc 148, H1 OK | — |
| 6 | PASS | Ordered cause table with "who fixes it"; noon physics; T7 ton definition | — |
| 7 | PASS | Frozen coil handling correct; switch off on hum | — |

### /problems/ac-water-leak/
| # | Result | Quote | Fix |
|---|---|---|---|
| 1 | PASS | T3/T4/T9/T13 traced | — |
| 2 | PASS | — | — |
| 3 | PASS | — | — |
| 4 | PASS* | "ضع وعاء" | N1 |
| 5 | PASS | Title 40, desc 144, H1 OK | — |
| 6 | PASS | Cause/sign/type table; ceiling water for central | — |
| 7 | PASS* | — | A2 |

### /about/, /contact/, /privacy-policy/, /terms/
| Page | 1 | 2 | 3 | 4 | 5 | 6 | 7 | Notes |
|---|---|---|---|---|---|---|---|---|
| /about/ | PASS | PASS (no years/team/licence) | PASS | PASS | PASS (38/132) | PASS | n/a | Honest "how we write" section is good |
| /contact/ | PASS | PASS | PASS | PASS* | PASS (49/128, H1 has "رقم فني تكييف") | PASS | n/a | N7 |
| /privacy-policy/ | PASS | PASS | n/a | PASS | PASS (33/109) | PASS | n/a | Owner review pending (note) |
| /terms/ | PASS | PASS* | n/a | PASS | PASS (34/114) | PASS | n/a | N9 "لفنيينا"; "لسنا وكيلًا معتمدًا" is fine (negation, not the forbidden term) |

### Shared components / layout
| Component | Result | Note |
|---|---|---|
| Page.astro aside / hero-trust | PASS | Only confirmed facts ("الخط يعمل 24 ساعة", "الفني يزورك في البيت", types). Grammar: "تحتاج فني الآن؟" (N1) |
| CtaBand | PASS | No default text (props required) |
| EstimateForm | PASS | 1-step, no phone field, no offer text; select options are fine |
| OfferBar | PASS | Config `offer_bar_items` only |
| Footer | PASS* | "الصور توضيحية وليست صورًا لأعمالنا" good; `slice(0,8)` hides package + gas (S8) |
| HeroCta / StickyBar | PASS | "اتصل الآن" is a CTA, not an arrival promise; StickyBar "اطلب فني" (N1) |
| Updated | FIX (minor) | "المعلومات من مصادر مذكورة في الصفحة" on pages without sources (N10) |
| schema.ts | PASS | HVACBusiness, 24/7 hours (confirmed), no rating/review; FAQ schema = visible FAQ |

## What could not be verified
- That the market price ranges are still current (sources were viewed by the author on 2026-12-08; I did not re-fetch them).
- Rendering and RTL behaviour beyond the QA and mobile reports (both 0 errors).
- Stock images were checked only through their alt text (all marked توضيحية). I did not look at the pixels.
