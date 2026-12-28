# saycheers.com

Website for Cheers — Better Drinking Water (PT Atlantic Biruraya). Static site built with Astro,
GSAP + Lenis for scroll motion, bilingual (Indonesian at `/`, English at `/en`).

`main` is the production branch.

## Develop
```bash
npm install
npm run dev          # http://localhost:4321
npm run build        # static output in dist/
npm run check        # type check
npm run check:urls -- --dist   # every legacy URL must resolve (run after build)
```

## Where things live
| What | Where |
| --- | --- |
| Articles (edited by the content partner / CMS) | `src/content/articles/<id\|en>/<category>/<slug>.md` |
| Product data | `src/data/products.json` |
| Page copy migrated from the old site | `src/data/pages/*.json` |
| Brand / contact / marketplace links | `src/config/site.ts` |
| Design tokens (placeholder until brand guideline) | `src/styles/tokens.css` |
| Redirects (source of truth) | `deploy/redirects.json` → `npm run redirects` |
| Migration baseline (URL inventory, SEO audit) | `migration/` |
| Launch checklist, content gaps | `docs/` |
| Landing page for recycheers.saycheers.com (Laravel view, not part of this build) | `recycheers/` |

## Environment
See `.env.example`. Staging must keep `SITE_INDEXABLE=false` and `PUBLIC_GTM_ENABLED=false`.
