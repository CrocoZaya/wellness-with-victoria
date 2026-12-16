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
- Images: run the "Fetch images from old site" action (Actions tab) to copy them into `src/assets/img/`. Pages use a local copy when one exists.

- Recipes and blog posts are drafts for Victoria to review.

## Deploy (SiteGround)
Same setup as book-of-memory. GitHub → Actions → "Deploy to SiteGround" → Run workflow.
Uploads `public/` with rsync over SSH (port 18765). Only adds and updates files, never deletes.
Repo secrets: `SG_HOST`, `SG_USER`, `SG_SSH_KEY`, `SG_SSH_PASSPHRASE` (if the key has one), `SG_REMOTE_PATH` (e.g. `www/wellnesswithvictoria.com/public_html`).
Contact form: `/contact/send.php` (source `src/root/contact/send.php`) emails messages, protected by Cloudflare Turnstile. Secrets `TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY`; without them the form uses test keys.
