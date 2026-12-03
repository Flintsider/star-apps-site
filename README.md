# Star Spell & Math website

Public marketing site for the first-grade family bundle:

- **Star Spell** — phonics and spelling
- **Star Math** — Common Core grade 1 math

Live: https://flintsider.github.io/star-apps-site/

The apps themselves (try free):

- https://star-spell-v2-7607.deed.page/
- https://star-math-7607.deed.page/

## Local preview

This is a static site. From this folder:

```bash
python3 -m http.server 4173
```

Then open http://localhost:4173/

## What’s in the repo

- `index.html` and `styles.css` — the landing page
- `assets/shots/` — real app screenshots (WebP)
- `assets/og-image.jpg` — Open Graph / link share image
- `assets/social/` — social ad images and suggested captions
- `scripts/prepare_assets.py` — regenerates screenshots, icons, and ads

The app source stays in the private `star-spell` and `star-math` repositories.
