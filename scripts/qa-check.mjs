#!/usr/bin/env node
/**
 * qa-check.mjs — offline SEO + indexing QA for the built site (dist/). Zero dependencies.
 *
 * Usage:   node scripts/qa-check.mjs [--dist dist] [--no-fail]
 * Usually: npm run qa   (= astro build && node scripts/qa-check.mjs)
 *
 * Writes:  state/qa-report.md   (errors, warnings, summary)
 *          state/link-graph.csv (per page: depth, inbound links, words, unique-content ratio ...)
 * Exit 1 when there are errors (unless --no-fail).
 *
 * Checks: title / meta description / H1 / canonical / robots / lang / viewport / favicon / OG,
 * JSON-LD validity, image alt + dimensions, internal links (broken, trailing slash, http), orphans,
 * inbound link counts (total + contextual), click depth, sitemap <-> pages reconciliation,
 * robots.txt, _headers pages.dev noindex, 404 page, thin + near-duplicate content,
 * placeholders, forbidden terms, links to sister sites, registry <-> dist consistency.
 *
 * Kit v2 (lessons from the first live site, 2026-12):
 *  - meta description > 155 chars = error; primary keyword missing from H1 = error
 *  - every content page (incl. hubs, guides, cost) needs an estimate <form> (no-form) and a WhatsApp/Call
 *    action before the first <h2> (no-hero-cta)
 *  - unconfirmed process claims (photos, fine/watch/fix grading, same-day, "we handle permits" …) are errors
 *    unless site.config.yaml process_claims.<key> is "yes"; response-time promises need lead_capture.response_time
 *  - services listed in scope.services_not_offered must not be offered ("we offer drone inspections")
 *  - the same FAQ question on several pages (FAQPage schema) = warning, 3+ pages = error
 *  - money pages (service/cost/area/comparison) under 700 words = error, under 900 = warning
 *  - content pages with no Kuwait place name = warning (no-kuwait-content). Kit v3-ar: Arabic claims, Unicode words, punycode domain
 */
import fs from 'node:fs';
import path from 'node:path';

// ---------------------------------------------------------------- args & config
const argv = process.argv.slice(2);
const arg = (name, def) => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : def; };
const ROOT = process.cwd();
const DIST = path.resolve(ROOT, arg('--dist', 'dist'));
const NO_FAIL = argv.includes('--no-fail');
const STATE = path.join(ROOT, 'state');

const LIMITS = {
  titleMax: 60, titleMin: 20, descMax: 155, descMin: 70, moneyMinError: 700, moneyMinWarn: 900,
  minInbound: 3, maxDepth: 3, thinWords: 300,
  dupError: 0.6, dupWarn: 0.4, uniqueError: 0.3, uniqueWarn: 0.5, shingle: 5,
};
const UTILITY_PATHS = [/^\/(privacy-policy|terms|contact|thank-you|free-estimate|accessibility|about)\/$/];
const NOINDEX_OK = [/^\/404(\.html|\/)?$/, /^\/thank-you\/$/];
const PLACEHOLDERS = [/\[OWNER TO CONFIRM\]/i, /lorem ipsum/i, /\bTODO\b/, /\bTBD\b/, /\bXXX-XXX/i, /example\.nyc/i];

if (!fs.existsSync(DIST)) {
  console.error(`dist folder not found at ${DIST}. Run "astro build" first (npm run qa does both).`);
  process.exit(1);
}

/** Minimal YAML reader for site.config.yaml: nested maps + scalar lists + inline [a, b] lists. */
function readYaml(file) {
  const out = {};
  if (!fs.existsSync(file)) return out;
  const stack = [{ indent: -1, obj: out }];
  let lastKey = null; let lastParent = null;
  const scalar = (v) => {
    v = v.trim();
    if (v.startsWith('[') && v.endsWith(']')) {
      return v.slice(1, -1).split(',').map((s) => scalar(s)).filter((s) => s !== '');
    }
    if ((v.startsWith('"') && v.endsWith('"')) || (v.startsWith("'") && v.endsWith("'"))) return v.slice(1, -1);
    if (v === 'true') return true; if (v === 'false') return false;
    if (/^-?\d+(\.\d+)?$/.test(v)) return Number(v);
    return v;
  };
  const stripComment = (line) => {
    let q = null;
    for (let i = 0; i < line.length; i++) {
      const c = line[i];
      if (q) { if (c === q) q = null; continue; }
      if (c === '"' || c === "'") { q = c; continue; }
      if (c === '#' && (i === 0 || /\s/.test(line[i - 1]))) return line.slice(0, i);
    }
    return line;
  };
  for (const rawLine of fs.readFileSync(file, 'utf8').split(/\r?\n/)) {
    const line = stripComment(rawLine).replace(/\s+$/, '');
    if (!line.trim()) continue;
    const indent = line.match(/^ */)[0].length;
    const t = line.trim();
    while (stack.length > 1 && indent <= stack[stack.length - 1].indent) stack.pop();
    const parent = stack[stack.length - 1].obj;
    if (t.startsWith('- ')) {
      if (lastParent && lastKey) {
        if (!Array.isArray(lastParent[lastKey])) lastParent[lastKey] = [];
        lastParent[lastKey].push(scalar(t.slice(2)));
      }
      continue;
    }
    const m = t.match(/^([A-Za-z0-9_\-]+):\s*(.*)$/);
    if (!m) continue;
    const [, key, val] = m;
    if (val === '') { parent[key] = {}; stack.push({ indent, obj: parent[key] }); lastKey = key; lastParent = parent; }
    else { parent[key] = scalar(val); lastKey = key; lastParent = parent; }
  }
  // empty maps that received list items were converted above; empty maps with nothing stay {}
  return out;
}

