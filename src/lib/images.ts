import type { ImageMetadata } from 'astro';

// All raster assets under src/assets, keyed by their path relative to src/assets
// (e.g. "legacy/brand-story/story1.jpg"), so JSON data files can reference them by string.
const files = import.meta.glob<ImageMetadata>('/src/assets/**/*.{jpg,jpeg,png,webp,avif}', {
  eager: true,
  import: 'default',
});

const byPath = new Map(Object.entries(files).map(([k, v]) => [k.replace('/src/assets/', ''), v]));

export function asset(path: string | null | undefined): ImageMetadata | undefined {
  if (!path) return undefined;
  const img = byPath.get(path);
  if (!img) throw new Error(`Missing image asset: src/assets/${path}`);
  return img;
}
