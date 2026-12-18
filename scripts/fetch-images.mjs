// Saves every picture the posts use (src/data/images.json) under public/images/,
// downloading only the ones that are not there yet. The pictures came from the old
// WordPress blog; once saved and committed, the site no longer depends on it.
import { readFileSync, existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';

const list = JSON.parse(readFileSync('src/data/images.json', 'utf8'));
let got = 0, had = 0, failed = [];
for (const { url, file } of list) {
  const out = `public/images/${file}`;
  if (existsSync(out)) { had++; continue; }
  try {
    // Old posts point at an earlier WordPress address; the same file may live under the current one.
    const tries = [url, url.replace(/^https:\/\/[\w-]+\.files\.wordpress\.com\//, 'https://karthikrajaphotography.wordpress.com/wp-content/uploads/')];
    let res;
    for (const u of [...new Set(tries)]) {
      res = await fetch(u, { headers: { 'User-Agent': 'Mozilla/5.0 (site build)' } });
      if (res.ok) break;
    }
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, Buffer.from(await res.arrayBuffer()));
    got++;
  } catch (e) { failed.push(`${file}: ${e.message}`); }
}
console.log(`pictures: ${got} downloaded, ${had} already saved, ${failed.length} failed`);
// A missing picture leaves a gap in one post; it should not stop the whole site from publishing.
if (failed.length) console.log(`::warning::pictures not found: ${failed.join('; ')}`);
