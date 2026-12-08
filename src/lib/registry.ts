// src/lib/registry.ts — reads state/page-registry.csv at build time.
// Used so pages only ever link to BUILT pages (status built|reviewed) and hubs list built children.
import raw from '../../state/page-registry.csv?raw';

export interface RegistryRow { [k: string]: string }

function parseCsv(text: string): string[][] {
  const rows: string[][] = []; let row: string[] = []; let cell = ''; let q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"') { if (text[i + 1] === '"') { cell += '"'; i++; } else q = false; } else cell += c; continue; }
    if (c === '"') q = true; else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n' || c === '\r') { if (c === '\r' && text[i + 1] === '\n') i++; row.push(cell); rows.push(row); row = []; cell = ''; }
    else cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  return rows.filter((r) => r.some((x) => x.trim() !== ''));
}

const [header, ...body] = parseCsv(raw);
export const registry: RegistryRow[] = body.map((r) => Object.fromEntries(header.map((h, i) => [h, (r[i] || '').trim()])));
const byUrl = new Map(registry.map((r) => [r.url, r]));

export const BUILT = new Set(['built', 'reviewed']);
/** True when the URL is a built page (or a non-registry utility like /404/). */
export const isBuilt = (url: string) => BUILT.has(byUrl.get(url)?.status || '');
export const row = (url: string) => byUrl.get(url);
/** Built children of a hub, highest priority first. */
export const builtChildren = (parent: string) =>
  registry.filter((r) => r.parent_url === parent && r.url !== parent && isBuilt(r.url))
    .sort((a, b) => Number(b.priority) - Number(a.priority));
export const updated = (url: string) => byUrl.get(url)?.updated || '';
