# Karthik Raja · Writing

Poems, analytics and opinion, moved from the WordPress blog at karthikraja.blog. Built with
[Astro](https://astro.build) and styled to match the photography site
([karthik-raja-website](https://github.com/jokart-Yardbirdjo/karthik-raja-website)).

## Where things are
- `src/posts/<slug>.html`: each post's text. Edit these to change a post.
- `src/data/posts.json`: titles, dates, categories, tags and cover pictures.
- `src/data/site.json`: the home page photograph, the line under the name, the category titles.
- `src/styles/site.css`: the look, shared with the photography site.
- Posts keep their WordPress addresses (`/2019/03/21/the-lesson-of-the-forest/`), so old links work once the domain moves.

## Pictures
`src/data/images.json` lists every picture and where it came from on the old blog.
The 52 pictures are saved in `public/images/`. For new ones, run the "Save pictures in the repository" workflow: it saves them on a `save-pictures` branch to merge with a pull request.
The deploy workflow also downloads any that are missing before each build.

## Importing again from WordPress
`import/` holds the posts as exported from the WordPress REST API. `python3 scripts/import-wordpress.py`
turns them into `src/posts/` and `src/data/`. It overwrites both, so hand edits there are lost.

## Moving to karthikraja.blog
1. Put `karthikraja.blog` in `public/CNAME` (the site then builds for the domain instead of the github.io address).
2. In Squarespace DNS, point karthikraja.blog at GitHub Pages, as for karthikraja.photography.
3. In the repository's Settings › Pages, set the custom domain and turn on Enforce HTTPS.

## Safety
`main` is protected by a ruleset like the photography site's: it can't be deleted or force-pushed, and
changes go in through a pull request whose "build" check has passed. A pull request can be undone with Revert.

## Run locally
```
npm install
npm run images
npm run dev
```
