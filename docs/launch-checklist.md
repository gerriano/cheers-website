# Launch checklist (cutover saycheers.com → new site)

Target: Q2 2027. Avoid launching in the 2 weeks around Ramadan/Lebaran (traffic + search volatility).
Owner of each line must tick it before DNS is switched.

## Before cutover
- [ ] Brand guideline applied; legacy placeholder images replaced by approved hi-res assets.
- [ ] All copy approved by Cheers (see `docs/content-gaps.md`), incl. health-claim review of product pages, testimonials and articles.
- [ ] WhatsApp number(s) confirmed (`src/config/site.ts` → `CONTACT.whatsapp` is UNVERIFIED).
- [ ] Lead form endpoint live and tested end-to-end: `PUBLIC_LEAD_ENDPOINT` delivers to the internal sales / call-centre inbox (per region if required).
- [ ] CMS chosen with the IT team and the content partner trained; content freeze on the legacy admin from T-3 days, last articles re-imported.
- [ ] GTM container `GTM-TKKV9228` audited: GA4, Meta Pixel, TikTok Pixel, Clarity fire once each (no double counting); `generate_lead`, `whatsapp_click`, `marketplace_click` events mapped.
- [ ] Google Search Console export saved (Performance 16 months: pages + queries; Links; Pages/indexing) as the baseline.
- [ ] `npm run check:urls -- --base <staging-url>` passes (every legacy URL 200 or a single 301 → 200).
- [ ] Lighthouse mobile ≥ 90 performance / 100 SEO / ≥ 95 accessibility on home, product, article.

## Cutover day
- [ ] Production env: `SITE_INDEXABLE=true`, `PUBLIC_GTM_ENABLED=true` (staging keeps both `false`).
- [ ] Hosting config generated from `deploy/redirects.json` (`npm run redirects`): Vercel → `vercel.json`; Apache → `deploy/apache/.htaccess`; Nginx → `deploy/nginx/saycheers.conf`.
- [ ] `https://saycheers.com/*` and `http://*` → `https://www.saycheers.com/*` in ONE hop.
- [ ] `robots.txt` on production says `Allow: /` + sitemap (staging says `Disallow: /`). **Check this by hand.**
- [ ] `npm run check:urls -- --base https://www.saycheers.com` passes.
- [ ] Submit `https://www.saycheers.com/sitemap-index.xml` in Search Console; request indexing for home, 3 products, top 10 articles.

## After cutover (weeks 1–8)
- [ ] Daily for week 1: Search Console coverage/404s, GA4 organic sessions vs baseline, lead volume.
- [ ] Keep the legacy backend reachable for 90 days for rollback; do not delete old images until Google has recrawled.
- [ ] Rotate the credentials that were exposed in the legacy JS bundle (see security note to the IT team).
