#!/usr/bin/env node
// Generates favicons and the default Open Graph image from the logo.
// PLACEHOLDER: uses the legacy raster logo until the brand team supplies a vector (SVG) logo.
//   node scripts/generate-icons.mjs [logo.png] [og-background.jpg]
import sharp from 'sharp';
import { writeFileSync } from 'node:fs';

const logo = process.argv[2] ?? 'src/assets/legacy/brand/logo-galon.png';
const bg = process.argv[3] ?? 'src/assets/legacy/home/23-9-mix.jpg';
const pad = (size, scale = 0.8) =>
  sharp(logo).resize({ width: Math.round(size * scale), height: Math.round(size * scale), fit: 'inside' }).toBuffer()
    .then((buf) => sharp({ create: { width: size, height: size, channels: 4, background: '#ffffff' } }).composite([{ input: buf, gravity: 'center' }]).png().toBuffer());

const png32 = await pad(32, 0.9);
// ICO container with a single embedded PNG (supported by all current browsers).
const header = Buffer.alloc(22);
header.writeUInt16LE(0, 0); header.writeUInt16LE(1, 2); header.writeUInt16LE(1, 4);
header.writeUInt8(32, 6); header.writeUInt8(32, 7); header.writeUInt8(0, 8); header.writeUInt8(0, 9);
header.writeUInt16LE(1, 10); header.writeUInt16LE(32, 12); header.writeUInt32LE(png32.length, 14); header.writeUInt32LE(22, 18);
writeFileSync('public/favicon.ico', Buffer.concat([header, png32]));
writeFileSync('public/apple-touch-icon.png', await pad(180));
writeFileSync('public/icon-192.png', await pad(192));
writeFileSync('public/icon-512.png', await pad(512));

const logoOg = await sharp(logo).resize({ width: 420 }).png().toBuffer();
const card = await sharp({ create: { width: 480, height: 240, channels: 4, background: { r: 255, g: 255, b: 255, alpha: 0.92 } } })
  .composite([{ input: logoOg, gravity: 'center' }]).png().toBuffer();
await sharp(bg).resize(1200, 630, { fit: 'cover' }).composite([{ input: card, gravity: 'center' }]).jpeg({ quality: 82, mozjpeg: true }).toFile('public/og-default.jpg');
console.log('icons + og-default.jpg written to public/');
