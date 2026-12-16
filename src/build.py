#!/usr/bin/env python3
"""Builds the static, trilingual Wellness With Victoria site.

Usage:  python3 src/build.py          -> writes the site to ./public
Content lives in src/content/{en,ru,es}.py. Edit text there, then rebuild.
No dependencies beyond Python 3.8+.
"""
import html
import importlib.util
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "public"

# Images are still served from the current WordPress site.
# To self-host: copy them into src/assets/img/ and set IMG = "assets/img/" (relative, handled below).
IMG_REMOTE = "https://wellnesswithvictoria.com/wp-content/uploads/"
IMG = {
    "logo": "2024/05/wellnesswithvictorialogo-1.webp",
    "hero": "2024/05/fresh-whole-foods-e1717610491209-773x1024.webp",
    "victoria": "2024/05/victoria-936x1024.jpg",
    "victoria2": "2024/05/IMG_0371-1024x728.jpg",
    "recipes": "2024/05/healthyresipes.webp",
    "retreats": "elementor/thumbs/Screenshot-2024-05-22-at-3.04.02%E2%80%AFPM-qv7zhypk8hps2cnxx3qwn27201xmi76afn34le4cns.webp",
    "consult": "elementor/thumbs/Screenshot-2024-05-22-at-3.07.29%E2%80%AFPM-qv7zlq2bkmv2i77byq96m41fjjeham3my911p8jnrs.webp",
    "event": "elementor/thumbs/hidden-forest-yoga-studio-retreat-qv7ziuo2oux0m5rnu0r0bfvpuoybmlx3jwbl34xhn8.webp",
    "avocado": "2024/05/avocado-e1717017673334.webp",
    "bg": "2024/06/bg.jpg",
    "h1": "2024/05/Body-Mass-Index-01-150x150.webp",
    "h2": "2024/05/Fitness-Tracker-150x150.webp",
    "h3": "2024/05/Burn-Calories-150x150.webp",
    "h4": "2024/05/Get-Enough-Sleep-01-150x150.webp",
    "h5": "2024/05/Eat-Less-Sugar-150x150.webp",
    "h6": "2024/05/Start-Meditating-01-150x150.webp",
}

EMAIL = "wellnesswithvictoria@gmail.com"
FB_GROUP = "https://www.facebook.com/groups/230573610480711"
# Contact form recipient: set in src/root/contact/send.php
SITE_URL = "https://wellnesswithvictoria.com"
GTM_ID = "GTM-TWVHDKP2"  # Google Tag Manager container

LANGS = ["en", "ru", "es"]
LANG_LABEL = {"en": "EN", "ru": "RU", "es": "ES"}
PAGES = ["home", "about", "services", "recipes", "blog", "contact"]


