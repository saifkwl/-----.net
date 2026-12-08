#!/usr/bin/env node
/**
 * mobile-check.mjs — real-browser mobile check of the built site (dist/). Kit v2.
 *
 * Why: on the first live site a design review found 9 mobile bugs that the HTML QA could not see
 * (footer 48 px wider than the screen, CTA pushed below a photo, 30 px tap targets, missing sticky bar …).
 * This script opens every page at 375 × 812 in Chromium and checks the things that broke.
 *
 * Usage:   node scripts/mobile-check.mjs [--dist dist] [--no-fail]
 * Usually: part of `npm run qa` (= astro build && node scripts/qa-check.mjs && node scripts/mobile-check.mjs)
 * Needs:   playwright (pre-installed in Claude Code cloud sessions). If it is missing, the script
 *          prints a notice and exits 0 — then do the checks by hand (playbook/design.md §8).
 * Writes:  state/mobile-report.md
 *
 * Errors:  horizontal overflow · no WhatsApp/Call/form inside the first screen · no sticky action bar
 *          · estimate form step 2 does not open / scroll into view
 * Warnings: tap targets < 44 px (buttons, nav, footer links, chips, summary) · console errors
 */
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { createRequire } from 'node:module';

const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf(n); return i >= 0 ? argv[i + 1] : d; };
const ROOT = process.cwd();
const DIST = path.resolve(ROOT, arg('--dist', 'dist'));
const NO_FAIL = argv.includes('--no-fail');
const W = 375, H = 812;

let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); }
catch { try { ({ chromium } = await import('playwright')); } catch { /* none */ } }
if (!chromium) { console.log('mobile-check: playwright not available — skipped (check 375 px by hand, playbook/design.md §8).'); process.exit(0); }
if (!fs.existsSync(DIST)) { console.error('mobile-check: dist/ not found — run astro build first.'); process.exit(1); }

