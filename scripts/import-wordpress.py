"""Turns the posts exported from karthikraja.blog (WordPress.com) into this site's content.

Reads   import/wordpress-posts.json  (the WordPress REST API's posts, with their HTML)
        import/wordpress-about.html  (the About page)
Writes  src/posts/<slug>.html        (each post's body, cleaned)
        src/posts/about.html
        src/data/posts.json          (titles, dates, categories, tags, cover pictures)
        src/data/images.json         (every picture the posts use: where it came from and where it is saved)

Pictures are saved under public/images/ by scripts/fetch-images.mjs, which reads src/data/images.json.
Run from the repository root:  python3 scripts/import-wordpress.py
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
posts_in = json.load(open(os.path.join(ROOT, 'import/wordpress-posts.json')))
images = {}  # source URL (without query) -> file under public/images/

def local_image(url):
    """Where a picture from the old blog is kept on this site."""
    u = html.unescape(url).split('?')[0].replace('http://', 'https://')
    m = re.search(r'/wp-content/uploads/(\d{4}/\d{2}/[^/]+)$', u) or re.search(r'files\.wordpress\.com/(\d{4}/\d{2}/[^/]+)$', u)
    if m: f = m.group(1)
    elif 'photos.smugmug.com' in u: f = 'smugmug/' + re.sub(r'%20|%28|%29|[^\w.-]', '-', u.rsplit('/', 1)[1]).strip('-')
    elif 'static01.nyt.com' in u: f = 'nyt/' + u.rsplit('/', 1)[1]
    else: return None
    f = f.lower()
    images[u] = f
    return '/images/' + f

def attrs(tag, *names):
    out = {}
    for n in names:
        m = re.search(r'\s%s="([^"]*)"' % n, tag)
        if m: out[n] = m.group(1)
    return out

def youtube(m):
    vid = re.search(r'youtube\.com/embed/([\w-]+)', m.group(0)).group(1)
    return (f'<figure class="video"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="Video on YouTube" '
            f'loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></figure>')

def img(m):
    a = attrs(m.group(0), 'src', 'alt')
    src = local_image(a.get('src', ''))
    if not src: return ''
    alt = a.get('alt', '')
    if re.fullmatch(r'[\w-]+', alt): alt = ''  # WordPress fills alt with the file name
    return f'<img src="{src}" alt="{alt}" loading="lazy">'

KEEP = {'p', 'br', 'a', 'strong', 'b', 'em', 'i', 'blockquote', 'ol', 'ul', 'li', 'h2', 'h3', 'h4', 'figure', 'figcaption',
        'table', 'thead', 'tbody', 'tr', 'td', 'th', 'hr', 'sup', 'sub', 'img', 'div', 'iframe', 'cite'}

def tidy(tag_m):
    close, name, rest = tag_m.group(1), tag_m.group(2).lower(), tag_m.group(3) or ''
    if name in ('img', 'iframe') or (name == 'figure' and 'class="video"' in rest): return tag_m.group(0)
    if name == 'h5' or name == 'h6': name = 'p'
    if name == 'h1': name = 'h2'
    if name not in KEEP or name == 'div': return ''
    if name == 'a' and not close:
        href = attrs(rest, 'href').get('href')
        if not href: return ''
        href = html.unescape(href)
        href = re.sub(r'^https?://(www\.)?karthikraja\.blog', '', href)  # this site will live at karthikraja.blog
        return f'<a href="{html.escape(href, quote=True)}">'
    return f'<{close}{name}>'

def clean(h):
    h = h.replace('\u200b', '').replace('\xa0', ' ').replace('&nbsp;', ' ')
    h = re.sub(r'<figure[^>]*>\s*<div[^>]*>\s*<span[^>]*>\s*<iframe[^>]*youtube[^>]*>.*?</figure>', youtube, h, flags=re.S)
    # Captioned pictures: WordPress's old [caption] markup becomes a figure.
    h = re.sub(r'<div[^>]*id="attachment_\d+"[^>]*>\s*(<a[^>]*>)?\s*(<img[^>]*>)\s*(</a>)?\s*<p[^>]*>(.*?)</p>\s*</div>',
               lambda m: f'<figure>{m.group(2)}<figcaption>{m.group(4)}</figcaption></figure>', h, flags=re.S)
    h = re.sub(r'<pre[^>]*>(.*?)</pre>', lambda m: '<p>' + re.sub(r'(\s*<br\s*/?>\s*){2,}', '</p><p>', m.group(1)) + '</p>', h, flags=re.S)
    h = re.sub(r'<img\b[^>]*>', img, h)
    h = re.sub(r'<a [^>]*>\s*(<img[^>]*>)\s*</a>', r'\1', h)  # pictures linked to their own file
    h = re.sub(r'<(/?)(\w+)(\s[^>]*)?>', tidy, h)
    h = re.sub(r'<br>\s*', '<br>\n', h)
    for _ in range(2):
        h = re.sub(r'<(p|strong|em|b|i|figure|blockquote|li|a)>\s*(<br>\s*)*</\1>', '', h)
    h = re.sub(r'<p>\s*(<img[^>]*>)\s*</p>', r'<figure>\1</figure>', h)
    h = re.sub(r'<p>\s*(<img[^>]*>)\s*(.+?)</p>', r'<figure>\1</figure>\n<p>\2</p>', h, flags=re.S)
    h = re.sub(r'<p>\s*<br>\s*', '<p>', h)
    h = re.sub(r'<(strong|b)>\s*<br>\s*', r'<\1>', h)
    h = re.sub(r'\s*<br>\s*</p>', '</p>', h)
    h = re.sub(r'<p>\s*(_{6,}|—{6,}|-{6,}|(&#8212;){6,})\s*</p>', '<hr>', h)
    h = re.sub(r'<p>\s*<(strong|b)>([^<]{2,90})</\1>\s*</p>', r'<h3>\2</h3>', h)
    h = re.sub(r'<p>\s*<(strong|b)>\s*<(em|i)>([^<]{2,90})</\2>\s*</\1>\s*</p>', r'<h3>\3</h3>', h)
    h = re.sub(r'<table>\s*<tbody>\s*<tr>(.*?)</tr>', lambda m: '<div class="scroll"><table><thead><tr>' + m.group(1).replace('<td>', '<th>').replace('</td>', '</th>') + '</tr></thead><tbody>', h, count=1, flags=re.S)
    h = re.sub(r'</table>', '</table></div>', h)
    h = re.sub(r'\n{2,}', '\n', h)
    return h.strip()

# Fixes for single posts, where WordPress's markup does not say what the post means.
def special(slug, h):
    if slug == 'two-mothers':  # one line per paragraph in WordPress: put the four-line stanzas back together
        out, st = [], []
        for part in re.findall(r'<p>.*?</p>|<hr>', h, re.S):
            if part == '<hr>':
                if st: out.append('<p>' + '<br>\n'.join(st) + '</p>'); st = []
                out.append('<hr>'); continue
            st.append(re.sub(r'</?p>', '', part).strip())
            if len(st) == 4: out.append('<p>' + '<br>\n'.join(st) + '</p>'); st = []
        if st: out.append('<p>' + '<br>\n'.join(st) + '</p>')
        h = '\n'.join(out)
    if slug == 'the-lesson-of-the-forest':
        h = re.sub(r'<h3>The lesson of the forest</h3>\s*', '', h)
        h = re.sub(r'<p><strong>Part </strong><strong>1</strong></p>', '<h3>Part 1</h3>', h)
        h = re.sub(r'<figure><img src="/images/2019/03/muir20woods[^>]*></figure>\s*', '', h)  # the opening photograph
    if slug == 'board-of-directors':
        h = re.sub(r'<p>(Part \d)<br>\s*', r'<h3>\1</h3>\n<p>', h)
    if slug == 'light':
        h = re.sub(r'<figure><img src="/images/2018/05/yellowstone[^>]*><figcaption>.*?</figcaption></figure>\s*', '', h, count=1, flags=re.S)
    if slug.startswith('wordle'):
        h = h.replace('<p>Source Files</p>', '<h3>Source files</h3>')
        h = re.sub(r'(<figure><img src="/images/nyt/[^>]*>)<figcaption>(.*?)</figcaption>',
                   r'\1<figcaption>\2 · Image: The New York Times</figcaption>', h, flags=re.S)
    if slug.startswith('kaala'):
        h = ('<figure><img src="' + local_image('https://karthikrajaphotography.wordpress.com/wp-content/uploads/2018/06/kaala_poster-1.jpg')
             + '" alt="Kaala film poster" loading="lazy"><figcaption>Kaala (2018), film poster</figcaption></figure>\n' + h)
    if slug.startswith('a-baptism-of-greatness'):
        h = re.sub(r'<figure>(<img src="/images/2026/07/lamine[^"]*") alt="" loading="lazy"></figure>',
                   r'<figure>\1 alt="Lionel Messi bathing baby Lamine Yamal in a blue tub" loading="lazy"><figcaption>Lionel Messi and baby Lamine Yamal, UNICEF charity calendar shoot, 2007</figcaption></figure>', h)
    if slug.startswith('the-fake-news-explosion'):
        h = re.sub(r'<figure>(<img src="/images/2017/01/kp4yax1[^>]*>)</figure>', r'<figure>\1<figcaption>Picture by WildYucatanMan on Imgur</figcaption></figure>', h)
    if slug.startswith('jessica-ennis'):  # this chart is already broken on the WordPress blog (file gone, HTTP 404)
        h = re.sub(r'<figure><img src="/images/2016/08/heptathlon-2016[^>]*>(<figcaption>.*?</figcaption>)?</figure>\s*', '', h, flags=re.S)
        images.pop('https://karthikrajasite.files.wordpress.com/2016/08/heptathlon-2016.jpg', None)
    if slug == 'chasing-you-forever':
        h = h.replace('<p>Yeah!', '<p class="chorus">Yeah!')
    return h

# Full-width opening photographs, for posts whose own photograph can carry the page.
HERO = {
    'the-lesson-of-the-forest': 'https://karthikrajaphotography.wordpress.com/wp-content/uploads/2019/03/muir20woods20national20monument202812020of202929-l.jpg',
    'light': 'https://karthikrajaphotography.wordpress.com/wp-content/uploads/2018/05/yellowstone20national20park2c20wyoming2c20montana2c20united20states20283620of2010529-l.jpg',
}

def text(h): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()

def first_sentences(h, limit=190):
    for p in re.findall(r'<p>(.*?)</p>', h, re.S):
        t = text(p)
        if len(t) < 40: continue
        out = ''
        for s in re.split(r'(?<=[.!?])\s+', t):
            if out and len(out) + len(s) > limit: break
            out = (out + ' ' + s).strip()
        return out if len(out) <= limit + 60 else out[:limit].rsplit(' ', 1)[0] + '…'
    return ''

os.makedirs(os.path.join(ROOT, 'src/posts'), exist_ok=True)
meta = []
for p in posts_in:
    slug = p['slug']
    body = special(slug, clean(p['content']))
    cats = p['cats']
    cat = cats[0]
    y, m, d = p['date'][:10].split('-')
    imgs = re.findall(r'<img src="([^"]+)"', body)
    feat = local_image(p['featured']) if p.get('featured') else None
    hero = local_image(HERO[slug]) if slug in HERO else None
    known = {'/images/' + f for f in images.values()}
    cover = next((c for c in (hero, feat, *imgs) if c in known), None)
    poem = cat == 'Poetry'
    lines = []
    if poem:
        for para in re.findall(r'<p>(.*?)</p>', body, re.S):
            ls = [text(x) for x in re.split(r'<br>', para) if text(x) and not re.fullmatch(r'\[.*\]|\(.*\)', text(x))]
            ls = [l for l in ls if not l.lower().startswith('this was originally')]
            if ls: lines = ls[:3]; break
    open(os.path.join(ROOT, f'src/posts/{slug}.html'), 'w').write(body + '\n')
    meta.append(dict(
        slug=slug, path=f'/{y}/{m}/{d}/{slug}/', title=html.unescape(p['title']), cat=cat, cats=cats,
        tags=sorted({t for t in p.get('tags', []) if t.lower() not in ('poem', 'poetry')}, key=str.lower),
        date=p['date'][:10], dek='' if poem else first_sentences(body), lines=lines,
        cover=cover, hero=hero, words=len(text(body).split()), video='class="video"' in body,
    ))

about = clean(open(os.path.join(ROOT, 'import/wordpress-about.html')).read())
about = re.split(r'<h3>Camera Equipment</h3>', about)[0]
about = re.sub(r'\s*<a href="/2017/01/07/incredible-india-a-to-z/">.*?</a>', '', about)
open(os.path.join(ROOT, 'src/posts/about.html'), 'w').write(about.strip() + '\n')

meta.sort(key=lambda x: x['date'], reverse=True)
json.dump(meta, open(os.path.join(ROOT, 'src/data/posts.json'), 'w'), ensure_ascii=False, indent=1)
json.dump([{'url': u, 'file': f} for u, f in sorted(images.items(), key=lambda x: x[1])],
          open(os.path.join(ROOT, 'src/data/images.json'), 'w'), indent=1)
print(f'{len(meta)} posts, {len(images)} pictures')
for x in meta: print(f"  {x['date']} {x['cat']:9} {x['words']:5}w {'H' if x['hero'] else ' '}{'C' if x['cover'] else ' '} {x['title'][:60]}")
