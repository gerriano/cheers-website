import { SITE_URL, SITE_NAME, ORG, CONTACT, SOCIAL } from '@/config/site';

const abs = (p: string) => new URL(p, SITE_URL).href;

export function organization() {
  return {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    '@id': `${SITE_URL}/#organization`,
    name: SITE_NAME,
    legalName: ORG.legalName,
    url: SITE_URL,
    logo: abs('/apple-touch-icon.png'),
    foundingDate: String(ORG.foundingYear),
    address: {
      '@type': 'PostalAddress',
      streetAddress: ORG.address.street,
      addressLocality: ORG.address.locality,
      addressRegion: ORG.address.region,
      postalCode: ORG.address.postalCode,
      addressCountry: ORG.address.country,
    },
    contactPoint: [{ '@type': 'ContactPoint', telephone: '+62-807-1-243377', email: CONTACT.email, contactType: 'customer service', areaServed: 'ID', availableLanguage: ['id', 'en'] }],
    sameAs: Object.values(SOCIAL),
  };
}

export function website() {
  return { '@context': 'https://schema.org', '@type': 'WebSite', '@id': `${SITE_URL}/#website`, url: SITE_URL, name: SITE_NAME, publisher: { '@id': `${SITE_URL}/#organization` }, inLanguage: ['id-ID', 'en-US'] };
}

export function breadcrumbs(items: { name: string; path: string }[]) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((it, i) => ({ '@type': 'ListItem', position: i + 1, name: it.name, item: abs(it.path) })),
  };
}

export function product(p: { name: string; description: string; path: string; images: string[]; variants: { size: string; type: string }[] }) {
  // No offers/price: prices differ per channel and region; add once Cheers provides them.
  return {
    '@context': 'https://schema.org',
    '@type': 'ProductGroup',
    name: p.name,
    description: p.description,
    url: abs(p.path),
    image: p.images.map(abs),
    brand: { '@type': 'Brand', name: SITE_NAME },
    manufacturer: { '@id': `${SITE_URL}/#organization` },
    variesBy: ['https://schema.org/size'],
    hasVariant: p.variants.map((v) => ({ '@type': 'Product', name: `${p.name} ${v.size}`, size: v.size, category: v.type })),
  };
}

export function article(a: { title: string; description: string; path: string; image?: string; date: Date; updated?: Date; locale: string }) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BlogPosting',
    headline: a.title,
    description: a.description,
    mainEntityOfPage: abs(a.path),
    image: a.image ? [abs(a.image)] : undefined,
    datePublished: a.date.toISOString(),
    dateModified: (a.updated ?? a.date).toISOString(),
    inLanguage: a.locale === 'id' ? 'id-ID' : 'en-US',
    author: { '@type': 'Organization', name: 'Cheers Team', url: SITE_URL },
    publisher: { '@id': `${SITE_URL}/#organization` },
  };
}