// ---- tiny static server for dist/
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.woff2': 'font/woff2', '.ico': 'image/x-icon',
  '.json': 'application/json', '.xml': 'application/xml', '.txt': 'text/plain', '.webmanifest': 'application/manifest+json' };
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  let f = path.join(DIST, p);
  if (p.endsWith('/')) f = path.join(f, 'index.html');
  if (!f.startsWith(DIST) || !fs.existsSync(f)) { res.writeHead(404); return res.end('not found'); }
  res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${server.address().port}`;

const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
const pagesList = walk(DIST).filter((f) => f.endsWith('index.html'))
  .map((f) => '/' + path.relative(DIST, f).split(path.sep).join('/').replace(/index\.html$/, ''))
  .sort();
const UTILITY = /^\/(privacy-policy|terms|accessibility|thank-you)\/$/;

const errors = []; const warnings = [];
const E = (code, page, detail) => errors.push({ code, page, detail });
const Wn = (code, page, detail) => warnings.push({ code, page, detail });

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
let formTested = false;
for (const p of pagesList) {
  const page = await ctx.newPage();
  const consoleErrors = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 120)); });
  page.on('pageerror', (e) => consoleErrors.push(String(e.message).slice(0, 120)));
  // block external requests (fonts/analytics) so the check is offline and fast
  await page.route(/^https?:\/\/(?!127\.0\.0\.1)/, (r) => r.abort());
  await page.goto(BASE + p, { waitUntil: 'load' });
  await page.waitForTimeout(150);

  const r = await page.evaluate(({ W, H }) => {
    const out = {};
    const doc = document.documentElement;
    out.scrollWidth = Math.max(doc.scrollWidth, document.body.scrollWidth);
    // RTL (kit v3-ar): content that sticks out on the LEFT does not add scrollWidth in some engines — check it directly
    out.leftOverflow = [...document.querySelectorAll('main *, header *, footer *')].filter((el) => { const b = el.getBoundingClientRect(); if (b.left >= -1 || b.width === 0) return false; let a = el.parentElement; while (a && a !== document.body) { if (/(auto|scroll|hidden)/.test(getComputedStyle(a).overflowX)) return false; a = a.parentElement; } return true; }).slice(0, 3).map((el) => `${el.tagName.toLowerCase()}.${String(el.className || '').trim().split(/\s+/).join('.')} (left ${Math.round(el.getBoundingClientRect().left)}px)`);
    if (out.scrollWidth > W + 1) {
      // widest offenders (not inside an element that scrolls on purpose, e.g. a table wrapper)
      const offenders = [];
      for (const el of document.querySelectorAll('body *')) {
        const b = el.getBoundingClientRect();
        if (b.right > W + 1 && b.width > 0) {
          let a = el.parentElement; let scrolls = false;
          while (a && a !== document.body) { const s = getComputedStyle(a); if (/(auto|scroll|hidden)/.test(s.overflowX)) { scrolls = true; break; } a = a.parentElement; }
          if (!scrolls) offenders.push(`${el.tagName.toLowerCase()}${el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : ''} (right ${Math.round(b.right)}px)`);
        }
      }
      out.offenders = offenders.slice(0, 4);
    }
    const main = document.querySelector('main') || document.body;
    const sel = 'a[href^="https://wa.me"], a[href^="https://api.whatsapp.com"], a[href^="tel:"], form';
    const first = [...main.querySelectorAll(sel)].find((el) => { const b = el.getBoundingClientRect(); return b.width > 0 && b.height > 0; });
    out.firstActionTop = first ? Math.round(first.getBoundingClientRect().top + window.scrollY) : null;
    // sticky action bar: a fixed/sticky element at the bottom with a WhatsApp or tel link
    out.sticky = [...document.querySelectorAll('body *')].some((el) => {
      const s = getComputedStyle(el); if (s.position !== 'fixed' && s.position !== 'sticky') return false;
      const b = el.getBoundingClientRect(); if (b.height === 0 || b.bottom < H - 2) return false;
      return !!el.querySelector('a[href^="https://wa.me"], a[href^="tel:"]');
    });
    const small = [];
    for (const el of document.querySelectorAll('button, summary, select, input:not([type=radio]):not([type=checkbox]):not([type=hidden]), textarea, header a, nav a, footer a, .btn, label')) {
      const b = el.getBoundingClientRect(); const s = getComputedStyle(el);
      if (b.width === 0 || b.height === 0 || s.visibility === 'hidden') continue;
      if (el.closest('[aria-label*="readcrumb"], .crumbs, .breadcrumb')) continue; // breadcrumbs are inline text links
      if (b.height < 44 - 0.5) small.push(`${el.tagName.toLowerCase()} "${(el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 24)}" ${Math.round(b.height)}px`);
    }
    out.small = small;
    out.hasForm = !!document.querySelector('form.estimate-form, main form');
    // RTL phone order (kit v3-ar, lesson F9): "9808 2881" with a normal space renders as "2881 9808" in Arabic text.
    out.phoneReversed = [];
    const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      const m = /(\d{4})[\s\u00A0](\d{4})/.exec(n.textContent || ''); if (!m) continue;
      const rg = document.createRange();
      rg.setStart(n, m.index); rg.setEnd(n, m.index + 4); const a = rg.getBoundingClientRect();
      rg.setStart(n, m.index + 5); rg.setEnd(n, m.index + 9); const c = rg.getBoundingClientRect();
      if (a.width && c.width && Math.abs(a.top - c.top) < 4 && a.left > c.left) out.phoneReversed.push(m[0]);
    }
    return out;
  }, { W, H });

  if (r.leftOverflow && r.leftOverflow.length) E('overflow-left', p, `elements stick out on the left (RTL): ${r.leftOverflow.join(', ')}`);
  if (r.phoneReversed && r.phoneReversed.length) E('phone-reversed', p, `phone number shows reversed in RTL text: ${r.phoneReversed.slice(0, 2).join(', ')} — use a no-break space (U+00A0) between the digit groups or <bdi dir="ltr">`);
  if (r.scrollWidth > W + 1) E('overflow', p, `page is ${r.scrollWidth}px wide at ${W}px — ${(r.offenders || []).join(', ') || 'find the wide element'}`);
  if (!UTILITY.test(p) && !p.startsWith('/404')) {
    if (r.firstActionTop === null) E('no-action', p, 'no WhatsApp/Call link or form in <main>');
    else if (r.firstActionTop > H) E('cta-below-fold', p, `first WhatsApp/Call/form starts at ${r.firstActionTop}px — must be inside the first screen (${H}px); put the CTA row above hero photos`);
  }
  if (!r.sticky && !p.startsWith('/404')) E('no-sticky-bar', p, 'no fixed bottom bar with WhatsApp/Call at 375px');
  if (r.small.length) Wn('tap-target', p, `${r.small.length} tap targets < 44px, e.g. ${r.small.slice(0, 3).join(' · ')}`);
  if (consoleErrors.length) Wn('console', p, consoleErrors.slice(0, 2).join(' | '));

  // form flow once: 1-step form submit → WhatsApp message with page line
  if (!formTested && r.hasForm) {
    formTested = true;
    try {
      const ok = await page.evaluate(async () => {
        // 1-step form (kit v3-ar): choose both selects, submit → window.open(wa.me …) with the page attribution line
        const form = document.querySelector('form.estimate-form') || document.querySelector('main form');
        if (!form) return 'no form';
        let opened = '';
        window.open = (u) => { opened = String(u); return null; };
        const pre = form.querySelector('.ef-preview pre');
        for (const s of form.querySelectorAll('select')) if (s.options.length > 1) s.selectedIndex = 1;
        const btn = form.querySelector('button[type=submit]');
        if (!btn) return 'no submit button';
        if (form.querySelector('[data-step="2"]')) return 'form has a step 2 — Kuwait kit uses a 1-step form (playbook/arabic-kuwait.md §7)';
        btn.click();
        await new Promise((r) => setTimeout(r, 300));
        const text = opened ? decodeURIComponent(opened.split('text=')[1] || '') : (pre?.textContent || '');
        if (!text) return 'submit did not open WhatsApp or show the preview';
        if (!/أُرسلت من/.test(text)) return 'WhatsApp message has no "أُرسلت من" page line';
        return 'ok';
      });
      if (ok !== 'ok') E('form-flow', p, ok);
    } catch (e) { Wn('form-flow', p, `could not test the form: ${String(e.message).slice(0, 80)}`); }
  }
  await page.close();
}
await browser.close();
server.close();

const mdEsc = (s) => String(s).replace(/\|/g, '\\|');
const table = (l) => l.length ? ['| Check | Page | Detail |', '|---|---|---|', ...l.map((x) => `| ${x.code} | ${x.page} | ${mdEsc(x.detail)} |`)].join('\n') : '_None._';
fs.mkdirSync(path.join(ROOT, 'state'), { recursive: true });
fs.writeFileSync(path.join(ROOT, 'state', 'mobile-report.md'), `# Mobile report (${W}×${H}, Chromium)

Generated: ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC · pages: ${pagesList.length}

**Result: ${errors.length} error(s), ${warnings.length} warning(s)**

## Errors
${table(errors)}

## Warnings
${table(warnings)}
`);
console.log(`Mobile check — pages: ${pagesList.length} · errors: ${errors.length} · warnings: ${warnings.length}`);
for (const e of errors.slice(0, 20)) console.log(`  ERROR [${e.code}] ${e.page} — ${e.detail}`);
console.log('Report: state/mobile-report.md');
process.exit(errors.length && !NO_FAIL ? 1 : 0);
