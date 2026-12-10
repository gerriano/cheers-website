import { DEFAULT_LOCALE, LOCALES, ui, type Locale, type UiKey } from './ui';

export function t(locale: Locale, key: UiKey): string {
  return ui[locale][key] ?? ui[DEFAULT_LOCALE][key];
}

/** Locale from a pathname: anything under /en is English, everything else Indonesian. */
export function localeFromPath(pathname: string): Locale {
  return pathname === '/en' || pathname.startsWith('/en/') ? 'en' : 'id';
}

/** Path without the locale prefix, always starting with "/". */
export function stripLocale(pathname: string): string {
  const p = pathname.replace(/\.html$/, '').replace(/\/+$/, '') || '/';
  if (p === '/en') return '/';
  return p.startsWith('/en/') ? p.slice(3) : p;
}

/** Localised path for a locale-neutral path ("/brand-story" -> "/en/brand-story"). No trailing slash. */
export function localizePath(path: string, locale: Locale): string {
  const clean = path === '/' ? '' : path.replace(/\/+$/, '');
  if (locale === DEFAULT_LOCALE) return clean || '/';
  return `/${locale}${clean}`;
}

export { LOCALES, type Locale };
