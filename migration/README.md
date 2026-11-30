# Migration baseline: saycheers.com (legacy React SPA)

Snapshot of the legacy site, captured by rendering every page in a headless
browser (the legacy site is a client-side React app, so plain HTTP fetches
return an empty `<div id="root">`). Both languages were captured: Indonesian
(the default) and English (toggled with the legacy language switcher).

| File | What it is |
| --- | --- |
| `url-inventory.csv` | Every legacy URL found (sitemap + crawl + blog tabs): titles, meta, canonical, detected issues, and the proposed URL/action in the new site. |
| `content/*.json` | Cleaned text content per page (nav/footer stripped), headings, images, embeds, per language. Source material for the rebuild and the CMS import. |
| `seo-audit.md` | Technical SEO findings on the legacy site and the migration rules that protect existing rankings. |
| `summary.json` | Counts per page type and per issue. |

Ground rules for the new site (details in `seo-audit.md`):

1. Every legacy URL that has content keeps the **exact same path** (Indonesian at
   the root). English moves to `/en/...`.
2. Dead or duplicate legacy URLs get a **single-hop 301** to the closest live page.
3. One canonical host: `https://www.saycheers.com`. All other variants 301 to it.
4. Before go-live, an automated check must confirm that every row in
   `url-inventory.csv` returns 200, or a single 301 that lands on a 200.

> Status: 31 articles returned "Failed to load" (HTTP 429 from the legacy API)
> during the first capture and are being re-captured politely. Rows flagged
> `API failed during crawl - content not captured` will be refreshed.
