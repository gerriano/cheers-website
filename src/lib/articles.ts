import { getCollection, type CollectionEntry } from 'astro:content';
import { localizePath, type Locale } from '@/i18n/utils';

export type Article = CollectionEntry<'articles'>;

export const CATEGORY_LABEL: Record<Article['data']['category'], string> = {
  'feels-great': 'Feels Great',
  'story-of-the-week': 'Story of the Week',
};

/** "id/feels-great/some-slug" -> { locale, category, slug } */
export function parts(entry: Article) {
  const [locale, category, ...rest] = entry.id.split('/');
  return { locale: locale as Locale, category, slug: rest.join('/') };
}

export function articlePath(entry: Article): string {
  const { locale, category, slug } = parts(entry);
  return localizePath(`/blog/view/${category}/${slug}`, locale);
}

export async function getArticles(locale: Locale): Promise<Article[]> {
  const all = await getCollection('articles', (e) => e.id.startsWith(`${locale}/`) && !e.data.draft);
  return all.sort((a, b) => b.data.date.getTime() - a.data.date.getTime());
}

/** Locales in which the same category/slug exists (drives hreflang + language switch). */
export async function articleLocales(entry: Article): Promise<Locale[]> {
  const { category, slug } = parts(entry);
  const all = await getCollection('articles', (e) => !e.data.draft && e.id.endsWith(`/${category}/${slug}`));
  return all.map((e) => parts(e).locale).sort();
}

export function formatDate(d: Date, locale: Locale): string {
  return d.toLocaleDateString(locale === 'id' ? 'id-ID' : 'en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'Asia/Jakarta' });
}
