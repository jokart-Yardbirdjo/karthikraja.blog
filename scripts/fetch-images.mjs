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
    const res = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0 (site build)' } });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, Buffer.from(await res.arrayBuffer()));
    got++;
  } catch (e) { failed.push(`${file}: ${e.message}`); }
}
console.log(`pictures: ${got} downloaded, ${had} already saved, ${failed.length} failed`);
if (failed.length) { console.log(failed.join('\n')); process.exitCode = 1; }
