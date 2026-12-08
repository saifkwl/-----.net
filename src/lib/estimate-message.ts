// src/lib/estimate-message.ts — builds the Arabic WhatsApp message of the 1-step form (pure function).
export function buildMessage(d: Record<string, string>, greeting: string, domain: string, path: string): string {
  const line = (label: string, v?: string) => (v && v.trim() ? `${label}: ${v.trim()}` : '');
  return [
    greeting || 'السلام عليكم، أحتاج فني تكييف',
    line('الخدمة / المشكلة', d.service),
    line('المنطقة', d.area),
    line('الاسم', d.name),
    line('تفاصيل', d.details),
    `أُرسلت من: ${domain}${path}`,
  ].filter(Boolean).join('\n');
}
