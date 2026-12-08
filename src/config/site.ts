// src/config/site.ts — reads site.config.yaml at build time (single source of truth). Kuwait Arabic kit v3-ar.
import { parse } from 'yaml';
import raw from '../../site.config.yaml?raw';

const cfg = parse(raw);

export const site = cfg.site;
export const business = cfg.business;
export const leadCapture = cfg.lead_capture;
export const offers = cfg.offers || {};
export const pricing = cfg.pricing;
export const processClaims: Record<string, string> = cfg.process_claims || {};
/** True only when the owner answered "yes" for this process claim. */
export const claimOk = (key: string) => String(processClaims[key] || '').trim().toLowerCase() === 'yes';
/** Technical origin (punycode) — canonical, sitemap, og:url, schema. */
export const SITE_URL = `https://${cfg.site.domain_ascii}`;
/** Display domain (Arabic). */
export const DOMAIN_DISPLAY: string = cfg.site.domain;
export const isLive = cfg.site.launch_mode === 'live';
export const orPlaceholder = (v: unknown) => (v ? String(v) : '[OWNER TO CONFIRM]');
export const whatsappDigits = String(business.whatsapp || '').replace(/\D/g, '');
export const offerBarItems: string[] = cfg.offer_bar_items || [];
export const services: string[] = cfg.scope?.services || [];
export const serviceAreas: string[] = business.service_areas || [];

const phoneDigits = String(business.phone || '').replace(/\D/g, '');
/** Kuwait mobile: "9808 2881" (local) — always rendered inside <bdi> / dir="ltr". */
export const phoneLocal = phoneDigits.startsWith('965') && phoneDigits.length === 11
  ? `${phoneDigits.slice(3, 7)}\u00A0${phoneDigits.slice(7)}` : String(business.phone || '');
export const phoneIntl = phoneDigits ? `+965\u00A0${phoneLocal}` : '';
export const telHref = phoneDigits ? `tel:+${phoneDigits}` : '';
/** Direct WhatsApp link with a short prefilled Arabic message incl. display domain + path (lead attribution). */
export const waHref = (path: string, text?: string) =>
  whatsappDigits
    ? `https://wa.me/${whatsappDigits}?text=${encodeURIComponent(text || `${leadCapture?.whatsapp_greeting || 'السلام عليكم'} (${cfg.site.domain}${decodeURI(path)})`)}`
    : '';