def load(lang):
    spec = importlib.util.spec_from_file_location(lang, SRC / "content" / f"{lang}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.T


def e(s):
    return html.escape(s, quote=True)


IMG_DIR = SRC / "assets" / "img"


def local_name(key):
    """File name of an image in src/assets/img/, e.g. 'hero.webp'."""
    return "logo.webp" if key == "logo" else key + Path(IMG[key]).suffix


def img(key, absolute=False):
    """Local copy if it exists (see src/fetch_images.py), else the old WordPress URL."""
    name = local_name(key)
    if (IMG_DIR / name).exists():
        return (SITE_URL + "/" if absolute else "@@UP@@") + "assets/img/" + name
    return IMG_REMOTE + IMG[key]


def page_path(lang, page, slug=None):
    """Site-relative directory for a page, e.g. 'ru/blog/my-post/'."""
    base = "" if lang == "en" else f"{lang}/"
    if page == "home":
        return base
    return base + page + "/" + (slug + "/" if slug else "")


def rel(from_dir, to_dir):
    depth = from_dir.count("/")
    return ("../" * depth) + to_dir if (("../" * depth) + to_dir) else "./"


def layout(T, lang, here, page, title, description, body, alt_paths):
    up = "../" * here.count("/")
    nav = "".join(
        f'<li><a href="{up}{page_path(lang, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(T["nav"][p])}</a></li>'
        for p in PAGES
    )
    langs = "".join(
        f'<a href="{up}{alt_paths[l]}" hreflang="{l}" lang="{l}"{" aria-current=\"true\"" if l == lang else ""}>{LANG_LABEL[l]}</a>'
        for l in LANGS
    )
    hreflang = "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE_URL}/{alt_paths[l]}">' for l in LANGS
    ) + f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{alt_paths["en"]}">'
    full_title = title if page == "home" else f"{title} | {T['brand']}"
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}
gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied',wait_for_update:500}});
try{{if(localStorage.getItem('wwv-consent')==='granted')gtag('consent','update',{{analytics_storage:'granted'}});}}catch(e){{}}</script>
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{GTM_ID}');</script>
<!-- End Google Tag Manager -->
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{SITE_URL}/{here}">
{hreflang}
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{img('hero', absolute=True)}">
<link rel="icon" href="{img('logo')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/css/style.css">
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}"
height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
<a class="skip" href="#main">{e(T['skip'])}</a>
<header class="site-header">
  <div class="container">
    <a class="logo" href="{up}{page_path(lang, 'home')}"><img src="{img('logo')}" alt="{e(T['brand'])}" width="64" height="64"></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="nav" aria-label="{e(T['menu'])}">&#9776;</button>
    <nav class="nav" id="nav" aria-label="{e(T['menu'])}">
      <ul>{nav}</ul>
      <div class="lang" aria-label="{e(T['language'])}">{langs}</div>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="container">
    <div class="footer-grid">
      <div><h4>{e(T['brand'])}</h4><p>{e(T['footer']['about'])}</p></div>
      <div><h4>{e(T['footer']['explore'])}</h4><ul>{nav}</ul></div>
      <div><h4>{e(T['footer']['connect'])}</h4><ul>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><a href="{FB_GROUP}" rel="noopener" target="_blank">{e(T['footer']['fb'])}</a></li>
      </ul></div>
    </div>
    <p class="disclaimer">{e(T['footer']['disclaimer'])}<br>&copy; <span id="y">2026</span> {e(T['brand'])} &middot; <button type="button" class="linklike" id="cookie-settings">{e(T['cookies']['settings'])}</button></p>
  </div>
</footer>
<div class="consent" id="consent" role="dialog" aria-live="polite" aria-label="{e(T['cookies']['label'])}" hidden>
  <p>{e(T['cookies']['text'])}</p>
  <div class="consent-actions"><button class="btn btn-dark" data-consent="granted">{e(T['cookies']['accept'])}</button>
  <button class="btn btn-outline" data-consent="denied">{e(T['cookies']['decline'])}</button></div>
</div>
<script src="{up}assets/js/consent.js" defer></script>
<script>
document.querySelector('.menu-toggle').addEventListener('click',function(){{var n=document.getElementById('nav');var o=n.classList.toggle('open');this.setAttribute('aria-expanded',o);}});
document.getElementById('y').textContent=new Date().getFullYear();
</script>
</body>
</html>
"""


# ---------- Sections ----------

def services_cards(T, up, lang):
    keys = [("call", "avocado", page_path(lang, "contact") + "#contact-form"),
            ("consult", "consult", page_path(lang, "services") + "#prices"),
            ("recipes", "recipes", page_path(lang, "recipes"))]
    out = []
    for k, im, href in keys:
        s = T["services"][k]
        out.append(f"""<article class="card"><img src="{img(im)}" alt="" loading="lazy">
<div class="card-body"><h3>{e(s['title'])}</h3><p>{e(s['short'])}</p>
<a class="more" href="{up}{href}">{e(T['learn_more'])} &rarr;</a></div></article>""")
    return f'<div class="cards">{"".join(out)}</div>'


def health_section(T):
    items = []
    for i, h in enumerate(T["health"]["items"], 1):
        items.append(f"""<div class="flip"><div class="flip-inner">
<div class="flip-face c{i}"><img src="{img('h' + str(i))}" alt="" loading="lazy"><h3>{e(h[0])}</h3><p>{e(h[1])}</p></div>
<div class="flip-face flip-back c{i}"><h3>{e(h[0])}</h3><p>{e(h[2])}</p></div>
</div><button aria-label="{e(h[0])}: {e(h[2])}"></button></div>""")
    return f"""<section class="section"><div class="container center">
