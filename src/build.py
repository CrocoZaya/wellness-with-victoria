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


def arrow():
    return '<span class="arr" aria-hidden="true">&rarr;</span>'


def layout(T, lang, here, page, title, description, body, alt_paths):
    up = "../" * here.count("/")
    B = T["bold"]
    nav = "".join(
        f'<li><a href="{up}{page_path(lang, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(T["nav"][p])}</a></li>'
        for p in PAGES if p != "home"
    )
    foot_nav = "".join(f'<li><a href="{up}{page_path(lang, p)}">{e(T["nav"][p])}</a></li>' for p in PAGES)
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
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#0E2F2B">
<link rel="canonical" href="{SITE_URL}/{here}">
{hreflang}
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{img('victoria', absolute=True)}">
<link rel="icon" href="{img('logo')}">
<script>document.documentElement.className+=' js';</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&family=Unbounded:wght@700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/css/style.css">
</head>
<body>
<a class="skip" href="#main">{e(T['skip'])}</a>
<header class="site-header">
  <div class="container">
    <a class="logo" href="{up}{page_path(lang, 'home')}"><img src="{img('logo')}" alt="{e(T['brand'])}" width="64" height="64"></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="nav" aria-label="{e(T['menu'])}">&#9776;</button>
    <nav class="nav" id="nav" aria-label="{e(T['menu'])}">
      <ul>{nav}</ul>
      <div class="lang" aria-label="{e(T['language'])}">{langs}</div>
      <a class="btn" href="{up}{page_path(lang, 'contact')}#contact-form">{e(T['home']['hero_cta'])}</a>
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
      <div><h4>{e(T['footer']['explore'])}</h4><ul>{foot_nav}</ul></div>
      <div><h4>{e(T['footer']['connect'])}</h4><ul>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><a href="{FB_GROUP}" rel="noopener" target="_blank">{e(T['footer']['fb'])}</a></li>
      </ul></div>
    </div>
    <p class="wordmark" aria-hidden="true" data-scroll-x="-30">{e(B['giant'])} ✳ Victoria ✳ {e(B['giant'])}</p>
    <p class="disclaimer">{e(T['footer']['disclaimer'])}<br>&copy; <span id="y">2026</span> {e(T['brand'])}</p>
  </div>
</footer>
<script src="{up}assets/js/site.js" defer></script>
</body>
</html>
"""


# ---------- Sections ----------

def lines(parts, cls=""):
    """Big display heading split over lines; empty strings are skipped."""
    return "".join(f'<span class="line {cls}">{e(p)}</span> ' for p in parts if p)


def marquee(T, tilt=False):
    words = "".join(f"<span>{e(w)}<i>✳</i></span>" for w in T["bold"]["marquee"])
    return f'<div class="marquee{" tilt" if tilt else ""}" aria-hidden="true"><div class="marquee-track">{words * 3}{words * 3}</div></div>'


def stats(T):
    out = []
    for n, unit, label in T["bold"]["stats"]:
        num = n.lstrip("$")
        pre = "$" if n.startswith("$") else ""
        small = f"<small>{e(unit)}</small>" if unit else ""
        out.append(f'<div class="stat reveal"><p class="stat-n"><span data-count="{e(num)}" data-pre="{pre}">{e(n)}</span>{small}</p><p>{e(label)}</p></div>')
    return f'<section class="stats on-dark" aria-label="{e(T["bold"]["price_label"])}"><div class="container">{"".join(out)}</div></section>'


def familiar(T):
    B = T["bold"]
    tiles = "".join(
        f'<div class="tile t{i} reveal" style="--d:{(i - 1) % 3 * 0.08:.2f}s"><span class="num">0{i}</span><div><h3>{e(t)}</h3><p>{e(s)}</p></div></div>'
        for i, (t, s) in enumerate(B["tiles"], 1))
    return f"""<section class="section"><div class="container">
<div class="head"><h2 class="display d-xl split-words">{lines(B['familiar'])}</h2><p class="reveal">{e(B['familiar_text'])}</p></div>
<div class="tiles">{tiles}</div></div></section>"""


def steps_price(T, up, lang):
    B = T["bold"]
    steps = "".join(
        f'<div class="step reveal" style="--d:{i * 0.1:.1f}s"><p class="step-n">0{i + 1}</p><h3>{e(t)}</h3><p>{e(d)}</p></div>'
        for i, (t, d) in enumerate(B["steps"]))
    return f"""<section class="section" id="how"><div class="container">
