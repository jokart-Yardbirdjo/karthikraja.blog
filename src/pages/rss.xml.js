// A feed of the latest writing, for feed readers.
import { all, base } from '../lib/posts.js';
const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
export function GET({ site }) {
  const root = `${site.origin}${base}`;
  const items = all.slice(0, 20).map((p) => `  <item><title>${esc(p.title)}</title><link>${root}${p.path}</link><guid>${root}${p.path}</guid><pubDate>${new Date(p.date + 'T12:00:00Z').toUTCString()}</pubDate><category>${esc(p.cat)}</category><description>${esc(p.dek || p.lines.join(' / '))}</description></item>`).join('\n');
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Karthik Raja · Writing</title><link>${root}/</link><description>Poems, analytics and opinion by Karthik Raja.</description>\n${items}\n</channel></rss>\n`;
  return new Response(xml, { headers: { 'Content-Type': 'application/rss+xml' } });
}
