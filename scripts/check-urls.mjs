#!/usr/bin/env node
// URL parity check: every URL Google knows from the legacy site must resolve on the new site,
// either 200 at the same path or ONE 301 hop to a 200 page.
//
//   npm run check:urls -- --dist                 # after `npm run build`: checks files in dist/
//   npm run check:urls -- --base https://staging-url   # checks a live deployment over HTTP
//
// For Vercel deployments behind protection set VERCEL_BYPASS=<protection bypass secret>.
// Exit code 1 on any failure, so it can gate CI and the production cutover.
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';

const args = process.argv.slice(2);
const base = args.includes('--base') ? args[args.indexOf('--base') + 1]?.replace(/\/$/, '') : null;
const mode = base ? 'http' : 'dist';

// --- inputs -----------------------------------------------------------------
function parseCsv(text) {
  const rows = [];
  let row = [], field = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) { if (c === '"' && text[i + 1] === '"') { field += '"'; i++; } else if (c === '"') q = false; else field += c; }
    else if (c === '"') q = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else if (c !== '\r') field += c;
  }
  if (field || row.length) { row.push(field); rows.push(row); }
  const [head, ...rest] = rows;
  return rest.filter((r) => r.length > 1).map((r) => Object.fromEntries(head.map((h, i) => [h, r[i] ?? ''])));
}
const inventory = parseCsv(readFileSync('migration/url-inventory.csv', 'utf8'));
const { redirects } = JSON.parse(readFileSync('deploy/redirects.json', 'utf8'));
const redirectMap = new Map(redirects.map((r) => [r.from, r.to]));

// Every legacy path, plus the EN equivalents of pages (new URLs, must exist too).
const expected = new Map();
for (const r of inventory) {
  expected.set(r.old_path, redirectMap.get(r.old_path) ?? r.old_path);
}
for (const p of ['/', '/brand-story', '/sustainability', '/celebration-of-life', '/blog', '/product/cheers-alkaline', '/product/cheers-natural', '/product/cheers-galon', '/horeca', '/distributor']) {
  expected.set(p === '/' ? '/en' : `/en${p}`, p === '/' ? '/en' : `/en${p}`);
  if (!expected.has(p)) expected.set(p, p);
}

// --- checks -------------------------------------------------------------------
const fileFor = (p) => (p === '/' ? 'dist/index.html' : join('dist', `${p}.html`));
const headers = process.env.VERCEL_BYPASS ? { 'x-vercel-protection-bypass': process.env.VERCEL_BYPASS } : {};

async function checkHttp(path, target) {
  const res = await fetch(base + path, { redirect: 'manual', headers });
  if (path === target) return res.status === 200 ? null : `expected 200, got ${res.status}`;
  if (![301, 308].includes(res.status)) return `expected 301 -> ${target}, got ${res.status}`;
  const loc = new URL(res.headers.get('location'), base);
  if (loc.pathname !== target) return `redirects to ${loc.pathname}, expected ${target}`;
  const hop = await fetch(loc, { redirect: 'manual', headers });
  return hop.status === 200 ? null : `redirect target ${target} returned ${hop.status} (redirect chain?)`;
}

function checkDist(path, target) {
  if (path !== target && !redirectMap.has(path)) return `no redirect configured to ${target}`;
  if (!existsSync(fileFor(target))) return `missing ${fileFor(target)}`;
  return null;
}

const failures = [];
for (const [path, target] of expected) {
  const err = mode === 'http' ? await checkHttp(path, target).catch((e) => e.message) : checkDist(path, target);
  if (err) failures.push(`${path}: ${err}`);
}

// Canonical sanity on a built page (dist mode) or live page (http mode).
const sample = '/brand-story';
const html = mode === 'http' ? await (await fetch(base + sample, { headers })).text() : readFileSync(fileFor(sample), 'utf8');
if (!html.includes('<link rel="canonical" href="https://www.saycheers.com/brand-story">')) failures.push(`${sample}: canonical tag missing or wrong`);

console.log(`[${mode}] checked ${expected.size} URLs (${inventory.length} legacy + EN/new pages)`);
if (failures.length) {
  console.error(`FAIL ${failures.length}:\n` + failures.map((f) => `  - ${f}`).join('\n'));
  process.exit(1);
}
console.log('OK: every legacy URL resolves (200 or a single 301 to a 200 page).');