<h2>{e(T['health']['title'])}</h2><p class="lead">{e(T['health']['intro'])}</p>
<div class="health">{"".join(items)}</div></div></section>"""


def help_section(T):
    H = T["home"]
    items = "".join(f"<li>{e(x)}</li>" for x in H["help_items"])
    return f"""<section class="section help"><div class="container center">
<h2>{e(H['help_title'])}</h2><ul class="help-list">{items}</ul>
<p class="help-note">{e(H['help_note'])}</p></div></section>"""


def pricing(T, up, lang):
    S = T["services"]
    cards = []
    for i, (name, price, length, desc) in enumerate(S["pricing"]):
        btn = S["book_call"] if i == 0 else S["book"]
        cards.append(f"""<article class="price-card{' featured' if i == 0 else ''}"><h3>{e(name)}</h3>
<p class="price">{e(price)}</p><p class="meta">{e(length)}</p><p>{e(desc)}</p>
<a class="btn btn-dark" href="{up}{page_path(lang, 'contact')}#contact-form">{e(btn)}</a></article>""")
    return f"""<section class="section" id="prices"><div class="container center">
<h2>{e(S['pricing_title'])}</h2><div class="prices">{"".join(cards)}</div></div></section>"""


def faq(T):
    S = T["services"]
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in S["faq"])
    return f"""<section class="section" id="faq"><div class="container prose">
<h2>{e(S['faq_title'])}</h2><div class="faq">{qs}</div></div></section>"""


def testimonials(T):
    qs = "".join(f'<blockquote class="quote"><p>&ldquo;{e(q)}&rdquo;</p><cite>{e(n)}</cite></blockquote>'
                 for q, n in T["testimonials"]["items"])
    return f"""<section class="section"><div class="container"><h2 class="center">{e(T['testimonials']['title'])}</h2>
<div class="quotes">{qs}</div></div></section>"""


def cta(T, up, lang):
    return f"""<section class="section"><div class="container"><div class="cta">
<h2>{e(T['cta']['title'])}</h2><p>{e(T['cta']['text'])}</p>
<a class="btn" href="{up}{page_path(lang, 'contact')}">{e(T['cta']['button'])}</a></div></div></section>"""


def page_hero(title, text=""):
    p = f"<p>{e(text)}</p>" if text else ""
    return f'<section class="page-hero"><div class="container"><h1>{e(title)}</h1>{p}</div></section>'


def draft_note(T):
    return f'<p class="draft-note">{e(T["draft_note"])}</p>'


# ---------- Pages ----------

def build_home(T, lang, up):
    H = T["home"]
    return f"""<section class="hero" style="--hero-bg:url('{img('bg')}')"><div class="container hero-grid">
<div class="hero-img"><img src="{img('hero')}" alt="{e(H['hero_alt'])}"></div>
<div class="hero-card"><h1>{e(H['hero'])}</h1><p>{e(H['hero_sub'])}</p>
<div class="hero-ctas"><a class="btn" href="{up}{page_path(lang, 'contact')}#contact-form">{e(H['hero_cta'])}</a>
<a class="btn btn-ghost" href="{up}{page_path(lang, 'services')}#prices">{e(H['hero_cta2'])}</a></div></div>
</div></section>
{help_section(T)}
<section class="section"><div class="container split">
<div><h2>{e(H['meet'])}</h2><p class="subtitle">{e(H['journey'])}</p>
{"".join(f"<p>{e(p)}</p>" for p in T['about']['story'][:2])}
<a class="btn btn-dark" href="{up}{page_path(lang, 'about')}">{e(H['read_story'])}</a></div>
<div class="portrait"><img src="{img('victoria')}" alt="{e(T['about']['portrait_alt'])}" loading="lazy"></div>
</div></section>
<section class="section"><div class="container"><div class="panel">
<h2 class="center">{e(H['services'])}</h2>{services_cards(T, up, lang)}</div></div></section>
{health_section(T)}
{testimonials(T)}
{cta(T, up, lang)}"""


def build_about(T, lang, up):
    A = T["about"]
    story = "".join(f"<p>{e(p)}</p>" for p in A["story"])
    values = "".join(f"<li><strong>{e(v[0])}.</strong> {e(v[1])}</li>" for v in A["values"])
    return f"""{page_hero(A['title'], A['intro'])}
