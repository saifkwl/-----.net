#!/usr/bin/env node
/**
 * make-brand-assets.mjs — favicon set + web manifest + default OG image from two SVGs.
 *
 * Inputs (Claude designs these per site):
 *   public/brand/icon.svg   square logo mark (simple, readable at 16 px)
 *   public/brand/og.svg     1200×630 social share image
 * Outputs (in public/):
 *   favicon.svg, favicon.ico (16/32/48), favicon-48x48.png, favicon-96x96.png,
 *   apple-touch-icon.png (180), icon-192.png, icon-512.png, site.webmanifest, og-default.png
 *
 * Usage: node scripts/make-brand-assets.mjs        (needs sharp: it ships with Astro; else npm i -D sharp)
 */
import fs from 'node:fs';
import path from 'node:path';

let sharp;
try { sharp = (await import('sharp')).default; } catch {
  console.error('sharp not found. Run: npm i -D sharp'); process.exit(1);
}

const pub = path.resolve('public');
const iconSvg = path.join(pub, 'brand', 'icon.svg');
const ogSvg = path.join(pub, 'brand', 'og.svg');
if (!fs.existsSync(iconSvg)) { console.error('Missing public/brand/icon.svg'); process.exit(1); }

const png = (size) => sharp(iconSvg, { density: 512 }).resize(size, size).png().toBuffer();

fs.copyFileSync(iconSvg, path.join(pub, 'favicon.svg'));
for (const [name, size] of [['favicon-48x48.png', 48], ['favicon-96x96.png', 96], ['apple-touch-icon.png', 180], ['icon-192.png', 192], ['icon-512.png', 512]]) {
  fs.writeFileSync(path.join(pub, name), await png(size));
}

// favicon.ico with embedded PNGs (supported by all current browsers)
const sizes = [16, 32, 48];
const imgs = await Promise.all(sizes.map(png));
const header = Buffer.alloc(6); header.writeUInt16LE(0, 0); header.writeUInt16LE(1, 2); header.writeUInt16LE(sizes.length, 4);
let offset = 6 + 16 * sizes.length;
const entries = sizes.map((s, i) => {
  const e = Buffer.alloc(16);
  e.writeUInt8(s, 0); e.writeUInt8(s, 1); e.writeUInt8(0, 2); e.writeUInt8(0, 3);
  e.writeUInt16LE(1, 4); e.writeUInt16LE(32, 6); e.writeUInt32LE(imgs[i].length, 8); e.writeUInt32LE(offset, 12);
  offset += imgs[i].length; return e;
});
fs.writeFileSync(path.join(pub, 'favicon.ico'), Buffer.concat([header, ...entries, ...imgs]));

// web manifest (name from site.config.yaml if available)
let name = 'Website'; let short = 'Website';
try {
  const y = fs.readFileSync('site.config.yaml', 'utf8');
  const m = y.match(/^\s*site_name:\s*"?([^"#\n]+)"?/m); if (m && m[1].trim()) { name = m[1].trim(); short = name.split(' ').slice(0, 2).join(' '); }
} catch { /* optional */ }
fs.writeFileSync(path.join(pub, 'site.webmanifest'), JSON.stringify({
  name, short_name: short, lang: 'ar-KW', dir: 'rtl', start_url: '/', display: 'standalone', background_color: '#E8F4FB', theme_color: '#0B2A45',
  icons: [{ src: '/icon-192.png', sizes: '192x192', type: 'image/png' }, { src: '/icon-512.png', sizes: '512x512', type: 'image/png' }],
}, null, 2));

if (fs.existsSync(ogSvg)) {
  await sharp(ogSvg, { density: 144 }).resize(1200, 630).png({ compressionLevel: 9 }).toFile(path.join(pub, 'og-default.png'));
} else console.log('og-default.png comes from scripts/make-images.py (photo collage + Arabic text)');

console.log('Brand assets written to public/: favicon.svg, favicon.ico, favicon-48x48.png, favicon-96x96.png, apple-touch-icon.png, icon-192.png, icon-512.png, site.webmanifest' + (fs.existsSync(ogSvg) ? ', og-default.png' : ''));
