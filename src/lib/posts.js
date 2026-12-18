// The posts, newest first, with the helpers every page shares.
import posts from '../data/posts.json';
import site from '../data/site.json';

export const base = import.meta.env.BASE_URL.replace(/\/$/, '');
export const all = [...posts].sort((a, b) => b.date.localeCompare(a.date));
export const categories = Object.entries(site.categories).map(([key, c]) => ({ key, ...c }));
export const inCategory = (key) => all.filter((p) => p.cats.map((c) => c.toLowerCase()).includes(key));
export const href = (p) => `${base}${p.path}`;
export const img = (src) => (src && src.startsWith('/') ? `${base}${src}` : src);
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
export const longDate = (iso) => { const [y, m, d] = iso.split('-').map(Number); return `${d} ${MONTHS[m - 1]} ${y}`; };
export const readTime = (p) => (p.cat === 'Poetry' ? (p.video ? 'Song' : 'Poem') : `${Math.max(1, Math.round(p.words / 230))} min read`);
