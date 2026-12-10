#!/usr/bin/env node
// Builds the commentable review copy of the staging site (published as a claude.ai Artifact).
// The Artifact host serves files at relative paths without clean URLs, and a version holds a
// limited number of files, so this copies a CORE SUBSET of dist/ and rewrites:
//   - absolute links (/brand-story) -> relative files (brand-story.html)
//   - /_astro/* assets -> relative paths, keeping one srcset candidate per image
//   - links to pages outside the subset -> not-in-preview.html
//
//   npm run build && node scripts/build-review-artifact.mjs <out-dir>
import { readFileSync, writeFileSync, mkdirSync, copyFileSync, existsSync, rmSync, readdirSync } from 'node:fs';
import { dirname, join, relative, posix } from 'node:path';

const OUT = process.argv[2];
if (!OUT) throw new Error('usage: build-review-artifact.mjs <out-dir>');
const DIST = 'dist';
const TARGET_W = 800; // preferred srcset candidate width
// The artifact host reserves names starting with "_": serve /_astro/* as assets/*.
const outPath = (a) => a.replace(/^_astro\//, 'assets/');

// Core pages (locale-neutral), published for both ID and EN.
const CORE = ['/', '/brand-story', '/sustainability', '/celebration-of-life', '/product/cheers-alkaline', '/product/cheers-natural', '/product/cheers-galon', '/blog', '/horeca', '/distributor'];
const pages = new Set();
for (const p of CORE) {
  pages.add(p);
  pages.add(p === '/' ? '/en' : `/en${p}`);
}
// The three latest articles per locale (the ones linked from the home page).
for (const loc of ['', '/en']) {
  const home = readFileSync(join(DIST, loc ? 'en.html' : 'index.html'), 'utf8');
  for (const m of home.matchAll(/href="(\/(?:en\/)?blog\/view\/[^"#]+)"/g)) pages.add(m[1]);
}

const fileOf = (p) => (p === '/' ? 'index.html' : `${p.slice(1)}.html`);
const assets = new Set();
const rel = (fromFile, toFile) => {
  const r = posix.relative(posix.dirname(fromFile), toFile);
  return r || posix.basename(toFile);
};

function pickCandidate(srcset) {
  const cands = srcset.split(',').map((s) => s.trim()).filter(Boolean).map((s) => {
    const [url, d = '1x'] = s.split(/\s+/);
    return { url, w: d.endsWith('w') ? parseInt(d, 10) : 0 };
  });
  const withW = cands.filter((c) => c.w);
  if (!withW.length) return cands[0].url;
  return withW.reduce((best, c) => (Math.abs(c.w - TARGET_W) < Math.abs(best.w - TARGET_W) ? c : best)).url;
}

function rewriteHtml(html, file) {
  // Collapse responsive images to one candidate (keeps the artifact under the file limit).
  html = html.replace(/<source[^>]*srcset="[^"]*"[^>]*>/g, '');
  html = html.replace(/<img([^>]*?)\ssrcset="([^"]+)"([^>]*)>/g, (_, a, srcset, b) => {
    const pick = pickCandidate(srcset);
    const rest = (a + b).replace(/\ssrc="[^"]*"/, '').replace(/\ssizes="[^"]*"/, '');
    return `<img src="${pick}"${rest}>`;
  });
  // Assets: /_astro/x, /favicon.ico, /og-default.jpg ...
  html = html.replace(/(["'(\s,=])\/(_astro\/[^"'()\s,]+|favicon\.ico|apple-touch-icon\.png|site\.webmanifest|icon-\d+\.png)/g, (_, pre, asset) => {
    assets.add(asset);
    return pre + rel(file, outPath(asset));
  });
  // Page links.
  html = html.replace(/href="(\/[^"]*)"/g, (_, href) => {
    const [path, hash = ''] = href.split('#');
    const clean = path.replace(/\/+$/, '') || '/';
    const target = pages.has(clean) ? fileOf(clean) : 'not-in-preview.html';
    return `href="${rel(file, target)}${hash ? '#' + hash : ''}"`;
  });
  return html;
}

rmSync(OUT, { recursive: true, force: true });
for (const p of pages) {
  const file = fileOf(p);
  let html = rewriteHtml(readFileSync(join(DIST, file), 'utf8'), file);
  if (file === 'index.html') {
    html = html.replace(/<title>[^<]*<\/title>/, '<title>Cheers Website Staging</title>\n<meta name="claude:search" content="Review copy of the new Cheers drinking water website (Indonesian and English). A marketing site with home, product, brand story, sustainability, blog and lead form pages. Placeholder design on legacy images, open for comments before launch.">');
  }
  mkdirSync(dirname(join(OUT, file)), { recursive: true });
  writeFileSync(join(OUT, file), html);
}

// CSS: rewrite url(/_astro/x) -> url(x); keep only woff2 latin/latin-ext fonts.
for (const a of [...assets]) {
  if (!a.endsWith('.css')) continue;
  let css = readFileSync(join(DIST, a), 'utf8');
  css = css.replace(/url\(\/_astro\/([^)]+)\)/g, (_, f) => {
    if (/\.woff2$/.test(f) && /latin/.test(f)) assets.add(`_astro/${f}`);
    return `url(${f})`;
  });
  mkdirSync(dirname(join(OUT, outPath(a))), { recursive: true });
  writeFileSync(join(OUT, outPath(a)), css);
}
// JS chunks import each other relatively: copy every chunk.
for (const f of readdirSync(join(DIST, '_astro'))) if (f.endsWith('.js')) assets.add(`_astro/${f}`);
for (const a of assets) {
  if (a.endsWith('.css') || !existsSync(join(DIST, a))) continue;
  mkdirSync(dirname(join(OUT, outPath(a))), { recursive: true });
  copyFileSync(join(DIST, a), join(OUT, outPath(a)));
}

writeFileSync(join(OUT, 'not-in-preview.html'), `<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Tidak ada di preview</title>
<style>body{margin:0;font:16px/1.6 system-ui,sans-serif;background:#fff;color:#0b1d26;padding:48px max(5vw,16px)}main{max-width:560px}a{color:#00739a;font-weight:600}</style></head>
<body><main><h1>Halaman ini tidak ada di preview</h1>
<p>Preview ini hanya memuat halaman inti (beranda, produk, brand story, keberlanjutan, celebration of life, blog, form HORECA &amp; distributor, dan 3 artikel terbaru) dalam bahasa Indonesia dan Inggris.</p>
<p>Semua halaman lain, termasuk 108 artikel, ada di staging Vercel.</p>
<p lang="en">This page is not part of the review copy. All other pages, including the 108 articles, are on the Vercel staging site.</p>
<p><a href="index.html">← Kembali ke beranda</a></p></main></body></html>`);

const count = (d) => readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? count(join(d, e.name)) : 1), 0);
console.log(`review artifact: ${pages.size} pages, ${count(OUT)} files -> ${OUT}`);
