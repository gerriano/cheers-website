# Legacy SEO audit + migration rules

Captured 2026-11-30 from the live site. Numbers come from `url-inventory.csv`.

## What Google currently indexes

- Indonesian content, mostly on `https://www.saycheers.com/...` (the legacy
  canonical tags also use `www`). → **Canonical host for the new site: `www`.**
- Inbound links exist from Wikipedia (id), LinkedIn, Indonetwork blog, Facebook
  posts, marketplace listings. They point at specific legacy URLs, so those URLs
  must keep working.

## Defects on the legacy site (these suppress rankings today)

| # | Defect | Scope | Impact |
| --- | --- | --- | --- |
| 1 | Content is rendered client-side; the HTML response is an empty `<div id="root">` with the generic title `Saycheers.com` | all pages | Google must render JS to see anything (slower, less reliable). Social/WhatsApp previews never see page content. |
| 2 | Article `<link rel="canonical">` points to `/blog/<category>/<slug>` (without `/view/`), which renders a 404 page | 77 of 77 captured articles | Tells Google the "real" version is a page that does not exist. |
| 3 | `<html lang="en">` on Indonesian content | 122 pages | Wrong language signal. |
| 4 | No host/protocol normalisation: `http`, `https`, `www`, non-`www`, trailing slash and `/index.html` all answer 200 | every URL | Up to ~8 duplicate variants per page. |
| 5 | Soft 404: unknown URLs answer HTTP 200 with a "404" page | every unknown URL | Junk URLs can be indexed. |
| 6 | URLs in the sitemap that render 404 (`/about`, `/celebration`, ...) and non-pages (`/server-error`, `site.webmanifest`); `www` and non-`www` mixed | sitemap | Wasted crawl, mixed host signals. |
| 7 | Missing meta description | 1 pages | Google writes its own snippet. |
| 8 | Articles load from a rate-limited API at view time; when it returns 429 the visitor (and a crawler) gets "Failed to load article" | all articles | A crawl burst can see error pages instead of content. Observed during this audit. |
| 9 | Legacy numeric article links (e.g. `/blog/view/story-of-the-week/100`, shared on Facebook) now show "Error" | unknown count | Lost link equity. Needs the old id→slug map from the CMS owner. |
| 10 | No `<h1>` on key pages: `/`, `/blog`, `/brand-story`, `/sustainability` | 5 pages | Weak topical signal on the most important pages. |
| 11 | `robots.txt` is a leftover from a WordPress calendar plugin | site | Harmless but stale. |
| 12 | Mobile header contact links are broken (`mailto:Email`, `tel:No. Telp`) | all pages | Mobile visitors cannot tap to email/call. Not SEO, but a conversion leak. |

## Migration rules (how rankings are protected)

1. **Baseline first.** Export from Google Search Console before launch:
   Performance (pages + queries, last 16 months), Links (top linked pages),
   Pages/indexing report. Plus GA4 organic landing pages. This is what we are
   protecting and what we compare against after launch.
2. **Best redirect is no redirect.** Every legacy URL with content keeps the
   exact same path, including `/blog/view/<category>/<slug>` and
   `/product/<slug>`. Indonesian stays at the root; English is new at `/en/...`.
3. **301 only for dead/duplicate URLs**, one hop, to the closest live page
   (see `action` column). Also 301 the broken canonical targets
   `/blog/<category>/<slug>` → `/blog/view/<category>/<slug>`.
4. **One host, one protocol:** everything 301 → `https://www.saycheers.com`,
   no trailing slash, no `/index.html`.
5. **Content parity:** do not drop or shorten pages that earn traffic. Keep
   title/H1 intent of ranking pages; improve meta descriptions. Prune old
   articles only on evidence (GSC clicks/impressions = 0 for 16 months), with
   301 to a related article or 410.
6. **Fix the technical layer:** static HTML for every page, self-referencing
   canonical, `hreflang` id/en/x-default, correct `lang`, real 404 status,
   clean XML sitemap, structured data (Organization, Product, Article,
   BreadcrumbList), Open Graph image per page.
7. **Staging is `noindex` and access-protected.** Launch checklist removes
   `noindex` (the most common migration failure is shipping with it on).
8. **Launch day:** automated check of every row in `url-inventory.csv`
   (200, or one 301 to a 200); submit the new sitemap in GSC; monitor
   Pages + Performance daily for 2 weeks, weekly for 3 months.
9. **Content freeze at cutover:** articles are still being published on the
   legacy CMS; freeze, do a final sync, then switch.
10. **Timing:** avoid launching right before/during Ramadan; many articles are
   fasting-themed and probably seasonal (verify in GSC).