<h2 class="display d-xl split-words" style="margin-bottom:clamp(2.5rem,5vw,4rem)"><span class="line">{e(B['steps_title'][0])}</span> <span class="line c-green">{e(B['steps_title'][1])}</span></h2>
<div class="steps">{steps}</div>
<div class="price-band reveal"><div><p class="kicker">{e(B['price_label'])}</p><p class="price-big">{e(B['price'])}<small> {e(B['price_unit'])}</small></p></div>
<div><p>{e(B['price_text'])}</p><a class="btn btn-lime" href="{up}{page_path(lang, 'contact')}#contact-form">{e(T['services']['book_call'])} {arrow()}</a></div></div>
</div></section>"""


def pricing(T, up, lang):
    S = T["services"]
    cards = []
    for i, (name, price, length, desc) in enumerate(S["pricing"]):
        btn = S["book_call"] if i == 0 else S["book"]
        cards.append(f"""<article class="price-card reveal{' featured' if i == 0 else ''}" style="--d:{i * 0.1:.1f}s"><p class="meta">{e(length)}</p><h3>{e(name)}</h3>
<p class="price">{e(price)}</p><p>{e(desc)}</p>
<a class="btn" href="{up}{page_path(lang, 'contact')}#contact-form">{e(btn)} {arrow()}</a></article>""")
    return f"""<section class="section" id="prices" style="padding-top:0"><div class="container">
<h2 class="display d-l split-words" style="margin-bottom:2.5rem">{e(S['pricing_title'])}</h2><div class="prices">{"".join(cards)}</div></div></section>"""


def faq(T):
    S = T["services"]
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in S["faq"])
    return f"""<section class="section" id="faq"><div class="container" style="max-width:960px">
<h2 class="display d-l split-words" style="margin-bottom:2.5rem">{e(S['faq_title'])}</h2><div class="faq reveal">{qs}</div></div></section>"""


def testimonials(T, small=None):
    items = T["testimonials"]["items"]
    big_q, big_n = items[1]
    rest = [it for i, it in enumerate(items) if i != 1]
    if small:
        rest = [rest[i] for i in small]
    qs = "".join(f'<blockquote class="quote reveal" style="--d:{i % 3 * 0.08:.2f}s"><p>&ldquo;{e(q)}&rdquo;</p><cite>{e(n)}</cite></blockquote>'
                 for i, (q, n) in enumerate(rest))
    return f"""<section class="section quotes-sec on-dark"><div class="container">
<p class="kicker reveal">{e(T['bold']['quotes_kicker'])}</p>
<blockquote class="quote-big"><p class="split-words">&ldquo;{e(big_q)}&rdquo;</p><cite class="reveal">{e(big_n)}</cite></blockquote>
<div class="quotes">{qs}</div></div></section>"""


def cta(T, up, lang):
    B = T["bold"]
    return f"""<section class="cta-wrap"><div class="container"><div class="cta">
<h2 class="display d-xxl split-words" style="font-size:clamp(2.8rem,9vw,9rem)">{lines(B['ready'])}</h2>
<p class="lead reveal">{e(B['ready_text'])}</p>
<a class="btn btn-big pop" href="{up}{page_path(lang, 'contact')}#contact-form">{e(B['ready_btn'])} {arrow()}</a></div></div></section>"""


def page_hero(title, text="", ghost=""):
    p = f'<p class="reveal" style="--d:.3s">{e(text)}</p>' if text else ""
    g = f'<span class="ghost" aria-hidden="true" data-scroll-x="-20">{e(ghost)}</span>' if ghost else ""
    return f'<section class="page-hero"><div class="container"><h1 class="display split-words">{e(title)}</h1>{p}</div>{g}</section>'


def draft_note(T):
    return f'<p class="draft-note">{e(T["draft_note"])}</p>'


def card_grid(T, lang, up, kind, items=None):
    L = T[kind]
    cards = []
    for i, it in enumerate(items or L["items"]):
        href = f"{up}{page_path(lang, kind, it['slug'])}"
        tags = "".join(f'<span class="tag">{e(t)}</span>' for t in it.get("tags", []))
        cards.append(f"""<article class="card reveal" style="--d:{i % 3 * 0.1:.1f}s"><div class="card-img"><img src="{img(it['img'])}" alt="" loading="lazy"></div>
