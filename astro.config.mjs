import { defineConfig } from 'astro/config';
import { existsSync, readFileSync } from 'node:fs';

// Hosted on GitHub Pages. Until a custom domain is connected the site lives at
// https://jokart-yardbirdjo.github.io/karthikraja.blog/. To move it to karthikraja.blog,
// put the domain in public/CNAME (one line: karthikraja.blog) and set it in the repo's Pages settings.
const cname = existsSync('public/CNAME') ? readFileSync('public/CNAME', 'utf8').trim() : '';
export default defineConfig({
  output: 'static',
  site: cname ? `https://${cname}` : 'https://jokart-yardbirdjo.github.io',
  base: cname ? '/' : '/karthikraja.blog',
  trailingSlash: 'always',
});
