// src/lib/schema.ts — JSON-LD builders. Only real facts from site.config.yaml; empty fields are omitted.
import { SITE_URL, site, business, serviceAreas } from '../config/site';

const clean = (o: Record<string, unknown>) =>
  Object.fromEntries(Object.entries(o).filter(([, v]) => v !== '' && v !== undefined && v !== null && !(Array.isArray(v) && v.length === 0)));

export const BUSINESS_ID = `${SITE_URL}/#business`;
const areaServed = () => [
  { '@type': 'Country', name: 'الكويت' },
  ...serviceAreas.map((name: string) => ({ '@type': 'AdministrativeArea', name })),
];

/** Site-wide business entity (HVACBusiness). Hours only because the owner confirmed 24/7. */
export function businessSchema() {
  return clean({
    '@context': 'https://schema.org',
    '@type': 'HVACBusiness',
    '@id': BUSINESS_ID,
    name: business.display_name || site.site_name,
    url: `${SITE_URL}/`,
    telephone: business.phone || undefined,
    email: business.email || undefined,
    image: `${SITE_URL}/og-default.png`,
    logo: `${SITE_URL}/icon-512.png`,
    inLanguage: 'ar-KW',
    address: { '@type': 'PostalAddress', addressCountry: 'KW' },
    areaServed: areaServed(),
    openingHoursSpecification: business.hours === '24/7' ? [{
      '@type': 'OpeningHoursSpecification',
      dayOfWeek: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'],
      opens: '00:00', closes: '23:59',
    }] : undefined,
  });
}

export function websiteSchema() {
  return { '@context': 'https://schema.org', '@type': 'WebSite', '@id': `${SITE_URL}/#website`, url: `${SITE_URL}/`,
    name: site.site_name, inLanguage: 'ar-KW', publisher: { '@id': BUSINESS_ID } };
}

export function breadcrumbSchema(items: { name: string; path: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((it, i) => clean({
      '@type': 'ListItem', position: i + 1, name: it.name,
      item: i < items.length - 1 ? `${SITE_URL}${it.path}` : undefined,
    })),
  };
}

export function serviceSchema(o: { name: string; path: string; description: string; serviceType?: string; area?: string }) {
  return clean({
    '@context': 'https://schema.org', '@type': 'Service',
    name: o.name, serviceType: o.serviceType || o.name, description: o.description,
    url: `${SITE_URL}${o.path}`, provider: { '@id': BUSINESS_ID },
    areaServed: o.area ? { '@type': 'AdministrativeArea', name: o.area } : areaServed(),
  });
}

/** Only for FAQs that are visible on the page, with the same text. */
export function faqSchema(faqs: { q: string; a: string }[]) {
  return {
    '@context': 'https://schema.org', '@type': 'FAQPage',
    mainEntity: faqs.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })),
  };
}

export function articleSchema(o: { headline: string; path: string; description: string; published: string; modified: string }) {
  return {
    '@context': 'https://schema.org', '@type': 'Article', inLanguage: 'ar-KW',
    headline: o.headline, description: o.description, mainEntityOfPage: `${SITE_URL}${o.path}`,
    datePublished: o.published, dateModified: o.modified,
    author: { '@id': BUSINESS_ID }, publisher: { '@id': BUSINESS_ID }, image: `${SITE_URL}/og-default.png`,
  };
}
