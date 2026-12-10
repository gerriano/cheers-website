#!/usr/bin/env node
// Import legacy articles (captured HTML, ID + EN) into the Astro content collection
// as Markdown files, so a git-based CMS can edit them later.
//
//   node scripts/migration/import-articles.mjs <capture-dir>
//
// - Sanitises the legacy HTML (no inline styles/spans/scripts), converts to Markdown.
// - Downloads covers and inline images into src/assets/blog/ (Astro optimises them).
// - Rewrites internal links to the new URL structure (same paths, no host).
// - Keeps the legacy URL in `legacyPath` for redirect/parity checks.
import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync, statSync } from 'node:fs';
import { join, dirname, relative, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import sanitizeHtml from 'sanitize-html';
import TurndownService from 'turndown';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const CAPTURE = process.argv[2];
if (!CAPTURE) throw new Error('usage: import-articles.mjs <capture-dir>');
const CONTENT = join(ROOT, 'src/content/articles');
const ASSETS = join(ROOT, 'src/assets/blog');
const UA = 'Mozilla/5.0 (compatible; cheers-migration/1.0)';

const MONTHS = {
  jan: 1, feb: 2, mar: 3, apr: 4, mei: 5, may: 5, jun: 6, jul: 7, agu: 8, aug: 8, agt: 8,
  sep: 9, sept: 9, okt: 10, oct: 10, nov: 11, des: 12, dec: 12,
};
function isoDate(s) {
  const m = /^(\d{1,2}) (\w+) (\d{4})$/.exec(s?.trim() ?? '');
  if (!m) return null;
  const mo = MONTHS[m[2].toLowerCase()];
  if (!mo) throw new Error(`unknown month in "${s}"`);
  return `${m[3]}-${String(mo).padStart(2, '0')}-${m[1].padStart(2, '0')}`;
}

function fileNameFor(url, base) {
  const ext = (extname(new URL(url).pathname) || '.jpg').toLowerCase().replace('.jpeg', '.jpg');
  return `${base}${ext}`;
}

async function download(url, dest) {
  if (existsSync(dest) && statSync(dest).size > 0) return true;
  mkdirSync(dirname(dest), { recursive: true });
  for (let attempt = 1; attempt <= 3; attempt++) {
    try {
      const res = await fetch(url, { headers: { 'User-Agent': UA } });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const type = res.headers.get('content-type') ?? '';
      // Dead WordPress uploads return the SPA's HTML shell with 200: treat as missing.
      if (!type.startsWith('image/')) { console.warn(`  NOT AN IMAGE (${type}) ${url}`); return false; }
      writeFileSync(dest, Buffer.from(await res.arrayBuffer()));
      await new Promise((r) => setTimeout(r, 400));
      return true;
    } catch (e) {
      console.warn(`  retry ${attempt} ${url}: ${e.message}`);
      await new Promise((r) => setTimeout(r, 3000 * attempt));
    }
  }
  console.warn(`  FAILED ${url}`);
  return false;
}

function cleanDescription(desc, html) {
  let d = (desc ?? '').replace(/\s+/g, ' ').trim();
  if (!d || /\.\.\.$|…$/.test(d)) {
    const text = sanitizeHtml(html, { allowedTags: [], allowedAttributes: {} }).replace(/\s+/g, ' ').trim();
    d = text;
  }
  if (d.length > 158) d = d.slice(0, 155).replace(/\s+\S*$/, '') + '…';
  return d;
}

const SANITIZE = {
  allowedTags: ['p', 'br', 'strong', 'b', 'em', 'i', 'u', 'a', 'ul', 'ol', 'li', 'h2', 'h3', 'h4', 'blockquote', 'img', 'table', 'thead', 'tbody', 'tr', 'th', 'td'],
  allowedAttributes: { a: ['href'], img: ['src', 'alt'] },
  transformTags: { b: 'strong', i: 'em', h1: 'h2' },
  exclusiveFilter: (frame) => frame.tag === 'p' && !frame.text.trim() && !frame.mediaChildren?.length,
};

const td = new TurndownService({ headingStyle: 'atx', bulletListMarker: '-', emDelimiter: '_', strongDelimiter: '**' });
td.keep(['table', 'thead', 'tbody', 'tr', 'th', 'td']);

function rewriteLink(href, locale, report) {
  try {
    const u = new URL(href, 'https://www.saycheers.com');
    if (!/(^|\.)saycheers\.com$/.test(u.hostname)) return href;
    let p = u.pathname.replace(/\/+$/, '') || '/';
    if (/^\/blog\/view\/[^/]+\/\d+$/.test(p)) report.push(`numeric legacy link ${p}`);
    if (locale === 'en' && !p.startsWith('/en')) p = p === '/' ? '/en' : `/en${p}`;
    return p + u.hash;
  } catch {
    return href;
  }
}

function yamlString(s) {
  return JSON.stringify(s ?? '');
}

const files = readdirSync(CAPTURE).filter((f) => f.endsWith('.json'));
const report = [];
let written = 0;
for (const f of files) {
  const rec = JSON.parse(readFileSync(join(CAPTURE, f), 'utf8'));
  const { category, slug, path: legacyPath } = rec;
  // Cover is shared by both locales.
  const coverSrc = rec.id?.cover?.src ?? rec.en?.cover?.src;
  let coverFile = null;
  if (coverSrc) {
    const dest = join(ASSETS, 'covers', fileNameFor(coverSrc, slug));
    if (await download(coverSrc, dest)) coverFile = dest;
  }
  for (const locale of ['id', 'en']) {
    const a = rec[locale];
    if (!a) continue;
    const outFile = join(CONTENT, locale, category, `${slug}.md`);
    const linkReport = [];
    // Legacy editors used <br><br> instead of paragraphs: turn those into real paragraph breaks.
    let html = sanitizeHtml(a.html.replace(/(\s*<br\s*\/?>\s*(&nbsp;)?\s*){2,}/gi, '</p><p>'), SANITIZE);
    // Inline images: download and point at the local copy (relative to the .md file).
    const inline = [...html.matchAll(/<img[^>]*src="([^"]+)"/g)].map((m) => m[1]);
    let n = 0;
    for (const src of inline) {
      if (!src.startsWith('http')) continue;
      const dest = join(ASSETS, 'inline', fileNameFor(src, `${slug}-${++n}`));
      if (await download(src, dest)) html = html.split(src).join(relative(dirname(outFile), dest));
      else {
        // Image is already broken on the legacy site: drop it rather than ship a broken <img>.
        html = html.replace(new RegExp(`<img[^>]*src="${src.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}"[^>]*>`, 'g'), '');
        linkReport.push(`dropped dead image ${src}`);
      }
    }
    html = html.replace(/<a href="([^"]+)"/g, (_, href) => `<a href="${rewriteLink(href, locale, linkReport)}"`);
    const body = td.turndown(html).replace(/\n{3,}/g, '\n\n').trim();
    const date = isoDate(a.date ?? rec.id?.date);
    if (!date) report.push(`${locale} ${legacyPath}: no date`);
    const fm = [
      '---',
      `title: ${yamlString(a.title)}`,
      `description: ${yamlString(cleanDescription(a.description, a.html))}`,
      `date: ${date}`,
      `category: ${category}`,
      coverFile ? `cover: ${yamlString(relative(dirname(outFile), coverFile))}` : null,
      coverFile ? `coverAlt: ${yamlString(a.cover?.alt || a.title)}` : null,
      a.readMin ? `readMin: ${a.readMin}` : null,
      // The legacy site served EN from the same URL via a cookie, so only ID has a legacy URL.
      locale === 'id' ? `legacyPath: ${yamlString(legacyPath)}` : null,
      '---',
      '',
    ].filter((l) => l !== null);
    mkdirSync(dirname(outFile), { recursive: true });
    writeFileSync(outFile, fm.join('\n') + body + '\n');
    written++;
    for (const r of linkReport) report.push(`${locale} ${legacyPath}: ${r}`);
  }
  if (!rec.en) report.push(`no distinct EN version: ${legacyPath}`);
}
console.log(`articles written: ${written} files from ${files.length} captures`);
if (report.length) console.log(report.map((r) => `  - ${r}`).join('\n'));
