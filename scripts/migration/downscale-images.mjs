#!/usr/bin/env node
// Caps source images at a sane size so the repo stays small; Astro generates the responsive variants.
//   node scripts/migration/downscale-images.mjs <dir> [maxWidth=1600]
import sharp from 'sharp';
import { readdirSync, statSync, renameSync } from 'node:fs';
import { join } from 'node:path';
const [dir, maxArg] = process.argv.slice(2);
const MAX = Number(maxArg ?? 1600);
const walk = (d) => readdirSync(d).flatMap((f) => { const p = join(d, f); return statSync(p).isDirectory() ? walk(p) : [p]; });
let saved = 0;
for (const f of walk(dir)) {
  if (!/\.(jpe?g|png|webp)$/i.test(f)) continue;
  const before = statSync(f).size;
  const m = await sharp(f).metadata();
  if (m.width <= MAX && before < 400_000) continue;
  let img = sharp(f).rotate().resize({ width: MAX, withoutEnlargement: true });
  img = /png$/i.test(f) ? img.png({ compressionLevel: 9 }) : /webp$/i.test(f) ? img.webp({ quality: 82 }) : img.jpeg({ quality: 82, mozjpeg: true });
  await img.toFile(f + '.tmp');
  renameSync(f + '.tmp', f);
  saved += before - statSync(f).size;
}
console.log(`${dir}: saved ${(saved / 1e6).toFixed(1)} MB`);