<section class="section"><div class="container split">
<div><h2>{e(T['home']['journey'])}</h2>{story}</div>
<div class="portrait round"><img src="{img('victoria')}" alt="{e(A['portrait_alt'])}" loading="lazy"></div>
</div></section>
<section class="section"><div class="container split">
<div class="portrait"><img src="{img('victoria2')}" alt="{e(A['photo2_alt'])}" loading="lazy"></div>
<div><h2>{e(A['values_title'])}</h2><ul>{values}</ul></div>
</div></section>
{testimonials(T)}
{cta(T, up, lang)}"""


def retreat_videos(S, up):
    """Gallery of every .mp4 in src/assets/video/ ("Videos from Victoria")."""
    vids = sorted((SRC / "assets" / "video").glob("*.mp4"))
    if not vids:
        return ""
    items = "".join(
        f'<video controls playsinline preload="metadata" src="{up}assets/video/{v.name}#t=0.5"></video>' for v in vids)
    return f"""<section class="section" id="videos"><div class="container videos"><h2>{e(S['retreat_videos'])}</h2><div class="video-grid">{items}</div></div></section>"""


def build_services(T, lang, up):
    S = T["services"]
    blocks = []
    for k, im, anchor in [("consult", "consult", "consultation"), ("recipes", "recipes", "recipes")]:
        sv = S[k]
        lis = "".join(f"<li>{e(x)}</li>" for x in sv["points"])
        if k == "consult":
            btn = f'<a class="btn btn-dark" href="{up}{page_path(lang, "contact")}#contact-form">{e(S["book_call"])}</a>'
        else:
            btn = f'<a class="btn btn-dark" href="{up}{page_path(lang, "recipes")}">{e(S["see_recipes"])}</a>'
        blocks.append(f"""<section class="section" id="{anchor}"><div class="container split">
<div class="portrait round"><img src="{img(im)}" alt="" loading="lazy"></div>
<div><h2>{e(sv['title'])}</h2><p>{e(sv['long'])}</p><ul>{lis}</ul>{btn}</div></div></section>""")
    return (page_hero(S["title"], S["intro"]) + pricing(T, up, lang) + "".join(blocks)
            + retreat_videos(S, up) + faq(T) + cta(T, up, lang))


def build_list(T, lang, up, kind):
    L = T[kind]
    cards = []
    for it in L["items"]:
        href = f"{up}{page_path(lang, kind, it['slug'])}"
        tags = "".join(f'<span class="tag">{e(t)}</span>' for t in it.get("tags", []))
        cards.append(f"""<article class="card"><img src="{img(it['img'])}" alt="" loading="lazy">
<div class="card-body"><p class="meta">{e(it['meta'])}</p><h3>{e(it['title'])}</h3><p>{e(it['summary'])}</p>
<p>{tags}</p><a class="more" href="{href}">{e(L['read'])} &rarr;</a></div></article>""")
    return f"""{page_hero(L['title'], L['intro'])}
<section class="section"><div class="container">{draft_note(T)}<div class="cards">{"".join(cards)}</div></div></section>
{cta(T, up, lang)}"""


def build_recipe(T, lang, up, r):
    R = T["recipes"]
    ing = "".join(f"<li>{e(x)}</li>" for x in r["ingredients"])
    steps = "".join(f"<li>{e(x)}</li>" for x in r["steps"])
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in r.get("tags", []))
    return f"""{page_hero(r['title'], r['summary'])}
<section class="section"><div class="container prose">{draft_note(T)}
<div class="recipe-facts">{tags}<span class="tag">{e(r['meta'])}</span></div>
<img src="{img(r['img'])}" alt="{e(r['title'])}" style="border-radius:16px;margin-bottom:2rem">
<h2>{e(R['ingredients'])}</h2><ul>{ing}</ul>
<h2>{e(R['method'])}</h2><ol>{steps}</ol>
<p><a href="{up}{page_path(lang, 'recipes')}">&larr; {e(R['back'])}</a></p></div></section>
{cta(T, up, lang)}"""


def build_post(T, lang, up, p):
    B = T["blog"]
    body = "".join(f"<h2>{e(x[1:])}</h2>" if x.startswith("#") else f"<p>{e(x)}</p>" for x in p["body"])
    return f"""{page_hero(p['title'], p['meta'])}