const cfg = readYaml(path.join(ROOT, 'site.config.yaml'));
const DOMAIN = String(cfg?.site?.domain_ascii || cfg?.site?.domain || '').replace(/^https?:\/\//, '').replace(/^www\./, '').replace(/\/$/, '');
const LIVE = String(cfg?.site?.launch_mode || 'preview') === 'live';
const ORIGIN = `https://${DOMAIN}`;
const FORBIDDEN = (Array.isArray(cfg?.business?.forbidden_terms) ? cfg.business.forbidden_terms : []).filter(Boolean);
let SISTERS = [];
const portfolioFile = path.join(ROOT, 'portfolio.md');
if (fs.existsSync(portfolioFile)) {
  SISTERS = [...new Set(fs.readFileSync(portfolioFile, 'utf8').toLowerCase().match(/\b[a-z0-9-]+\.(?:nyc|com|net|kw)\b/g) || [])]
    .filter((d) => d !== DOMAIN.toLowerCase());
}

// Kuwait kit v3-ar: no license gate (business.licenses is empty; no county licensing like NYC).
const LICENSES = (cfg?.business?.licenses && typeof cfg.business.licenses === 'object') ? cfg.business.licenses : {};
const MUST_SHOW = []; const DISPLAY = false; const realNumber = () => false; const GATED_PLACES = []; const ALL_CORE = []; const LIC_CFG = {};
const areasFile = path.join(ROOT, 'keywords', 'areas.csv');
/** Arabic normalisation (playbook/arabic-kuwait.md §2): harakat/tatweel out, alef/ya/ta-marbuta/hamza seats unified, Arabic digits → Western. */
const normAr = (t) => String(t || '').toLowerCase()
  .replace(/[\u064B-\u065F\u0670\u0640]/g, '')
  .replace(/[\u0660-\u0669]/g, (d) => String(d.charCodeAt(0) - 0x0660))
  .replace(/[\u06F0-\u06F9]/g, (d) => String(d.charCodeAt(0) - 0x06F0))
  .replace(/[أإآٱ]/g, 'ا').replace(/ى/g, 'ي').replace(/ة/g, 'ه').replace(/ؤ/g, 'و').replace(/ئ/g, 'ي');
const KW_PLACES = fs.existsSync(areasFile) ? fs.readFileSync(areasFile, 'utf8').trim().split(/\r?\n/).slice(1)
  .map((l) => l.split(',')).filter((c) => c[4] === 'core').map((c) => normAr(c[0])).filter(Boolean) : [];
const BANNED = [
  { re: /(أرخص سعر|الأرخص في الكويت|ارخص سعر|رقم ?1 في الكويت|الأفضل في الكويت|افضل شركة في الكويت|أفضل فني في الكويت)/, level: 'W', why: 'unprovable superlative (Arabic)' },
  { re: /(لفترة محدودة|العرض ينتهي|فقط اليوم|آخر فرصة|الأماكن محدودة)/, level: 'W', why: 'fake urgency / scarcity (Arabic)' },
  { re: /(الوكيل المعتمد|وكيل معتمد ل|مركز الصيانة المعتمد|الوكيل الرسمي)/, level: 'E', why: 'claims to be a brand agent / authorised centre' },
  { re: /(تقسيط|بالتقسيط|تمويل)/, level: 'E', why: 'financing offer not in config' },
];

// Process / policy claims that need the owner's "yes" in site.config.yaml → process_claims.<key>.
// (Most failed reviews on the first site were these: plausible, but never confirmed by the owner.)
const CLAIMS = (cfg?.process_claims && typeof cfg.process_claims === 'object') ? cfg.process_claims : {};
const yes = (k) => String(CLAIMS[k] ?? '').trim().toLowerCase() === 'yes';
const CLAIM_RULES = [
  { key: 'free_diagnosis', re: /(فحص مجاني|كشف مجاني|معاينة مجانية|الفحص مجان|الكشف مجان|زيارة مجانية|بدون رسوم (زيارة|كشف|فحص))/ },
  { key: 'visit_fee', re: /(رسوم الزيارة|سعر الزيارة|الكشف ب ?\d)\s*(عندنا|لدينا)/ },
  { key: 'same_day_service', re: /(في نفس اليوم|بنفس اليوم|خلال ساعة|نصلك خلال|نصل خلال|خلال \d+ ?(دقيقة|دقائق|ساعة|ساعات)|وصول سريع|نصل فورا|نصل فورًا)/ },
  { key: 'repair_warranty', re: /(ضمان|كفالة|مكفول|مضمون)/ },
  { key: 'original_parts', re: /(قطع غيار أصلية|قطع غيار اصلية|قطع أصلية|قطع اصلية|قطع وكالة)/ },
  { key: 'price_before_work', re: /(بعد موافقتك|بموافقتك|نخبرك بالسعر قبل|السعر قبل البدء|بدون رسوم مخفية|لا رسوم مخفية|سعر ثابت)/ },
  { key: 'cleanup_included', re: /(ننظف المكان|نترك المكان نظيف|تنظيف المكان بعد)/ },
  { key: 'maintenance_contracts', re: /(عقود صيانة|عقد صيانة سنوي|عقد صيانه)/ },
  { key: 'no_pressure', re: /(القرار لك|القرار قرارك|بدون ضغط|بلا ضغط|بلا إلزام|بدون إلزام|دون إلزام)/ },
];
const OFFERS = (cfg?.offers && typeof cfg.offers === 'object') ? cfg.offers : {};
const OFFER_RE = /(مجاني|مجانا|مجانًا|مجانية|خصم|عرض خاص|عروض خاصة|هدية مع)/;
const RESPONSE_TIME = String(cfg?.lead_capture?.response_time || '').trim();
const RESPONSE_RE_EN = /\b(we|our (crew|team|roofers?)|a roofer) (will )?(arrive|respond|reply|be there|be on site|call (you )?back)\b[^.]{0,30}\b(within|in under|in) \d+\s*(min|minutes|hours?|hrs?)\b|\bwithin \d+\s*(min|minutes|hours?)\b/i;
const RESPONSE_RE = /(نرد خلال|يرد خلال|نتصل بك خلال|نصلك خلال|يصلك الفني خلال)\s*\d*/;
const NOT_OFFERED_AR = /(?<!لا )(نصلح|نقدم|نوفر|نبيع|نصلّح)[^.،]{0,40}(مكيفات السيارات|تكييف السيارات|كهرباء المنازل)/;
const NOT_OFFERED = (Array.isArray(cfg?.scope?.services_not_offered) ? cfg.scope.services_not_offered : []).filter(Boolean);
const hasKuwaitPlace = (t) => { const n = normAr(t); return n.includes('الكويت') || KW_PLACES.some((pl) => n.includes(pl)); };

// ---------------------------------------------------------------- results
const errors = []; const warnings = []; const infos = [];
const E = (code, page, detail) => errors.push({ code, page, detail });
const W = (code, page, detail) => warnings.push({ code, page, detail });

if (!DOMAIN || DOMAIN === 'example.nyc') E('config', '-', 'site.domain is not set in site.config.yaml');

// ---------------------------------------------------------------- helpers
function walk(dir) {
  const out = [];
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) out.push(...walk(p)); else out.push(p);
  }
  return out;
}
const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', '#39': "'", mdash: '—', ndash: '–', rsquo: '’', lsquo: '‘', rdquo: '”', ldquo: '“', hellip: '…' };
const decode = (s) => s.replace(/&(#x[0-9a-f]+|#\d+|[a-z0-9]+);/gi, (m, g) => {
  if (g[0] === '#') { const n = g[1].toLowerCase() === 'x' ? parseInt(g.slice(2), 16) : parseInt(g.slice(1), 10); return Number.isFinite(n) ? String.fromCodePoint(n) : m; }
  return ENT[g.toLowerCase()] ?? m;
});
function attrs(tagInner) {
  const a = {}; const re = /([^\s=/>"']+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g; let m;
  while ((m = re.exec(tagInner))) a[m[1].toLowerCase()] = decode(m[2] ?? m[3] ?? m[4] ?? '');
  return a;
}
function tags(html, name) {
  const re = new RegExp(`<${name}\\b([^>]*)>`, 'gi'); const out = []; let m;
  while ((m = re.exec(html))) out.push({ ...attrs(m[1]), __index: m.index });
  return out;
}
const stripTags = (h) => decode(h
  .replace(/<script\b[\s\S]*?<\/script>/gi, ' ').replace(/<style\b[\s\S]*?<\/style>/gi, ' ')
  .replace(/<svg\b[\s\S]*?<\/svg>/gi, ' ').replace(/<template\b[\s\S]*?<\/template>/gi, ' ')
  .replace(/<!--[\s\S]*?-->/g, ' ').replace(/<[^>]+>/g, ' ')).replace(/\s+/g, ' ').trim();
const words = (t) => (t.match(/[\p{L}\p{N}][\p{L}\p{N}\p{M}’'%\-]*/gu) || []).length;
const pathFromFile = (f) => {
  const rel = path.relative(DIST, f).split(path.sep).join('/');
  if (rel === 'index.html') return '/';
  if (rel.endsWith('/index.html')) return '/' + rel.slice(0, -'index.html'.length);
  return '/' + rel;
};
function fileForPath(p) {
  const clean = decodeURIComponent(p.split('#')[0].split('?')[0]);
  if (clean.endsWith('/')) return path.join(DIST, clean, 'index.html');
  return path.join(DIST, clean);
}
const isNoindexOk = (p) => NOINDEX_OK.some((r) => r.test(p));
const isUtility = (p) => UTILITY_PATHS.some((r) => r.test(p)) || p.startsWith('/404');
function hostOf(u) { try { return new URL(u).hostname.toLowerCase().replace(/^www\./, ''); } catch { return ''; } }

// ---------------------------------------------------------------- parse pages
const allFiles = walk(DIST);
const htmlFiles = allFiles.filter((f) => f.endsWith('.html') && !/(^|[\\/])google[0-9a-f]+\.html$/.test(f)); // skip Search Console verification files
const pages = new Map();

for (const f of htmlFiles) {
  const p = pathFromFile(f);
  const html = fs.readFileSync(f, 'utf8');
  const head = (html.match(/<head\b[\s\S]*?<\/head>/i) || [''])[0];
  const titles = [...html.matchAll(/<title\b[^>]*>([\s\S]*?)<\/title>/gi)].map((m) => decode(m[1]).replace(/\s+/g, ' ').trim());
  const metas = tags(head, 'meta'); const links = tags(head, 'link');
  const metaBy = (k, v) => metas.find((m) => (m[k] || '').toLowerCase() === v);
  const mainM = html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/i);
  const bodyM = html.match(/<body\b[^>]*>([\s\S]*?)<\/body>/i);
  const mainHtml = mainM ? mainM[1] : (bodyM ? bodyM[1] : html);
  const mainStart = mainM ? mainM.index : -1; const mainEnd = mainM ? mainM.index + mainM[0].length : -1;
  const text = stripTags(mainHtml);
  const ld = []; const faqQs = [];
  for (const m of html.matchAll(/<script\b[^>]*type\s*=\s*["']application\/ld\+json["'][^>]*>([\s\S]*?)<\/script>/gi)) {
    try {
      const j = JSON.parse(m[1]);
      const collect = (o) => { if (!o || typeof o !== 'object') return; if (Array.isArray(o)) return o.forEach(collect);
        if (o['@type']) ld.push(...[].concat(o['@type'])); if (o['@graph']) collect(o['@graph']);
        if ([].concat(o['@type'] || []).includes('Question') && o.name) faqQs.push(String(o.name));
        if (o.mainEntity) collect(o.mainEntity); };
      collect(j);
    } catch (e) { E('schema-invalid', p, `JSON-LD does not parse: ${String(e.message).slice(0, 80)}`); }
  }
  const anchors = tags(html, 'a').map((a) => ({ href: a.href, rel: a.rel || '', inMain: mainStart >= 0 && a.__index > mainStart && a.__index < mainEnd }));
  pages.set(p, {
    p, file: f, html, titles,
    title: titles[0] || '',
    desc: (metaBy('name', 'description') || {}).content || '',
    robots: ((metaBy('name', 'robots') || {}).content || '').toLowerCase(),
    canonicals: links.filter((l) => (l.rel || '').toLowerCase().split(/\s+/).includes('canonical')).map((l) => l.href),
    ogUrl: (metaBy('property', 'og:url') || {}).content || '',
    ogImage: (metaBy('property', 'og:image') || {}).content || '',
    viewport: !!metaBy('name', 'viewport'),
    icon: links.some((l) => (l.rel || '').toLowerCase().split(/\s+/).includes('icon')),
    lang: (html.match(/<html\b[^>]*\blang\s*=\s*["']([^"']+)["']/i) || [])[1] || '',
    h1: (html.match(/<h1\b/gi) || []).length,
    h1Text: stripTags((html.match(/<h1\b[^>]*>([\s\S]*?)<\/h1>/i) || ['', ''])[1]),
    hasMain: !!mainM, text, words: words(text), ld, anchors, faqQs, mainHtml,
    imgs: tags(html, 'img'),
    visibleAll: stripTags(bodyM ? bodyM[1] : html),
  });
}

const indexablePages = () => [...pages.values()].filter((pg) => !pg.p.startsWith('/404') && !pg.robots.includes('noindex'));

// ---------------------------------------------------------------- per-page checks
const titleMap = new Map(); const descMap = new Map(); const h1Map = new Map();
for (const pg of pages.values()) {
  const { p } = pg;
  const is404 = p.startsWith('/404');
  if (!p.endsWith('/') && !is404) W('url-format', p, 'HTML file not in directory format — URL will not end with a slash');
  if (p !== p.toLowerCase()) E('url-format', p, 'URL contains uppercase letters');

  // title / description / h1
  if (pg.titles.length !== 1) E('title', p, `${pg.titles.length} <title> tags (need exactly 1)`);
  if (pg.title && !is404) {
    if (pg.title.length > LIMITS.titleMax) W('title-length', p, `title ${pg.title.length} chars (> ${LIMITS.titleMax}): "${pg.title}"`);
    if (pg.title.length < LIMITS.titleMin) W('title-length', p, `title only ${pg.title.length} chars: "${pg.title}"`);
    titleMap.set(pg.title, [...(titleMap.get(pg.title) || []), p]);
  }
  if (!is404) {
    if (!pg.desc) E('meta-description', p, 'missing meta description');
    else {
      if (pg.desc.length > LIMITS.descMax) E('desc-length', p, `meta description ${pg.desc.length} chars (> ${LIMITS.descMax}) — Google cuts it`);
      if (pg.desc.length < LIMITS.descMin) W('desc-length', p, `meta description only ${pg.desc.length} chars`);
      descMap.set(pg.desc, [...(descMap.get(pg.desc) || []), p]);
    }
    if (pg.h1 !== 1) E('h1', p, `${pg.h1} <h1> tags (need exactly 1)`);
    else h1Map.set(pg.h1Text.toLowerCase(), [...(h1Map.get(pg.h1Text.toLowerCase()) || []), p]);
  }

  // canonical / robots / basics
  const expected = ORIGIN + p;
  if (!is404) {
    if (pg.canonicals.length === 0) E('canonical', p, 'missing canonical');
    else if (pg.canonicals.length > 1) E('canonical', p, `${pg.canonicals.length} canonical tags`);
    else if (pg.canonicals[0] !== expected) E('canonical', p, `canonical "${pg.canonicals[0]}" should be "${expected}"`);
    if (pg.ogUrl && pg.ogUrl !== expected) W('og-url', p, `og:url "${pg.ogUrl}" differs from canonical`);
    if (!pg.ogImage) W('og-image', p, 'missing og:image');
  }
  if (!pg.robots) W('robots-meta', p, 'no robots meta tag');
  if (pg.robots.includes('noindex')) {
    if (LIVE && !isNoindexOk(p)) E('noindex', p, `noindex while launch_mode is live (robots="${pg.robots}")`);
  } else if (!LIVE && !is404) {
    W('preview-indexable', p, 'launch_mode is preview but page is indexable (expected noindex until launch)');
  }
  if (is404 && !pg.robots.includes('noindex')) W('404', p, '404 page should be noindex');
  if (!pg.lang) E('html-lang', p, 'missing <html lang>');
  if (!pg.viewport) E('viewport', p, 'missing viewport meta');
  if (!pg.icon) W('favicon', p, 'no <link rel="icon">');
  if (!pg.hasMain) W('main', p, 'no <main> element (content analysis used <body>)');
  // kit v2.7 (mobile review): walls of text — a <p> over 70 words is ~10+ lines on a phone
  {
    const longP = [...pg.mainHtml.matchAll(/<p\b[^>]*>([\s\S]*?)<\/p>/gi)].map((m) => words(stripTags(m[1]))).filter((n) => n > 70);
    if (longP.length) W('long-paragraph', p, `${longP.length} paragraph(s) over 70 words (max ${Math.max(...longP)}) — split at ~50 words or use a list`);
  }
  if (!is404 && pg.ld.length === 0) W('schema', p, 'no JSON-LD structured data');

  // images
  for (const img of pg.imgs) {
    const src = (img.src || img['data-src'] || '').slice(0, 70);
    if (!('alt' in img)) E('img-alt', p, `<img> without alt: ${src}`);
    if (!img.width || !img.height) W('img-size', p, `<img> without width/height (layout shift): ${src}`);
  }

  // conversion path (WhatsApp / form / phone) on content pages
  const ACTION_RE = /href\s*=\s*["'](https:\/\/wa\.me|https:\/\/api\.whatsapp\.com|tel:)/i;
  if (!is404 && !/^\/(privacy-policy|terms|accessibility)\/$/.test(p)) {
    if (!ACTION_RE.test(pg.html) && !/<form\b/i.test(pg.html)) {
      E('no-conversion-path', p, 'no WhatsApp link, phone link or estimate form on this page');
    }
    // every content page (home, hubs, money pages, guides, cost, areas, FAQ) carries the estimate form
    if (!isUtility(p) && !/<form\b/i.test(pg.mainHtml)) E('no-form', p, 'no estimate <form> in <main> — add the form near the end (playbook/conversion.md §2)');
    // an action (WhatsApp / Call / form) before the first <h2>: first screen, not only the sticky bar
    if (!isUtility(p)) {
      const firstH2 = pg.mainHtml.search(/<h2\b/i);
      const top = firstH2 >= 0 ? pg.mainHtml.slice(0, firstH2) : pg.mainHtml;
      if (!ACTION_RE.test(top) && !/<form\b/i.test(top)) E('no-hero-cta', p, 'no WhatsApp/Call button or form before the first <h2> — add <HeroCta /> under the quick answer');
    }
  }
  // unconfirmed process claims, response-time promises, services not offered
  if (!is404) {
    const vis = `${pg.title} ${pg.desc} ${pg.visibleAll}`;
    for (const c of CLAIM_RULES) {
      if (yes(c.key)) continue;
      const m = vis.match(c.re);
      if (m) E('unconfirmed-claim', p, `"${m[0]}" — process_claims.${c.key} is not "yes" in site.config.yaml (ask the owner or remove)`);
    }
    if (!Object.values(OFFERS).some((v) => v && String(v).trim())) { const m = vis.match(OFFER_RE); if (m) E('unconfirmed-offer', p, `"${m[0]}" — offers are empty in site.config.yaml (no free/discount/offer wording)`); }
    { const m = vis.match(NOT_OFFERED_AR); if (m) E('service-not-offered', p, `"${m[0]}" — in scope.services_not_offered`); }
    if (!RESPONSE_TIME) { const m = vis.match(RESPONSE_RE); if (m) E('unconfirmed-claim', p, `response-time promise "${m[0]}" but lead_capture.response_time is empty`); }
    for (const svc of NOT_OFFERED) {
      const s = String(svc).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      const re = new RegExp(`\\b(we|our team|our crew) (offer|provide|do|perform|carry out|also do)\\b[^.]{0,40}\\b${s}`, 'i');
      const m = vis.match(re);
      if (m) E('service-not-offered', p, `"${m[0]}" — "${svc}" is in scope.services_not_offered`);
    }
    if (!isUtility(p) && p !== '/' && !hasKuwaitPlace(pg.text)) W('no-kuwait-content', p, 'main content names no Kuwait place — add researched Kuwait specifics');
  }
  // licensing gate: no page may target an area whose license number is not in config
  if (!is404 && GATED_PLACES.length) {
    let hay = `${pg.title} | ${pg.h1Text} | ${p.replace(/[\/-]/g, ' ')}`.toLowerCase();
    for (const c of ALL_CORE) hay = hay.replace(new RegExp(`(?<![a-z0-9])${c.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![a-z0-9])`, 'g'), ' ');
    const hit = GATED_PLACES.find((g) => new RegExp(`(?<![a-z0-9])${g.place.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![a-z0-9])`, 'i').test(hay));
    if (hit) E('gated-area', p, `targets "${hit.place}" (${hit.county} ${hit.state}) but business.licenses.${LIC_CFG[hit.licKey]} is empty — add the license number or remove the page`);
  }
  // banned claims
  for (const b of BANNED) if (b.re.test(pg.visibleAll)) (b.level === 'E' ? E : W)('banned-claim', p, b.why);
  // license numbers shown on every page (only when the owner enabled display)
  if (DISPLAY) for (const key of MUST_SHOW) {
    const num = String(LICENSES[key] || '').trim();
    if (realNumber(num) && !pg.html.includes(num)) E('license-display', p, `${key} number "${num}" must appear on every page — add <TrustLine /> to the footer`);
  }

  // placeholders / forbidden terms
  const visible = `${pg.title} ${pg.desc} ${pg.visibleAll}`;
  for (const re of PLACEHOLDERS) {
    if (re.test(visible)) (LIVE ? E : W)('placeholder', p, `placeholder text found: ${re}`);
  }
  for (const term of FORBIDDEN) {
    if (normAr(pg.html.replace(/<script\b[\s\S]*?<\/script>/gi, '')).includes(normAr(term))) {
      E('forbidden-term', p, `forbidden term "${term}" appears on the page`);
    }
  }
}
// site-level licensing notes (owner decisions are recorded, not blocked)

{
  const hidden = MUST_SHOW.filter((k) => String(LICENSES[k] || '').trim() && (!DISPLAY || !realNumber(LICENSES[k])));
  if (hidden.length) W('license-not-displayed', '-', `license numbers not shown on the site (${hidden.join(', ')}) — owner's decision, recorded in state/decisions.md`);
}
for (const [t, ps] of titleMap) if (ps.length > 1) E('duplicate-title', ps.join(' , '), `same title "${t}"`);
for (const [d, ps] of descMap) if (ps.length > 1) E('duplicate-description', ps.join(' , '), `same meta description "${d.slice(0, 70)}..."`);
for (const [h, ps] of h1Map) if (ps.length > 1) W('duplicate-h1', ps.join(' , '), `same H1 "${h.slice(0, 60)}"`);
{ // the same FAQ question on several pages: one page owns each question (playbook/content-standards.md §3)
  const normQ = (q) => normAr(q).replace(/[^\p{L}\p{N} ]/gu, ' ').split(/\s+/).filter((w) => w && !['هل', 'في', 'من', 'ما', 'ماذا', 'على', 'الكويت', 'كم'].includes(w)).join(' ');
  const qMap = new Map();
  for (const pg of pages.values()) for (const q of new Set(pg.faqQs.map(normQ))) if (q) qMap.set(q, [...(qMap.get(q) || []), pg.p]);
  for (const [q, ps] of qMap) {
    if (ps.length >= 3) E('duplicate-faq', ps.join(' , '), `FAQ "${q}" on ${ps.length} pages — keep it on the page that owns it, write different questions elsewhere`);
    else if (ps.length === 2) W('duplicate-faq', ps.join(' , '), `FAQ "${q}" on 2 pages`);
  }
}

// ---------------------------------------------------------------- links & graph
const inbound = new Map(); const inboundCtx = new Map(); const outbound = new Map();
for (const p of pages.keys()) { inbound.set(p, new Set()); inboundCtx.set(p, new Set()); outbound.set(p, new Set()); }
const brokenSeen = new Set();
for (const pg of pages.values()) {
  for (const a of pg.anchors) {
    const href = (a.href || '').trim();
    if (!href || href.startsWith('#') || /^(mailto|tel|sms|javascript|whatsapp):/i.test(href)) continue;
    let u;
    try { u = new URL(href, ORIGIN + pg.p); } catch { E('bad-link', pg.p, `unparseable href "${href}"`); continue; }
    const host = u.hostname.toLowerCase().replace(/^www\./, '');
    if (host !== DOMAIN.toLowerCase()) {
      if (SISTERS.includes(host)) E('sister-link', pg.p, `links to sister site ${host} (not allowed)`);
      continue;
    }
    if (u.protocol === 'http:') E('http-link', pg.p, `internal link uses http: ${href}`);
    if (/^https?:/i.test(href) && /^www\./i.test(new URL(href).hostname)) W('www-link', pg.p, `internal link uses www host: ${href}`);
    const target = u.pathname;
    if (/\.[a-z0-9]{2,5}$/i.test(target) && !target.endsWith('.html')) continue; // asset/file link
    if (!target.endsWith('/') && !target.endsWith('.html')) {
      W('trailing-slash', pg.p, `link "${href}" has no trailing slash (causes a redirect hop)`);
    }
    const key = target.endsWith('/') || target.endsWith('.html') ? target : target + '/';
    if (!pages.has(key)) {
      const id = pg.p + '>' + key;
      if (!brokenSeen.has(id) && !fs.existsSync(fileForPath(target))) { brokenSeen.add(id); E('broken-link', pg.p, `broken internal link → ${target}`); }
      continue;
    }
    if (key === pg.p) continue;
    outbound.get(pg.p).add(key);
    inbound.get(key).add(pg.p);
    if (a.inMain) inboundCtx.get(key).add(pg.p);
  }
}
// click depth (BFS from home)
const depth = new Map();
if (pages.has('/')) {
  depth.set('/', 0); const q = ['/'];
  while (q.length) { const c = q.shift(); for (const n of outbound.get(c)) if (!depth.has(n)) { depth.set(n, depth.get(c) + 1); q.push(n); } }
} else E('home', '/', 'no homepage (dist/index.html) found');
for (const p of pages.keys()) {
  if (p === '/' || p.startsWith('/404')) continue;
  const inb = inbound.get(p).size;
  if (inb === 0) E('orphan', p, 'no internal links point to this page');
  else if (!depth.has(p)) E('unreachable', p, 'not reachable from the homepage by following links');
  else {
    if (depth.get(p) > LIMITS.maxDepth) W('click-depth', p, `${depth.get(p)} clicks from home (max ${LIMITS.maxDepth})`);
    if (inb < LIMITS.minInbound && !isUtility(p)) W('low-inbound', p, `only ${inb} inbound internal link(s) (target ≥ ${LIMITS.minInbound})`);
    if (inboundCtx.get(p).size === 0 && !isUtility(p)) W('no-contextual-inbound', p, 'linked only from nav/footer — add a contextual link inside page content');
  }
}

// ---------------------------------------------------------------- content: thin + near-duplicate
const shingleSets = new Map(); const shingleCount = new Map();
for (const pg of pages.values()) {
  if (pg.p.startsWith('/404')) continue;
  const toks = normAr(pg.text).replace(/[^\p{L}\p{N}%\s]/gu, ' ').split(/\s+/).filter(Boolean);
  const set = new Set();
  for (let i = 0; i + LIMITS.shingle <= toks.length; i++) set.add(toks.slice(i, i + LIMITS.shingle).join(' '));
  shingleSets.set(pg.p, set);
  for (const s of set) shingleCount.set(s, (shingleCount.get(s) || 0) + 1);
}
const uniqueRatio = new Map();
for (const [p, set] of shingleSets) {
  let u = 0; for (const s of set) if (shingleCount.get(s) === 1) u++;
  if (set.size >= 50) uniqueRatio.set(p, u / set.size); // too little text to judge otherwise
  const pg = pages.get(p);
  if (isUtility(p) || p === '/') continue;
  if (pg.words < LIMITS.thinWords) W('thin-content', p, `${pg.words} words in main content (< ${LIMITS.thinWords})`);
  const r = uniqueRatio.get(p);
  if (shingleSets.size > 2 && r !== undefined) {
    if (r < LIMITS.uniqueError) E('low-unique-content', p, `only ${(r * 100).toFixed(0)}% of main content is unique to this page (doorway risk)`);
    else if (r < LIMITS.uniqueWarn) W('low-unique-content', p, `${(r * 100).toFixed(0)}% of main content unique (aim > ${LIMITS.uniqueWarn * 100}%)`);
  }
}
const keys = [...shingleSets.keys()].filter((p) => !isUtility(p));
for (let i = 0; i < keys.length; i++) {
  const A = shingleSets.get(keys[i]); if (A.size < 50) continue;
  for (let j = i + 1; j < keys.length; j++) {
    const B = shingleSets.get(keys[j]); if (B.size < 50) continue;
    const [s, l] = A.size < B.size ? [A, B] : [B, A]; let inter = 0;
    for (const x of s) if (l.has(x)) inter++;
    const jac = inter / (A.size + B.size - inter);
    if (jac >= LIMITS.dupError) E('near-duplicate', `${keys[i]} , ${keys[j]}`, `${(jac * 100).toFixed(0)}% overlapping text`);
    else if (jac >= LIMITS.dupWarn) W('near-duplicate', `${keys[i]} , ${keys[j]}`, `${(jac * 100).toFixed(0)}% overlapping text`);
  }
}

// ---------------------------------------------------------------- sitemap
function readSitemapLocs() {
  const candidates = ['sitemap-index.xml', 'sitemap_index.xml', 'sitemap.xml'];
  const start = candidates.map((c) => path.join(DIST, c)).find((f) => fs.existsSync(f));
  if (!start) return null;
  const locs = []; const lastmods = []; const seen = new Set(); const files = [path.basename(start)];
  const visit = (file) => {
    if (seen.has(file) || !fs.existsSync(file)) { if (!fs.existsSync(file)) E('sitemap', path.relative(DIST, file), 'child sitemap listed but file not found'); return; }
    seen.add(file);
    const xml = fs.readFileSync(file, 'utf8');
    if (/<sitemapindex\b/i.test(xml)) {
      for (const m of xml.matchAll(/<loc>\s*([^<\s]+)\s*<\/loc>/gi)) {
        const u = new URL(m[1]); files.push(u.pathname.slice(1)); visit(path.join(DIST, u.pathname));
      }
    } else {
      for (const m of xml.matchAll(/<url>([\s\S]*?)<\/url>/gi)) {
        const loc = (m[1].match(/<loc>\s*([^<\s]+)\s*<\/loc>/i) || [])[1];
        const lm = (m[1].match(/<lastmod>\s*([^<\s]+)\s*<\/lastmod>/i) || [])[1];
        if (loc) locs.push(decode(loc)); if (lm) lastmods.push(lm);
      }
    }
  };
  visit(start);
  return { locs, lastmods, files, index: path.basename(start) };
}
const sm = readSitemapLocs();
const inSitemap = new Set();
if (!sm) E('sitemap', '-', 'no sitemap-index.xml or sitemap.xml in dist/');
else {
  for (const loc of sm.locs) {
    let u; try { u = new URL(loc); } catch { E('sitemap', loc, 'invalid URL in sitemap'); continue; }
    if (u.protocol !== 'https:' || u.hostname.toLowerCase() !== DOMAIN.toLowerCase()) E('sitemap', loc, `sitemap URL not on ${ORIGIN}`);
    const pg = pages.get(u.pathname);
    if (!pg) { E('sitemap', loc, 'sitemap lists a URL that has no page in dist/'); continue; }
    inSitemap.add(u.pathname);
    if (pg.canonicals[0] && pg.canonicals[0] !== loc) E('sitemap', loc, `sitemap <loc> differs from page canonical ${pg.canonicals[0]}`);
    if (LIVE && pg.robots.includes('noindex')) E('sitemap', loc, 'noindex page listed in sitemap');
    if (u.pathname.startsWith('/404')) E('sitemap', loc, '404 page listed in sitemap');
  }
  const dupLocs = sm.locs.filter((l, i) => sm.locs.indexOf(l) !== i);
  if (dupLocs.length) W('sitemap', '-', `duplicate sitemap URLs: ${[...new Set(dupLocs)].slice(0, 5).join(', ')}`);
  for (const pg of pages.values()) {
    if (pg.p.startsWith('/404') || (pg.robots.includes('noindex') && isNoindexOk(pg.p))) continue;
    if (LIVE && pg.robots.includes('noindex')) continue;
    if (!inSitemap.has(pg.p)) E('sitemap', pg.p, 'indexable page missing from sitemap');
  }
  if (sm.lastmods.length === 0) W('sitemap', '-', 'no <lastmod> values (add real modification dates)');
  else if (sm.lastmods.length > 10 && new Set(sm.lastmods).size === 1) infos.push('All sitemap lastmod dates are identical — fine on first launch; they should differ as pages are updated.');
}

// ---------------------------------------------------------------- robots.txt, _headers, 404
const robotsFile = path.join(DIST, 'robots.txt');
if (!fs.existsSync(robotsFile)) E('robots.txt', '-', 'robots.txt missing');
else {
  const r = fs.readFileSync(robotsFile, 'utf8');
  if (/^\s*disallow:\s*\/\s*$/im.test(r)) E('robots.txt', '-', '"Disallow: /" blocks the whole site');
  const smLine = (r.match(/^\s*sitemap:\s*(\S+)/im) || [])[1];
  if (!smLine) E('robots.txt', '-', 'no Sitemap: line');
  else if (!smLine.startsWith(ORIGIN + '/')) E('robots.txt', '-', `Sitemap line "${smLine}" is not on ${ORIGIN}`);
  else if (sm && !fs.existsSync(path.join(DIST, new URL(smLine).pathname))) E('robots.txt', '-', `Sitemap line points to ${smLine} which is not in dist/`);
}
const headersFile = path.join(DIST, '_headers');
if (!fs.existsSync(headersFile)) W('_headers', '-', 'no _headers file (pages.dev noindex + security headers)');
else {
  const h = fs.readFileSync(headersFile, 'utf8');
  if (!/pages\.dev[\s\S]*?x-robots-tag:\s*noindex/i.test(h)) E('_headers', '-', '_headers does not set X-Robots-Tag: noindex for *.pages.dev (duplicate-site risk)');
}
if (!fs.existsSync(path.join(DIST, '404.html'))) E('404', '-', 'dist/404.html missing — Cloudflare Pages would serve the homepage for unknown URLs (soft 404s)');
if (!allFiles.some((f) => /favicon\.(ico|svg)$/i.test(f))) W('favicon', '-', 'no favicon.ico / favicon.svg in dist/');

// ---------------------------------------------------------------- registry cross-check
function parseCsv(text) {
  const rows = []; let row = []; let cell = ''; let q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; continue; }
    if (c === '"') q = true; else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
    else cell += c;
  }
  if (cell !== '' || row.length) { row.push(cell); rows.push(row); }
  const [hdr, ...rest] = rows.filter((r) => r.some((x) => x.trim() !== ''));
  return hdr ? rest.map((r) => Object.fromEntries(hdr.map((h, i) => [h.trim().replace(/^﻿/, ''), (r[i] || '').trim()]))) : [];
}
const regFile = path.join(STATE, 'page-registry.csv');
if (fs.existsSync(regFile)) {
  const reg = parseCsv(fs.readFileSync(regFile, 'utf8'));
  if (reg.length) {
    const regBy = new Map(reg.map((r) => [r.url, r]));
    for (const r of reg) {
      const built = ['built', 'reviewed'].includes(r.status);
      if (built && !pages.has(r.url)) E('registry', r.url, `registry status "${r.status}" but page is not in dist/`);
      if (!built && pages.has(r.url)) W('registry', r.url, `page exists in dist/ but registry status is "${r.status}" — update the registry`);
      if (built && pages.has(r.url) && r.primary_keyword) {
        const stop = new Set(['في', 'من', 'على', 'الي', 'و', 'جميع', 'كل']);
        const kw = normAr(r.primary_keyword).split(/\s+/).filter((w) => w && !stop.has(w));
        const pg = pages.get(r.url);
        const score = (hay) => kw.filter((w) => normAr(hay).includes(w)).length / (kw.length || 1);
        if (kw.length && !['home', 'hub', 'utility', 'legal'].includes(r.page_type)) {
          if (score(pg.h1Text) < 0.6) E('keyword-h1', r.url, `primary keyword "${r.primary_keyword}" missing from H1 "${pg.h1Text}"`);
          if (score(pg.title) < 0.6) W('keyword-placement', r.url, `primary keyword "${r.primary_keyword}" weakly reflected in title`);
        }
      }
      if (built && pages.has(r.url) && ['service', 'cost', 'area', 'comparison'].includes(r.page_type)) {
        const w = pages.get(r.url).words;
        if (w < LIMITS.moneyMinError) E('thin-money-page', r.url, `${w} words — money pages need ≥ ${LIMITS.moneyMinError} (aim ${LIMITS.moneyMinWarn}+), researched not padded`);
        else if (w < LIMITS.moneyMinWarn) W('thin-money-page', r.url, `${w} words (aim ${LIMITS.moneyMinWarn}+)`);
      }
    }
    for (const p of pages.keys()) if (!p.startsWith('/404') && !regBy.has(p)) W('registry', p, 'page is in dist/ but not in state/page-registry.csv');
  }
} else W('registry', '-', 'state/page-registry.csv not found');

// ---------------------------------------------------------------- outputs
fs.mkdirSync(STATE, { recursive: true });
const csvEsc = (v) => { const s = String(v ?? ''); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
const graphRows = [['url', 'title', 'depth', 'inbound_total', 'inbound_contextual', 'outbound_internal', 'words', 'unique_ratio', 'in_sitemap', 'indexable']];
for (const pg of [...pages.values()].sort((a, b) => a.p.localeCompare(b.p))) {
  graphRows.push([pg.p, pg.title, depth.has(pg.p) ? depth.get(pg.p) : 'unreachable', inbound.get(pg.p).size, inboundCtx.get(pg.p).size,
    outbound.get(pg.p).size, pg.words, uniqueRatio.has(pg.p) ? uniqueRatio.get(pg.p).toFixed(2) : '', inSitemap.has(pg.p) ? 'yes' : 'no',
    pg.robots.includes('noindex') ? 'no' : 'yes']);
}
fs.writeFileSync(path.join(STATE, 'link-graph.csv'), graphRows.map((r) => r.map(csvEsc).join(',')).join('\n') + '\n');

const now = new Date().toISOString().replace('T', ' ').slice(0, 16) + ' UTC';
const mdEsc = (s) => String(s).replace(/\|/g, '\\|').replace(/\n/g, ' ');
const table = (list) => list.length
  ? ['| Check | Page | Detail |', '|---|---|---|', ...list.map((x) => `| ${x.code} | ${mdEsc(x.page)} | ${mdEsc(x.detail)} |`)].join('\n')
  : '_None._';
const byCode = (list) => Object.entries(list.reduce((a, x) => ((a[x.code] = (a[x.code] || 0) + 1), a), {})).map(([k, v]) => `${k}: ${v}`).join(' · ') || '—';
const idx = indexablePages();
const report = `# QA report — ${DOMAIN || '(domain not set)'}

Generated: ${now} · launch_mode: **${LIVE ? 'live' : 'preview'}** · pages in dist: ${pages.size} · indexable: ${idx.length} · in sitemap: ${inSitemap.size}

**Result: ${errors.length} error(s), ${warnings.length} warning(s)** ${errors.length ? '— fix errors before committing.' : '— no blocking errors.'}

${LIVE ? '' : '> PREVIEW MODE: pages are expected to be noindex. Switch `site.launch_mode` to `live` only at launch (Phase 4).\n'}
Errors by check: ${byCode(errors)}
Warnings by check: ${byCode(warnings)}
${infos.map((i) => `\nNote: ${i}`).join('')}

## Errors
${table(errors)}

## Warnings
${table(warnings.slice(0, 400))}${warnings.length > 400 ? `\n\n…and ${warnings.length - 400} more warnings.` : ''}

## Weakest pages by inbound links
${['| Page | Inbound (total / contextual) | Depth | Unique content |', '|---|---|---|---|',
  ...[...pages.values()].filter((pg) => pg.p !== '/' && !pg.p.startsWith('/404'))
    .sort((a, b) => inbound.get(a.p).size - inbound.get(b.p).size).slice(0, 15)
    .map((pg) => `| ${pg.p} | ${inbound.get(pg.p).size} / ${inboundCtx.get(pg.p).size} | ${depth.get(pg.p) ?? 'unreachable'} | ${uniqueRatio.has(pg.p) ? Math.round(uniqueRatio.get(pg.p) * 100) + '%' : '—'} |`)].join('\n')}

Full per-page data: state/link-graph.csv
`;
fs.writeFileSync(path.join(STATE, 'qa-report.md'), report);

console.log(`QA ${DOMAIN} [${LIVE ? 'live' : 'preview'}] — pages: ${pages.size}, indexable: ${idx.length}, in sitemap: ${inSitemap.size}`);
console.log(`Errors: ${errors.length} (${byCode(errors)})`);
console.log(`Warnings: ${warnings.length} (${byCode(warnings)})`);
for (const e of errors.slice(0, 25)) console.log(`  ERROR [${e.code}] ${e.page} — ${e.detail}`);
if (errors.length > 25) console.log(`  ... ${errors.length - 25} more (see state/qa-report.md)`);
console.log('Report: state/qa-report.md · Link graph: state/link-graph.csv');
process.exit(errors.length && !NO_FAIL ? 1 : 0);