<p class="meta">{e(it['meta'])}</p><h3><a href="{href}">{e(it['title'])}</a></h3><p>{e(it['summary'])}</p><p>{tags}</p></article>""")
    return f'<div class="cards">{"".join(cards)}</div>'


# ---------- Pages ----------

def build_home(T, lang, up):
    H, B, A = T["home"], T["bold"], T["about"]
    badge = e(B["badge"]) * 2
    return f"""<section class="hero"><span class="blob blob-1" data-speed="-0.25" aria-hidden="true"></span><div class="container hero-grid">
<div><p class="kicker reveal">{e(B['kicker'])}</p>
<h1 class="display d-xxl split-words"><span class="line">{e(B['h1'][0])}</span> <span class="line"><span class="c-green">{e(B['h1'][1])}</span> <span class="hl">{e(B['h1'][2])}</span></span></h1>
<p class="lead reveal" style="--d:.5s">{e(B['sub'])}</p>
<div class="hero-ctas reveal" style="--d:.65s"><a class="btn" href="{up}{page_path(lang, 'contact')}#contact-form">{e(H['hero_cta'])} {arrow()}</a>
<a class="btn btn-line" href="{up}{page_path(lang, 'services')}#prices">{e(H['hero_cta2'])}</a></div></div>
<div class="hero-photo reveal" style="--d:.2s"><div class="arch"><img src="{img('victoria')}" alt="{e(B['portrait_alt'])}" data-speed="-0.12" fetchpriority="high"></div>
<div class="badge pop" aria-hidden="true"><svg viewBox="0 0 150 150"><defs><path id="c" d="M75,75 m-58,0 a58,58 0 1,1 116,0 a58,58 0 1,1 -116,0"/></defs><text font-family="Unbounded, sans-serif" font-size="9.4" font-weight="700" fill="#0E2F2B" letter-spacing="1.6"><textPath href="#c">{badge}</textPath></text></svg>30’</div></div>
</div></section>
{stats(T)}
{marquee(T)}
{familiar(T)}
<section class="hi section" id="about"><div class="container hi-grid">
<div class="hi-img reveal"><img src="{img('victoria2')}" alt="{e(A['photo2_alt'])}" loading="lazy" data-speed="0.06"><span class="sticker pop">{e(B['diploma'])}</span></div>
<div><h2 class="display d-xl split-words"><span class="line">{e(B['hi'][0])}</span> <span class="line">{e(B['hi'][1])}</span></h2>
<p class="lead reveal">{e(B['hi_lead'])}</p><p class="reveal">{e(B['hi_text'])}</p>
<a class="btn reveal" href="{up}{page_path(lang, 'about')}">{e(H['read_story'])} {arrow()}</a></div>
</div></section>
{steps_price(T, up, lang)}
{marquee(T, tilt=True)}
{testimonials(T, small=[0, 2, 4])}
<section class="section" id="recipes"><div class="container">
<div class="head"><h2 class="display d-xl split-words">{lines(B['hungry'])}</h2><a class="btn btn-line reveal" href="{up}{page_path(lang, 'recipes')}">{e(B['all_recipes'])} {arrow()}</a></div>
{card_grid(T, lang, up, 'recipes')}</div></section>
{cta(T, up, lang)}"""


def build_about(T, lang, up):
    A, B = T["about"], T["bold"]
    story = "".join(f'<p class="reveal">{e(p)}</p>' for p in A["story"])
    values = "".join(f'<li class="reveal" style="--d:{i * 0.08:.2f}s"><strong>{e(v[0])}</strong>{e(v[1])}</li>' for i, v in enumerate(A["values"]))
    return f"""{page_hero(A['title'], A['intro'], B['giant'])}
