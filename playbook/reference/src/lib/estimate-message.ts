// src/lib/estimate-message.ts — builds the WhatsApp estimate message (pure function, unit-testable).
export function buildMessage(d: Record<string, string>, domain: string, path: string, offer = ''): string {
  const line = (label: string, v?: string) => (v && v.trim() ? `${label}: ${v.trim()}` : '');
  return [
    "Hi! I'd like a FREE estimate.",
    [line('Service', d.service), line('Property', d.property), line('Area', [d.area, d.zip].filter(Boolean).join(' '))].filter(Boolean).join(' | '),
    line('Urgency', d.urgency),
    [line('Name', d.name), line('Phone', d.phone)].filter(Boolean).join(' | '),
    line('Details', d.details),
    offer ? `Offer: ${offer}` : '',
    `Sent from: ${domain}${path}`,
  ].filter(Boolean).join('\n');
}
