# Wellness With Victoria — static site

Trilingual (English, Russian, Spanish) static website. No framework, no dependencies.

## Structure
- `src/content/en.py`, `ru.py`, `es.py` — all page text. Edit here.
- `src/assets/` — CSS and local images (logo).
- `src/build.py` — generates the site.
- `public/` — the generated site. **Deploy this folder.**

## Build
```
python3 src/build.py
```

## URLs
- English: `/`, `/about/`, `/services/`, `/recipes/`, `/blog/`, `/contact/`
- Russian: `/ru/...`  ·  Spanish: `/es/...`

## Adding a recipe or blog post
Add an item to `recipes.items` or `blog.items` in each language file (same `slug` in all three), then rebuild.

## Notes
- Images (except the logo) still load from the current WordPress site. Copy them into `src/assets/img/` and add them to `LOCAL_IMG` in `build.py` before the old site goes offline.
- The contact form opens the visitor's email app addressed to `FORM_TO` in `build.py`.
- Recipes and blog posts are drafts for Victoria to review.
