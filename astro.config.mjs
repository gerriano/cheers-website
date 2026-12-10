// @ts-check
import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

// Production canonical host. Google already indexes the www host and the
// legacy canonical tags use it, so every variant 301s here (see vercel.json).
const SITE = 'https://www.saycheers.com';

export default defineConfig({
  site: SITE,
  output: 'static',
  // Legacy URLs have no trailing slash; keep them byte-identical.
  trailingSlash: 'never',
  build: { format: 'file' },
  i18n: {
    locales: ['id', 'en'],
    defaultLocale: 'id',
    // Indonesian stays at the root (same paths as the legacy site), English under /en.
    routing: { prefixDefaultLocale: false },
  },
  image: {
    responsiveStyles: true,
  },
  prefetch: { prefetchAll: false, defaultStrategy: 'hover' },
  integrations: [
    sitemap({
      i18n: { defaultLocale: 'id', locales: { id: 'id-ID', en: 'en-US' } },
      filter: (page) => !/\/404$/.test(page),
    }),
  ],
});
