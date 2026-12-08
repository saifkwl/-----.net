// src/lib/schema.ts — JSON-LD builders. Only real facts from site.config.yaml; empty fields are omitted.
import { SITE_URL, site, business } from '../config/site';

const clean = (o: Record<string, unknown>) =>
  Object.fromEntries(Object.entries(o).filter(([, v]) => v !== '' && v !== undefined && v !== null && !(Array.isArray(v) && v.length === 0)));

export const BUSINESS_ID = `${SITE_URL}/#business`;

/** Site-wide business entity — put on every page (or at least home, about, contact, service pages). */
export function businessSchema() {
  const areas = business.service_areas || [];
  return clean({
    '@context': 'https://schema.org',
    '@type': 'RoofingContractor',
    '@id': BUSINESS_ID,
    name: business.display_name || site.site_name,
    url: `${SITE_URL}/`,
    telephone: business.phone || undefined,
    email: business.email || undefined,
    image: `${SITE_URL}/og-default.png`,
    logo: `${SITE_URL}/icon-512.png`,
    address: business.show_street_address && business.street_address
      ? { '@type': 'PostalAddress', streetAddress: business.street_address, addressLocality: 'New York', addressRegion: 'NY', addressCountry: 'US' }
      : { '@type': 'PostalAddress', addressLocality: 'New York', addressRegion: 'NY', addressCountry: 'US' },
    areaServed: areas.map((name: string) => ({ '@type': 'Place', name: `${name}, NY` })),
  });
}

export function breadcrumbSchema(items: { name: string; path: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((it, i) => clean({
      '@type': 'ListItem', position: i + 1, name: it.name,
      item: i < items.length - 1 ? `${SITE_URL}${it.path}` : undefined, // last item = current page
    })),
  };
}

export function serviceSchema(o: { name: string; path: string; description: string; serviceType?: string }) {
  return clean({
    '@context': 'https://schema.org', '@type': 'Service',
    name: o.name, serviceType: o.serviceType || o.name, description: o.description,
    url: `${SITE_URL}${o.path}`, provider: { '@id': BUSINESS_ID },
    areaServed: (business.service_areas || []).map((n: string) => ({ '@type': 'Place', name: `${n}, NY` })),
  });
}

/** Only for FAQs that are visible on the page, with the same text. */
export function faqSchema(faqs: { q: string; a: string }[]) {
  return {
    '@context': 'https://schema.org', '@type': 'FAQPage',
    mainEntity: faqs.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })),
  };
}

/** Guides / cost pages. Dates must be real (published = first build, modified = last real update). */
export function articleSchema(o: { headline: string; path: string; description: string; published: string; modified: string }) {
  return {
    '@context': 'https://schema.org', '@type': 'Article',
    headline: o.headline, description: o.description, mainEntityOfPage: `${SITE_URL}${o.path}`,
    datePublished: o.published, dateModified: o.modified,
    author: { '@id': BUSINESS_ID }, publisher: { '@id': BUSINESS_ID },
  };
}
