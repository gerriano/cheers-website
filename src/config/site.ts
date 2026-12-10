// Single source of truth for brand, contact and channel data.
// Items marked UNVERIFIED come from public sources (legacy site, Instagram)
// and must be confirmed by Cheers before launch.

export const SITE_URL = 'https://www.saycheers.com';
export const SITE_NAME = 'Cheers';
export const TAGLINE = 'Better Drinking Water';

export const ORG = {
  legalName: 'PT Atlantic Biruraya',
  foundingYear: 1995,
  address: {
    street: 'Jl. Raya Surabaya-Malang KM. 52,2',
    locality: 'Pandaan',
    region: 'Jawa Timur',
    postalCode: '67161',
    country: 'ID',
  },
};

export const CONTACT = {
  // Shown in the legacy site header.
  email: 'info@cheersindonesia.com',
  hotline: '0807-1-243377',
  hotlineLabel: '0807 - 1 - CHEERS (243377)',
  // UNVERIFIED: from Instagram posts ("WA CENTER CHEERS").
  whatsapp: '6287777243377',
};

export const SOCIAL = {
  instagram: 'https://instagram.com/cheerswater',
  facebook: 'https://www.facebook.com/CheersWater/',
  youtube: 'https://www.youtube.com/c/Saycheers',
  linkedin: 'https://id.linkedin.com/showcase/cheers-healthy-drinking-water/',
};

export const MARKETPLACE = {
  shopee: 'https://shopee.co.id/cheersalkalineofficial',
  tokopedia: 'https://www.tokopedia.com/cheersalkaline',
};

// Gallon subscription service areas (from the "Video Berlangganan Galon" Drive folder).
export const SUBSCRIPTION_REGIONS = ['Jawa Timur', 'Jabodetabek', 'Yogyakarta', 'Semarang', 'Luar Kota'] as const;

// Per-product accent colours from the legacy stylesheet (placeholder until the brand guideline arrives).
export const PRODUCT_THEME = {
  company: '#00AEE6',
  alkaline: '#ED1C24',
  natural: '#72BF44',
  galon: '#2959AA',
} as const;

export const ENV = {
  indexable: import.meta.env.SITE_INDEXABLE === 'true',
  gtmEnabled: import.meta.env.PUBLIC_GTM_ENABLED === 'true',
  gtmId: import.meta.env.PUBLIC_GTM_ID || 'GTM-TKKV9228',
};
