# Content gaps and review items (from the legacy migration)

All copy was carried over 1:1 from saycheers.com (crawled Dec 2026). Nothing was rewritten and no new
claims were added. The items below need a decision or input from Cheers before launch.

## Needs approval (health / advertising claims)
Carried over as-is; must be reviewed against BPOM / advertising rules before launch:
- Product pages: Cheers Alkaline benefits list (e.g. "Menyeimbangkan pH Tubuh", "Sebagai Antioksidan Radikal Bebas", "Ramah GERD dan Maag"); Galon copy ("melindungi dari paparan radikal bebas", "mendukung proses detoksifikasi").
- Home testimonials (e.g. "mencegah dehidrasi", "meminimalkan risiko kram otot", "kalori nol").
- Articles (108) contain health statements written 2016–2026 by the content partner.

## Missing English (legacy showed Indonesian on the EN version)
- Product "why" blocks for Cheers Alkaline and Cheers Galon; Alkaline benefits list (rendered in ID, marked `lang="id"`).
- Celebration of Life: section body copy is Indonesian on EN.
- Brand Story closing quote is Indonesian on EN.
- Sustainability (ID page): "Sustainable Initiatives / Discover how Cheers…" block is English on the ID page.
- Testimonials are Indonesian on both versions.
- 22 of 108 articles have no English version (incl. all recent ones): they are published in ID only, with no EN URL (no thin duplicates).

## Broken on the legacy site already
- 11 inline images in 2 "Story of the Week" articles point to deleted WordPress uploads (2019); removed. See `migration/article-import-report.txt`.
- Product meta descriptions are cut mid-sentence (160 chars); EN product descriptions for Alkaline/Galon are Indonesian.
- Several article titles are ALL CAPS (kept for parity; recommend sentence case).

## Placeholders to replace
- All images under `src/assets/legacy/` (low-res, from the old site) → approved hi-res assets.
- Logo: only a raster PNG exists ("LOGO 25 BDW + REGISTER.png"); need SVG for crisp header/favicons (`npm run icons`).
- New pages `/horeca` and `/distributor`: functional draft copy, needs marketing copy.
- WhatsApp number `6287777243377` (from Instagram) – unverified.
