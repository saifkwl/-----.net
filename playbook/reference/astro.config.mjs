// astro.config.mjs — reference (tested). Domain comes from site.config.yaml (single source of truth).
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import fs from 'node:fs';
import { parse } from 'yaml';

const cfg = parse(fs.readFileSync(new URL('./site.config.yaml', import.meta.url), 'utf8'));
const SITE = `https://${cfg.site.domain}`;

// Real lastmod dates per URL from state/page-registry.csv (column "updated", YYYY-MM-DD).
function registryDates() {
  const map = new Map();
  try {
    const text = fs.readFileSync(new URL('./state/page-registry.csv', import.meta.url), 'utf8');
    const rows = []; let row = []; let cell = ''; let q = false;
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; continue; }
      if (c === '"') q = true; else if (c === ',') { row.push(cell); cell = ''; }
      else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
      else cell += c;
    }
    if (cell || row.length) { row.push(cell); rows.push(row); }
    const [header, ...body] = rows;
    const iu = header.indexOf('url'); const id = header.indexOf('updated');
    for (const r of body) if (r[iu] && /^\d{4}-\d{2}-\d{2}$/.test((r[id] || '').trim())) map.set(r[iu].trim(), r[id].trim());
  } catch { /* registry not created yet */ }
  return map;
}
const dates = registryDates();

export default defineConfig({
  site: SITE,
  output: 'static',
  trailingSlash: 'always',
  build: { format: 'directory' },
  integrations: [
    sitemap({
      // keep noindex utility pages out of the sitemap
      filter: (page) => !/\/(404|thank-you)\/?$/.test(new URL(page).pathname),
      serialize(item) {
        const d = dates.get(new URL(item.url).pathname);
        if (d) item.lastmod = d;
        return item;
      },
    }),
  ],
});
