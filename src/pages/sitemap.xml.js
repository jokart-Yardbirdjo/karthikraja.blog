// Lists every page for search engines. Built with the site, so it always matches what is published.
import { all, base, categories } from '../lib/posts.js';

export function GET({ site }) {
  const root = `${site.origin}${base}`;
  const pages = ['/', '/writing/', '/about/', ...categories.map((c) => `/${c.key}/`)].map((loc) => ({ loc }))
    .concat(all.map((p) => ({ loc: p.path, mod: p.date })));
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${pages
    .map((p) => `  <url><loc>${root}${p.loc}</loc>${p.mod ? `<lastmod>${p.mod}</lastmod>` : ''}</url>`).join('\n')}\n</urlset>\n`;
  return new Response(xml, { headers: { 'Content-Type': 'application/xml' } });
}