<section class="section" style="padding-top:2rem"><div class="container split">
<div><h2 class="display d-l split-words">{e(T['home']['journey'])}</h2>{story}</div>
<div class="portrait round reveal"><img src="{img('victoria')}" alt="{e(A['portrait_alt'])}" loading="lazy"></div>
</div></section>
{marquee(T)}
<section class="section hi"><div class="container split">
<div class="hi-img reveal"><img src="{img('victoria2')}" alt="{e(A['photo2_alt'])}" loading="lazy"><span class="sticker pop">{e(B['diploma'])}</span></div>
<div><h2 class="display d-l split-words">{e(A['values_title'])}</h2><ul class="values">{values}</ul></div>
</div></section>
{testimonials(T)}
{cta(T, up, lang)}"""


def retreat_videos(S, up):
    """Gallery of every .mp4 in src/assets/video/ ("Videos from Victoria")."""
    vids = sorted((SRC / "assets" / "video").glob("*.mp4"))
    if not vids:
        return ""
    items = "".join(
        f'<video class="reveal" controls playsinline preload="metadata" src="{up}assets/video/{v.name}#t=0.5"></video>' for v in vids)
    return f"""<section class="section" id="videos"><div class="container"><h2 class="display d-l split-words">{e(S['retreat_videos'])}</h2><div class="video-grid">{items}</div></div></section>"""


def build_services(T, lang, up):
    S = T["services"]
    blocks = []
    for k, im, anchor in [("consult", "consult", "consultation"), ("recipes", "recipes", "recipe-ideas")]:
        sv = S[k]
        lis = "".join(f"<li>{e(x)}</li>" for x in sv["points"])
        if k == "consult":
            btn = f'<a class="btn" href="{up}{page_path(lang, "contact")}#contact-form">{e(S["book_call"])} {arrow()}</a>'
        else:
            btn = f'<a class="btn" href="{up}{page_path(lang, "recipes")}">{e(S["see_recipes"])} {arrow()}</a>'
        blocks.append(f"""<section class="section{' hi' if k == 'consult' else ''}" id="{anchor}"><div class="container split">
<div class="portrait round reveal"><img src="{img(im)}" alt="" loading="lazy"></div>
<div><h2 class="display d-l split-words">{e(sv['title'])}</h2><p class="lead reveal">{e(sv['long'])}</p><ul class="reveal">{lis}</ul>{btn}</div></div></section>""")
    return (page_hero(S["title"], S["intro"], T["bold"]["price"] + " " + T["bold"]["price_unit"]) + pricing(T, up, lang) + marquee(T)
            + "".join(blocks) + retreat_videos(S, up) + faq(T) + cta(T, up, lang))


def build_list(T, lang, up, kind):
    L = T[kind]
    return f"""{page_hero(L['title'], L['intro'], L['title'])}
<section class="section" style="padding-top:1rem"><div class="container">{draft_note(T)}{card_grid(T, lang, up, kind)}</div></section>
{cta(T, up, lang)}"""


def build_recipe(T, lang, up, r):
    R = T["recipes"]
    ing = "".join(f"<li>{e(x)}</li>" for x in r["ingredients"])
    steps = "".join(f"<li>{e(x)}</li>" for x in r["steps"])
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in r.get("tags", []))
    return f"""{page_hero(r['title'], r['summary'])}
<section class="section" style="padding-top:1rem"><div class="container prose">{draft_note(T)}
<div class="recipe-facts">{tags}<span class="tag">{e(r['meta'])}</span></div>
<img class="reveal" src="{img(r['img'])}" alt="{e(r['title'])}" style="margin-bottom:2rem">
<h2>{e(R['ingredients'])}</h2><ul>{ing}</ul>
<h2>{e(R['method'])}</h2><ol>{steps}</ol>
<p><a class="back" href="{up}{page_path(lang, 'recipes')}">&larr; {e(R['back'])}</a></p></div></section>
{cta(T, up, lang)}"""


def build_post(T, lang, up, p):
    B = T["blog"]
    body = "".join(f"<h2>{e(x[1:])}</h2>" if x.startswith("#") else f"<p>{e(x)}</p>" for x in p["body"])
    return f"""{page_hero(p['title'], p['meta'])}
<section class="section" style="padding-top:1rem"><div class="container prose">{draft_note(T)}
<img class="reveal" src="{img(p['img'])}" alt="" style="margin-bottom:2rem">
{body}
<p><a class="back" href="{up}{page_path(lang, 'blog')}">&larr; {e(B['back'])}</a></p></div></section>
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
<button class="btn" type="submit">{e(C["send"])} {arrow()}</button>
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
