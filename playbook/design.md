# Design rules — unique, creative, fast, accessible

> **Kuwait Arabic kit v3-ar:** this file was written for the NYC roofing sites. On this site read it with
> `playbook/arabic-kuwait.md`, which wins where they differ: Arabic/RTL, Kuwait instead of NYC ("NYC specifics" =
> "Kuwait specifics", DOB/DCWP = Kuwait authorities, $ = د.ك), AC services instead of roofing, **1-step** WhatsApp form,
> no offers (config `offers` is empty), punycode canonical host, Latin slugs.


## 1. Direction
- Start from this domain's row in `portfolio.md` §5 (concept, palette idea, type feel, signature element).
  Refine it, but the site must stay clearly different from the other sites in the portfolio.
- Write the final system in `state/design-system.md`: palette (hex + usage), fonts, type scale,
  spacing scale, radius, shadows, component list, layout patterns, motion rules.

## 2. "Not ordinary" — what that means in practice
- A signature visual idea used consistently (see portfolio): custom SVG illustrations, diagrams,
  patterns — not stock-photo hero + three icon cards.
- Distinctive typography: a characterful display font paired with a highly readable text font
  (self-hosted via @fontsource, max 2 families, `font-display: swap`). Avoid the default Inter/Roboto
  look for headings.
- Purposeful layouts that vary by page type: asymmetric hero, editorial sections, data-rich tables,
  timelines, before/after splits, diagrams. Do not reuse one section stack for every page.
- Useful visual components that also serve SEO/AEO: quick-answer box, key-facts panel, cost tables,
  comparison tables, step timelines, checklists, leak/roof-layer diagrams, FAQ (`<details>`).
- Micro-interactions in CSS only (hover, focus, subtle reveal), respecting `prefers-reduced-motion`.

## 3. Conversion
- Above the fold on mobile and desktop: clear H1, one-line value statement, call + WhatsApp buttons,
  short estimate form or a button to it.
- Sticky mobile action bar (Call · WhatsApp · Estimate). Emergency site: call button dominant.
- Trust only from real facts (config): `business.trust_statement`, license numbers, offers, service areas,
  warranty terms, process steps only where `process_claims` is "yes". No fake badges, ratings or review widgets.
- Copy the tested components from `playbook/reference/src/components/` (HeroCta, StickyBar, CtaBand,
  InlineCta, Form, EstimateForm, Link, Photo, Faq, Icon) and restyle them — keep their logic.

## 4. Estimate form and conversion elements
Follow `playbook/conversion.md` (offer bar, hero CTA, 2-step WhatsApp form, inline CTAs, sticky mobile bar,
trust strip, final CTA). The tested form logic is `playbook/reference/src/components/EstimateForm.astro`;
design its look (chips, steps, buttons) to match the site's concept — big tap targets, clear focus states,
high-contrast primary button. The form is the only JavaScript island; everything else is static HTML/CSS.

## 5. Images
- Until real images exist: SVG/CSS illustrations and diagrams that fit the design concept.
- For every needed photo add an entry to `state/image-briefs.md`:
  `filename · page · size (px) · alt text · generation prompt (style consistent with the design) · status`.
  The owner generates them (e.g. in Gemini, one image per new chat) and uploads to `public/images/`.
- Illustrative/AI images are never captioned or implied as the company's real projects or team.
- Use `astro:assets` `<Image>`/`<Picture>`: AVIF/WebP, explicit width/height, `loading="lazy"` below the
  fold, hero `loading="eager"` + `fetchpriority="high"`. Keep hero images ≤ 200 KB.

## 6. Performance budget (Core Web Vitals)
- LCP < 2.5 s, CLS < 0.1, INP < 200 ms on mobile.
- Total JS on content pages ≈ 0 (form island only on pages that show the form).
- CSS: one stylesheet, critical styles inlined by Astro; no CSS frameworks shipped unused.
- Fonts: preload the main heading font; subset to Latin.
- No third-party scripts except optional Cloudflare Web Analytics.

## 7. Accessibility (WCAG 2.2 AA)
- Colour contrast ≥ 4.5:1 for text — also logo/brand variants on dark footers (lesson C10); visible focus
  styles; skip link; semantic landmarks (`header`, `nav`, `main`, `footer`); buttons are buttons, links are
  links; form errors announced.
- Check layouts at 360/375 px, 768 px, 1024 px, 1280 px, 1536 px.

## 8. Mobile rules (9 real bugs from the first site — see `playbook/lessons-learned.md` §C)
Copy the layout rules from `playbook/reference/src/styles/mobile-fixes.css` into the site's CSS on day one.
1. No horizontal scroll at 375 px: every grid uses `minmax(0, 1fr)`; long links wrap; tables sit in
   `.table-wrap` or stack as cards (`.data.stack` + `data-label`).
2. First screen on a phone (≤ 812 px tall): H1 + short answer + WhatsApp/Call row. Hero photos come AFTER
   the CTA row and are max 220 px high.
3. Tap targets ≥ 44 px: buttons, chips, footer links, contact links, menu items, FAQ summaries.
4. Sticky bar on every page ≤ 980 px; the page has bottom padding so the bar never hides content.
5. Estimate form: step 2 scrolls into view and focuses the name field; `scroll-margin-top` clears the
   sticky header.
6. Desktop nav fits on ONE line (≈ 6 links); below that width a menu button + a visible Call link.
   The mobile menu also has a WhatsApp button.
7. One trust row in the hero, not two; offers not repeated 3 times.
8. Decoration (arcs, connectors) hides on phones; content never hides.
9. Trim vertical spacing on phones.
**Check:** `node scripts/mobile-check.mjs` (part of `npm run qa`) — 0 errors. It opens every page at
375 × 812 and reports overflow, CTA below the fold, missing sticky bar, form step-2 problems and small tap
targets. Before launch also open home, one hub, one money page and the estimate page at 375, 768 and 1280 px
and look at them (screenshots), because a script cannot judge taste.
