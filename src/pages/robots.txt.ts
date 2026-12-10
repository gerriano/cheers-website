import type { APIRoute } from 'astro';
import { ENV, SITE_URL } from '@/config/site';

// Staging (SITE_INDEXABLE !== 'true') blocks everything; production allows all and lists the sitemap.
export const GET: APIRoute = () => {
  const body = ENV.indexable
    ? `User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap-index.xml\n`
    : 'User-agent: *\nDisallow: /\n';
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