<section class="section"><div class="container prose">{draft_note(T)}
<img src="{img(p['img'])}" alt="" style="border-radius:16px;margin-bottom:2rem">
{body}
<p><a href="{up}{page_path(lang, 'blog')}">&larr; {e(B['back'])}</a></p></div></section>
{cta(T, up, lang)}"""


def build_contact(T, lang, up):
    C = T["contact"]
    opts = "".join(f'<option value="{e(o)}">{e(o)}</option>' for o in C["topics"])
    return f"""{page_hero(C['title'], C['intro'])}
<section class="section"><div class="container contact-grid">
<div><h2>{e(C['reach'])}</h2><ul class="contact-list">
<li><strong>{e(C['email'])}</strong><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><strong>{e(C['community'])}</strong><a href="{FB_GROUP}" target="_blank" rel="noopener">{e(T['footer']['fb'])}</a></li>
</ul><p>{e(C['response'])}</p></div>
<form id="contact-form" action="/contact/send.php" method="post"
 data-ok="{e(C['ok'])}" data-err="{e(C['err'])}" data-cap="{e(C['cap'])}">
<h2>{e(C['form_title'])}</h2>
<input type="hidden" name="lang" value="{lang}">
<div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>
<label for="name">{e(C['name'])}</label><input id="name" name="name" autocomplete="name" maxlength="100" required>
<label for="email">{e(C['your_email'])}</label><input id="email" name="email" type="email" autocomplete="email" maxlength="200" required>
<label for="topic">{e(C['topic'])}</label><select id="topic" name="topic">{opts}</select>
<label for="message">{e(C['message'])}</label><textarea id="message" name="message" maxlength="5000" required></textarea>
<div class="cf-turnstile" data-sitekey="1x00000000000000000000AA" data-language="{lang}"></div>
<button class="btn btn-dark" type="submit">{e(C['send'])}</button>
<p class="contact-status" role="status" aria-live="polite"></p>
</form></div></section>
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
<script src="{up}assets/js/contact.js" defer></script>"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    shutil.copytree(SRC / "root", OUT, dirs_exist_ok=True)  # server files, e.g. contact/send.php
    content = {l: load(l) for l in LANGS}

    def alts(page, slug=None):
        return {l: page_path(l, page, slug) for l in LANGS}

    count = 0
    for lang in LANGS:
        T = content[lang]
        jobs = [
            ("home", None, T["home"]["meta_title"], T["home"]["meta_desc"], build_home),
            ("about", None, T["about"]["title"], T["about"]["intro"], build_about),
            ("services", None, T["services"]["title"], T["services"]["intro"], build_services),
            ("recipes", None, T["recipes"]["title"], T["recipes"]["intro"], lambda T, l, u: build_list(T, l, u, "recipes")),
            ("blog", None, T["blog"]["title"], T["blog"]["intro"], lambda T, l, u: build_list(T, l, u, "blog")),
            ("contact", None, T["contact"]["title"], T["contact"]["intro"], build_contact),
        ]
        for r in T["recipes"]["items"]:
            jobs.append(("recipes", r["slug"], r["title"], r["summary"], lambda T, l, u, r=r: build_recipe(T, l, u, r)))
        for p in T["blog"]["items"]:
            jobs.append(("blog", p["slug"], p["title"], p["summary"], lambda T, l, u, p=p: build_post(T, l, u, p)))

        for page, slug, title, desc, fn in jobs:
            here = page_path(lang, page, slug)
            up = "../" * here.count("/")
            body = fn(T, lang, up)
            doc = layout(T, lang, here, page, title, desc, body, alts(page, slug)).replace("@@UP@@", up)
            dest = OUT / here / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(doc, encoding="utf-8")
            count += 1

    # Sitemap + robots
    urls = sorted(str(p.relative_to(OUT).parent).replace(".", "").strip("/") for p in OUT.rglob("index.html"))
    sm = "".join(f"<url><loc>{SITE_URL}/{u + '/' if u else ''}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {count} pages into {OUT}")


if __name__ == "__main__":
    main()
