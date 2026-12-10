import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

export const ARTICLE_CATEGORIES = ['feels-great', 'story-of-the-week'] as const;

/**
 * Articles live in src/content/articles/<locale>/<category>/<slug>.md.
 * The URL is /blog/view/<category>/<slug> (ID) and /en/blog/view/<category>/<slug> (EN),
 * identical to the legacy site so existing rankings and backlinks keep working.
 * The third-party content partner edits these files through the CMS.
 */
const articles = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/articles' }),
  schema: ({ image }) =>
    z.object({
      title: z.string().min(3),
      description: z.string().max(170),
      date: z.coerce.date(),
      updated: z.coerce.date().optional(),
      category: z.enum(ARTICLE_CATEGORIES),
      cover: image().optional(),
      coverAlt: z.string().optional(),
      readMin: z.number().int().positive().optional(),
      author: z.string().default('Cheers Team'),
      draft: z.boolean().default(false),
      /** Path on the legacy site (ID only); used by the URL parity check. */
      legacyPath: z.string().optional(),
    }),
});

export const collections = { articles };
