import { base } from '../lib/posts.js';
export function GET({ site }) {
  return new Response(`User-agent: *\nAllow: /\n\nSitemap: ${site.origin}${base}/sitemap.xml\n`, { headers: { 'Content-Type': 'text/plain' } });
}
