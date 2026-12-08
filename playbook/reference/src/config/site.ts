// src/config/site.ts — reads site.config.yaml at build time so the YAML stays the single source of truth.
import { parse } from 'yaml';
import raw from '../../site.config.yaml?raw';

const cfg = parse(raw);

export const site = cfg.site;
export const business = cfg.business;
export const leadCapture = cfg.lead_capture;
export const offers = cfg.offers || {};
export const pricing = cfg.pricing;
export const processClaims: Record<string, string> = cfg.process_claims || {};
/** True only when the owner answered "yes" for this process claim (playbook/conversion.md §5). */
export const claimOk = (key: string) => String(processClaims[key] || '').trim().toLowerCase() === 'yes';
export const SITE_URL = `https://${cfg.site.domain}`;
export const isLive = cfg.site.launch_mode === 'live';
/** Use for any business fact that may be missing — never invent a value. */
export const orPlaceholder = (v: unknown) => (v ? String(v) : '[OWNER TO CONFIRM]');
/** Digits only, for wa.me links. Empty string when not configured. */
export const whatsappDigits = String(business.whatsapp || '').replace(/\D/g, '');

const LICENSE_LABELS: Record<string, string> = {
  nyc_dcwp: 'NYC DCWP Home Improvement License',
  nassau: 'Nassau County Home Improvement License',
  westchester: 'Westchester County Home Improvement License',
  suffolk: 'Suffolk County Home Improvement License',
  rockland: 'Rockland County Home Improvement License',
  new_jersey: 'NJ Home Improvement Contractor Reg.',
  connecticut: 'CT Home Improvement Contractor Reg.',
};
const isNumber = (v: unknown) => { const s = String(v || '').trim().toLowerCase(); return s !== '' && s !== 'held' && s !== 'yes'; };
/** License lines for the footer of every page — only when the owner enabled display_license_numbers. */
export const licenseLines = business.display_license_numbers
  ? Object.entries(business.licenses || {}).filter(([, v]) => isNumber(v)).map(([k, v]) => `${LICENSE_LABELS[k] || k} #${v}`)
  : [];

// ---- kit v2 helpers (tested on the first live site) ----
export const offerBarItems: string[] = cfg.offer_bar_items || [];
export const services: string[] = cfg.scope?.services || [];
const phoneDigits = String(business.phone || '').replace(/\D/g, '');
/** "(929) 412-6597" style for display */
export const phoneDisplay = phoneDigits.length === 11
  ? `(${phoneDigits.slice(1, 4)}) ${phoneDigits.slice(4, 7)}-${phoneDigits.slice(7)}`
  : String(business.phone || '');
export const telHref = phoneDigits ? `tel:+${phoneDigits}` : '';
/** Direct WhatsApp link with a short prefilled message incl. domain + path (lead attribution). */
export const waHref = (path: string, text?: string) =>
  whatsappDigits
    ? `https://wa.me/${whatsappDigits}?text=${encodeURIComponent(text || `${leadCapture?.whatsapp_greeting || "Hi, I'd like a free roof estimate"} (${cfg.site.domain}${path})`)}`
    : '';
