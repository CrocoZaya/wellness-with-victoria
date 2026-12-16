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


# ---------- Design tokens (single source of truth) ----------
# Written to public/assets/css/tokens.css and public/assets/tokens.json, and shown on /styleguide/.
# Change a value here, rebuild, and every page follows.
TOKENS = {
    "color": [
        ("c-forest", "#0E2F2B", "Forest ink. Text, dark sections, buttons."),
        ("c-forest-2", "#1B4A44", "Forest hover, quote cards, tile accent."),
        ("c-cream", "#F4EFE4", "Cream. Header, hero, page heroes."),
        ("c-paper", "#FBF8F1", "Paper. Page background."),
        ("c-milk", "#FFFDF8", "Milk. Cards, pills, form surfaces."),
        ("c-lime", "#CDF564", "Lime. Highlights, stat circles, text and accents on forest."),
        ("c-green", "#2F7A3A", "Leaf green. Accent words on light (5.0:1 on cream)."),
        ("c-tomato", "#FF6B4A", "Tomato. Badge and small pops, never for text."),
        ("c-line", "#E3DCCC", "Hairlines and borders on light."),
        ("c-white", "#FFFFFF", "White. Photo and video frames."),
        ("c-error", "#B3261E", "Form errors."),
    ],
    "semantic": [
        ("bg", "var(--c-paper)", "Page background"),
        ("text", "var(--c-forest)", "Body text (13:1 on bg)"),
        ("text-inverse", "var(--c-milk)", "Text on forest"),
        ("accent", "var(--c-green)", "Accent line in headlines on light"),
        ("accent-on-cream", "var(--c-green)", "Accent line in headlines on cream"),
        ("highlight", "var(--c-lime)", "Marker highlight behind hero accent line"),
        ("accent-on-forest", "var(--c-lime)", "Accent words, kickers and quotes on forest"),
        ("focus", "var(--c-forest)", "Focus ring"),
        ("error", "var(--c-error)", "Errors"),
    ],
    "font": [
        ("font-display", '"Unbounded", "Arial Black", system-ui, sans-serif', "Wide display. Headlines, numbers. Latin + Cyrillic."),
        ("font-ui", 'var(--font-body)', "Buttons, pills, lead paragraphs (Manrope 700/800)."),
        ("font-body", '"Manrope", system-ui, -apple-system, "Segoe UI", sans-serif', "Body text. Latin + Cyrillic."),
        ("fw-display", "800", "Headline weight"),
        ("tracking-display", "-.02em", "Headline letter-spacing"),
        ("tracking-caps", "-.01em", "Letter-spacing for all-caps headlines"),
        ("lh-tight", ".95", "Headline line-height"),
        ("lh-snug", "1.1", "Lead, small headings"),
        ("lh-body", "1.6", "Body line-height"),
    ],
    "type-scale": [
        ("fs-mega", "clamp(3rem, 12vw, 12rem)", "Footer wordmark"),
        ("fs-hero", "clamp(2.8rem, 7.4vw, 7.6rem)", "Home hero, price"),
        ("fs-1", "clamp(2.2rem, 5vw, 5rem)", "Section titles, page titles"),
        ("fs-2", "clamp(1.7rem, 3.3vw, 3.2rem)", "Sub-sections, marquee"),
        ("fs-3", "clamp(1.1rem, 1.5vw, 1.45rem)", "Card and tile titles"),
        ("fs-lead", "clamp(1.15rem, 1.5vw, 1.4rem)", "Lead paragraph (condensed)"),
        ("fs-btn", "1.05rem", "Buttons"),
        ("fs-body-l", "clamp(1.1rem, 1.4vw, 1.25rem)", "Large body"),
        ("fs-body", "1.0625rem", "Body (17px)"),
        ("fs-small", ".9rem", "Small text"),
        ("fs-label", ".8rem", "Labels, kickers"),
    ],
    "space": [
        ("s-1", ".25rem", ""), ("s-2", ".5rem", ""), ("s-3", ".75rem", ""), ("s-4", "1rem", ""), ("s-5", "1.5rem", ""),
        ("s-6", "2rem", ""), ("s-7", "3rem", ""), ("s-8", "4.5rem", ""), ("s-9", "6rem", ""),
        ("section", "clamp(4.5rem, 10vw, 8rem)", "Vertical padding of a section"),
        ("gutter", "1.25rem", "Page side margin"),
        ("max", "1360px", "Content width"),
    ],
    "radius": [
        ("r-sm", "14px", "Inputs, notes"), ("r-md", "24px", "Frames, small cards"), ("r-lg", "32px", "Tiles, cards"),
        ("r-xl", "44px", "Price band, CTA, form"), ("r-arch", "999px", "Arch tops"), ("r-pill", "999px", "Pills, buttons"),
    ],
    "size": [
        ("tap", "44px", "Minimum touch target"), ("tap-lg", "56px", "Button height"),
        ("circle", "clamp(120px, 12vw, 168px)", "Stat circles, badge"), ("ring-w", "clamp(12px, 1.6vw, 24px)", "White ring stroke"),
        ("bw", "2px", "Border width"), ("bw-focus", "3px", "Focus outline"),
    ],
    "shadow": [
        ("sh-card", "0 24px 48px -24px rgba(14, 47, 43, .45)", "Frames, cards, circles"),
        ("sh-header", "0 1px 0 rgba(14, 47, 43, .15)", "Header once scrolled"),
    ],
    "motion": [
        ("ease", "cubic-bezier(.2, .8, .2, 1)", "Default easing"), ("ease-back", "cubic-bezier(.3, 1.6, .5, 1)", "Pop-in overshoot"),
        ("dur-fast", ".25s", "Hover colour"), ("dur", ".6s", "Hover movement"), ("dur-slow", "1s", "Reveals"),
        ("stagger", "70ms", "Delay between words of a heading"),
    ],
}


def tokens_css():
    lines = [f"  --{n}: {v};" for group in TOKENS.values() for n, v, _ in group]
    return ("/* Generated by src/build.py from TOKENS. Do not edit by hand. */\n:root {\n" + "\n".join(lines) + "\n}\n"
            "@media (min-width: 900px) { :root { --gutter: 2.5rem; } }\n")


def tokens_json():
    import json
    return json.dumps({g: {n: {"value": v, "note": d} for n, v, d in items} for g, items in TOKENS.items()}, ensure_ascii=False, indent=2)


# ---------- Components ----------
# Each returns HTML for one component documented on /styleguide/.

def button(href, label, variant="", attrs=""):
    """Pill button, label then arrow. variant: '' (forest), 'light', 'ghost', 'big' (space-separated)."""
    cls = "btn" + "".join(f" btn--{v}" for v in variant.split())
    return (f'<a class="{cls}" href="{href}"{attrs}><span class="btn-lbl">{e(label)}</span>'
            f'<span class="btn-ico" aria-hidden="true">&#8594;</span></a>')


def submit_button(label):
    return f'<button class="btn" type="submit"><span class="btn-lbl">{e(label)}</span><span class="btn-ico" aria-hidden="true">&#8594;</span></button>'


def headline(parts, size="t-1", tag="h2", accent_last=True, caps=False, extra=""):
    """Display headline, one line per part; the last line in the accent colour."""
    parts = [p for p in parts if p]
    spans = "".join(
        f'<span class="line{" accent" if accent_last and i == len(parts) - 1 and len(parts) > 1 else ""}">{e(p)}</span> '
        for i, p in enumerate(parts))
    return f'<{tag} class="display {size}{" caps" if caps else ""} split-words"{extra}>{spans}</{tag}>'


def ring(parallax=True):
    return f'<span class="ring" aria-hidden="true"{' data-speed="-0.15"' if parallax else ''}></span>'


def arc(T, top="var(--c-cream)", bottom="var(--c-paper)", flip=False):
    """Curved band of moving text between two surfaces."""
    text = e(T["bold"]["arc"]) * 6
    y = "M-200,420 Q800,-40 1800,420"
    fill = f'<path d="{y} L1800,520 L-200,520 Z" fill="{bottom}"/>'
    style = ' style="transform:scaleY(-1)"' if flip else ""
    return f"""<svg class="arc" viewBox="0 0 1600 480" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false"{style}>
<rect width="1600" height="480" fill="{top}"/>{fill}
<path id="arcpath{'f' if flip else ''}" d="{y}" fill="none" stroke="var(--c-forest)" stroke-width="150"/>
<text class="arc-text" font-size="104" fill="var(--accent-on-forest)" dy="36"><textPath href="#arcpath{'f' if flip else ''}" data-arc startOffset="0">{text}</textPath></text></svg>"""


def marquee(T):
    words = "".join(f"<span>{e(w)}<i>✳</i></span>" for w in T["bold"]["marquee"])
    return f'<div class="marquee" aria-hidden="true"><div class="marquee-track">{words * 3}{words * 3}</div></div>'


def stat_circles(T):
    out = []
    for n, unit, label in [x for x in T["bold"]["stats"] if not x[0].startswith("$")][:3]:
        num = n.lstrip("$")
        pre = "$" if n.startswith("$") else ""
        small = f"<small>{e(unit)}</small>" if unit else ""
        out.append(f'<div class="stat-circle pop" style="--d:{0.6 + len(out) * 0.15:.2f}s"><b><span data-count="{e(num)}" data-pre="{pre}">{e(n)}</span>{small}</b><span>{e(label)}</span></div>')
    return f'<div class="stat-circles">{"".join(out)}</div>'


def badge(T):
    """Rotating circular badge: text around the edge, big figure in the middle."""
    one = T["bold"]["badge"]
    txt = e(one * max(1, 54 // len(one)))
    return f"""<div class="badge pop"><svg viewBox="0 0 150 150" aria-hidden="true"><defs><path id="badgepath" d="M75,75 m-56,0 a56,56 0 1,1 112,0 a56,56 0 1,1 -112,0"/></defs>
<text font-family="Manrope, sans-serif" font-size="10.5" font-weight="800" fill="#0E2F2B" letter-spacing="1"><textPath href="#badgepath" textLength="350" lengthAdjust="spacing">{txt}</textPath></text></svg><span aria-hidden="true">{e(T["bold"]["badge_num"])}</span><span class="sr-only">{e(T["bold"]["badge_num"])} {e(one.replace("✳", "").strip())}</span></div>"""


def frame_video(up, name, T, autoplay=True):
    auto = ' autoplay muted loop data-auto' if autoplay else ' controls'
    btn = f'<button class="mute" type="button" aria-label="{e(T["bold"]["sound"])}" aria-pressed="false">&#128263;</button>' if autoplay else ""
    return f'<figure class="frame" style="margin:0"><video playsinline preload="metadata"{auto} src="{up}assets/video/{name}#t=0.5"></video>{btn}</figure>'


def videos():
    return sorted((SRC / "assets" / "video").glob("*.mp4"))


def media_stack(T, up):
    vids = videos()
    if not vids:
        return ""
    pick = [vids[i % len(vids)] for i in (1, 0, 3)]
    return f'<div class="media-stack reveal">{"".join(frame_video(up, v.name, T) for v in pick)}</div>'


def tiles(T):
    B = T["bold"]
    return "".join(
        f'<div class="tile reveal" style="--d:{(i - 1) % 3 * 0.08:.2f}s"><span class="num">{i:02d}</span><div><h3>{e(t)}</h3><p>{e(s)}</p></div></div>'
        for i, (t, s) in enumerate(B["tiles"], 1))


def steps_price(T, up, lang, show_price=True):
    B = T["bold"]
    steps = "".join(
        f'<div class="step reveal" style="--d:{i * 0.1:.1f}s"><p class="step-n">{i + 1:02d}</p><h3>{e(t)}</h3><p>{e(d)}</p></div>'
        for i, (t, d) in enumerate(B["steps"]))
    book = button(up + page_path(lang, 'contact') + '#contact-form', T['services']['book_call'], 'light' if show_price else '')
    band = (f"""<div class="price-band reveal"><div><p class="kicker">{e(B['price_label'])}</p><p class="price-big">{e(B['price'])}<small> {e(B['price_unit'])}</small></p></div>
<div><p>{e(B['price_text'])}</p>{book}</div></div>""" if show_price else f'<div class="btn-row reveal" style="margin-top:var(--s-7)">{book}</div>')
    return f"""<section class="section s-light" id="how"><div class="container">
<div class="head">{headline(B['steps_title'])}</div>
<div class="steps">{steps}</div>
{band}
</div></section>"""


def pricing(T, up, lang):
    S = T["services"]
    cards = []
    for i, (name, price, length, desc) in enumerate(S["pricing"]):
        label = S["book_call"] if i == 0 else S["book"]
        tag = f' <span class="tag tag--lime">{e(S["start_here"])}</span>' if i == 0 else ""
        note = f'<p class="note">{e(S["most_start"])}</p>' if i > 0 else ""
        cards.append(f"""<article class="price-card reveal" style="--d:{i * 0.1:.1f}s"><p class="meta">{e(length)}{tag}</p><h3>{e(name)}</h3>
<p class="price">{e(price)}</p><p>{e(desc)}</p>{note}{button(up + page_path(lang, 'contact') + '#contact-form', label)}</article>""")
    return f"""<section class="section s-light section--tight" id="prices"><div class="container">
<div class="head">{headline([S['pricing_title']], 't-2')}</div><div class="prices">{"".join(cards)}</div></div></section>"""


def faq(T):
    S = T["services"]
    qs = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in S["faq"])
    return f"""<section class="section s-light" id="faq"><div class="container" style="max-width:980px">
<div class="head">{headline([S['faq_title']], 't-2')}</div><div class="faq reveal">{qs}</div></div></section>"""


def testimonials(T, small=None):
    items = T["testimonials"]["items"]
    big_q, big_n = items[1]
    rest = [it for i, it in enumerate(items) if i != 1]
    if small:
        rest = [rest[i] for i in small]
    qs = "".join(f'<blockquote class="quote reveal" style="--d:{i % 3 * 0.08:.2f}s"><p>&ldquo;{e(q)}&rdquo;</p><cite>{e(n)}</cite></blockquote>'
                 for i, (q, n) in enumerate(rest))
    return f"""<section class="section s-forest"><div class="container">
<p class="kicker reveal" style="color:var(--accent-on-forest)">{e(T['bold']['quotes_kicker'])}</p>
<blockquote class="quote-big"><p class="split-words">&ldquo;{e(big_q)}&rdquo;</p><cite class="reveal">{e(big_n)}</cite></blockquote>
<div class="quotes">{qs}</div></div></section>"""


def cta(T, up, lang):
    B = T["bold"]
    return f"""<section class="cta-wrap s-light"><div class="container"><div class="cta">{ring(False)}
{headline(B['ready'], 't-hero', caps=True)}
<p class="lead reveal">{e(B['ready_text'])}</p>
<div class="pop" style="--d:.4s">{button(up + page_path(lang, 'contact') + '#contact-form', B['ready_btn'], 'big')}</div></div></div></section>"""


def page_hero(title, text=""):
    p = f'<p class="reveal" style="--d:.3s">{e(text)}</p>' if text else ""
    return f'<section class="page-hero s-cream">{ring()}<div class="container"><h1 class="display split-words">{e(title)}</h1>{p}</div></section>'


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


# ---------- Layout ----------

def layout(T, lang, here, page, title, description, body, alt_paths, noindex=False):
    up = "../" * here.count("/")
    nav = "".join(
        f'<li><a class="pill" href="{up}{page_path(lang, p)}"{" aria-current=\"page\"" if p == page else ""}>{e(T["nav"][p])}</a></li>'
        for p in PAGES if p != "home")
    foot_nav = "".join(f'<li><a href="{up}{page_path(lang, p)}">{e(T["nav"][p])}</a></li>' for p in PAGES)
    langs = "".join(
        f'<a href="{up}{alt_paths[l]}" hreflang="{l}" lang="{l}"{" aria-current=\"true\"" if l == lang else ""}>{LANG_LABEL[l]}</a>'
        for l in LANGS)
    hreflang = "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE_URL}/{alt_paths[l]}">' for l in LANGS
    ) + f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{alt_paths["en"]}">'
    full_title = title if page == "home" else f"{title} | {T['brand']}"
    robots = '<meta name="robots" content="noindex">' if noindex else ""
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
<meta name="description" content="{e(description)}">{robots}
<meta name="theme-color" content="#A9C496">
<link rel="canonical" href="{SITE_URL}/{here}">
{hreflang}
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:image" content="{img('victoria', absolute=True)}">
<link rel="icon" href="{img('logo')}">
<script>document.documentElement.className+=' js';</script>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;600;700;800&family=Unbounded:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}assets/css/tokens.css">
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
    <a class="logo" href="{up}{page_path(lang, 'home')}"><img src="{img('logo')}" alt="{e(T['brand'])}" width="54" height="54"></a>
    <button class="menu-toggle" aria-expanded="false" aria-controls="nav" aria-label="{e(T['menu'])}">&#9776;</button>
    <nav class="nav" id="nav" aria-label="{e(T['menu'])}">
      <ul>{nav}</ul>
      <div class="lang" aria-label="{e(T['language'])}">{langs}</div>
      {button(up + page_path(lang, 'contact') + '#contact-form', T['home']['hero_cta'])}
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
    <p class="wordmark" aria-hidden="true" data-scroll-x="-30">{e(T['bold']['giant'])} ✳ Victoria ✳ {e(T['bold']['giant'])}</p>
    <p class="disclaimer">{e(T['footer']['disclaimer'])}<br>&copy; <span id="y">2026</span> {e(T['brand'])} &middot; <button type="button" class="linklike" id="cookie-settings">{e(T['cookies']['settings'])}</button></p>
  </div>
</footer>
<div class="consent" id="consent" role="dialog" aria-live="polite" aria-label="{e(T['cookies']['label'])}" hidden>
  <p>{e(T['cookies']['text'])}</p>
  <div class="consent-actions"><button class="btn" type="button" data-consent="granted"><span class="btn-lbl">{e(T['cookies']['accept'])}</span></button>
  <button class="btn btn--ghost" type="button" data-consent="denied"><span class="btn-lbl">{e(T['cookies']['decline'])}</span></button></div>
</div>
<script src="{up}assets/js/consent.js" defer></script>
<script src="{up}assets/js/site.js" defer></script>
</body>
</html>
"""


# ---------- Pages ----------

def build_home(T, lang, up):
    H, B, A = T["home"], T["bold"], T["about"]
    contact = up + page_path(lang, "contact") + "#contact-form"
    return f"""<section class="hero s-cream"><div class="container hero-grid">
<div><p class="kicker reveal">{e(B['kicker'])}</p>
{headline(B['h1'], 't-hero', 'h1', caps=True)}
<p class="lead reveal" style="--d:.5s">{e(B['sub'])}</p>
<div class="btn-row reveal" style="--d:.65s">{button(contact, H['hero_cta'])}{button(up + page_path(lang, 'services'), H['hero_cta2'], 'light')}</div></div>
<div class="hero-media">{ring()}<div class="arch reveal" style="--d:.2s"><img src="{img('victoria')}" alt="{e(B['portrait_alt'])}" data-speed="-0.1" fetchpriority="high"></div>
{badge(T)}</div>
</div></section>
{arc(T)}
<section class="section s-light" style="padding-top:var(--s-6)"><div class="container">
<div class="head">{headline(B['familiar'])}<p class="reveal">{e(B['familiar_text'])}</p></div>
<div class="tiles">{tiles(T)}</div></div></section>
<section class="section s-mist"><div class="container media-split">
{media_stack(T, up)}
<div>{headline(B['reels'], 't-2')}<p class="lead reveal" style="margin:var(--s-6) 0">{e(B['reels_text'])}</p>
{button(up + page_path(lang, 'services') + '#videos', B['reels_btn'])}</div>
</div></section>
<section class="section s-cream" id="about"><div class="container split">
<div class="sticker-wrap reveal"><div class="portrait portrait--doc" data-speed="0.05"><img src="{img('victoria2')}" alt="{e(A['photo2_alt'])}" loading="lazy"></div><span class="sticker pop">{e(B['diploma'])}</span></div>
<div>{headline(B['hi'], 't-1')}
<p class="lead reveal" style="margin:var(--s-6) 0 var(--s-4)">{e(B['hi_lead'])}</p><p class="reveal">{e(B['hi_text'])}</p>
{button(up + page_path(lang, 'about'), H['read_story'])}</div>
</div></section>
{steps_price(T, up, lang, show_price=False)}
{marquee(T)}
{testimonials(T, small=[0, 2, 4])}
<section class="section s-light" id="recipes"><div class="container">
<div class="head">{headline(B['hungry'])}{button(up + page_path(lang, 'recipes'), B['all_recipes'], 'ghost')}</div>
{card_grid(T, lang, up, 'recipes')}</div></section>
{cta(T, up, lang)}"""


def build_about(T, lang, up):
    A, B = T["about"], T["bold"]
    story = "".join(f'<p class="reveal">{e(p)}</p>' for p in A["story"])
    values = "".join(f'<li class="reveal" style="--d:{i * 0.08:.2f}s"><strong>{e(v[0])}</strong>{e(v[1])}</li>' for i, v in enumerate(A["values"]))
    return f"""{page_hero(A['title'], A['intro'])}
{arc(T)}
<section class="section s-light section--tight"><div class="container split">
<div>{headline([T['home']['journey']], 't-2')}{story}</div>
<div class="portrait portrait--arch reveal"><img src="{img('victoria')}" alt="{e(A['portrait_alt'])}" loading="lazy" style="aspect-ratio:4/5"></div>
</div></section>
<section class="section s-mist"><div class="container split">
<div class="sticker-wrap reveal"><div class="portrait portrait--doc"><img src="{img('victoria2')}" alt="{e(A['photo2_alt'])}" loading="lazy"></div><span class="sticker pop">{e(B['diploma'])}</span></div>
<div>{headline([A['values_title']], 't-2')}<ul class="values">{values}</ul></div>
</div></section>
{testimonials(T)}
{cta(T, up, lang)}"""


def build_services(T, lang, up):
    S, B = T["services"], T["bold"]
    blocks = []
    for i, (k, im, anchor) in enumerate([("consult", "consult", "consultation"), ("recipes", "recipes", "recipe-ideas")]):
        sv = S[k]
        lis = "".join(f"<li>{e(x)}</li>" for x in sv["points"])
        if k == "consult":
            btn = button(up + page_path(lang, "contact") + "#contact-form", S["book_call"])
        else:
            btn = button(up + page_path(lang, "recipes"), S["see_recipes"])
        blocks.append(f"""<section class="section {'s-mist' if i == 0 else 's-light'}" id="{anchor}"><div class="container split">
<div class="portrait reveal"><img src="{img(im)}" alt="" loading="lazy"></div>
<div>{headline([sv['title']], 't-2')}<p class="lead reveal">{e(sv['long'])}</p><ul class="reveal">{lis}</ul>{btn}</div></div></section>""")
    vids = "".join(frame_video(up, v.name, T, autoplay=False) for v in videos())
    video_sec = f"""<section class="section s-cream" id="videos"><div class="container">{headline([S['retreat_videos']], 't-2')}
<div class="video-grid">{vids}</div></div></section>""" if vids else ""
    return (page_hero(S["title"], S["intro"]) + arc(T) + pricing(T, up, lang) + marquee(T)
            + "".join(blocks) + video_sec + faq(T) + cta(T, up, lang))


def build_list(T, lang, up, kind):
    L = T[kind]
    return f"""{page_hero(L['title'], L['intro'])}
{arc(T)}
<section class="section s-light section--tight"><div class="container">{draft_note(T)}{card_grid(T, lang, up, kind)}</div></section>
{cta(T, up, lang)}"""


def build_recipe(T, lang, up, r):
    R = T["recipes"]
    ing = "".join(f"<li>{e(x)}</li>" for x in r["ingredients"])
    steps = "".join(f"<li>{e(x)}</li>" for x in r["steps"])
    tags = "".join(f'<span class="tag">{e(t)}</span>' for t in r.get("tags", []))
    return f"""{page_hero(r['title'], r['summary'])}
<section class="section s-light section--tight"><div class="container prose">{draft_note(T)}
<div class="recipe-facts">{tags}<span class="tag">{e(r['meta'])}</span></div>
<div class="portrait reveal"><img src="{img(r['img'])}" alt="{e(r['title'])}"></div>
<h2>{e(R['ingredients'])}</h2><ul>{ing}</ul>
<h2>{e(R['method'])}</h2><ol>{steps}</ol>
<p><a class="back" href="{up}{page_path(lang, 'recipes')}">&larr; {e(R['back'])}</a></p></div></section>
{cta(T, up, lang)}"""


def build_post(T, lang, up, p):
    B = T["blog"]
    body = "".join(f"<h2>{e(x[1:])}</h2>" if x.startswith("#") else f"<p>{e(x)}</p>" for x in p["body"])
    return f"""{page_hero(p['title'], p['meta'])}
<section class="section s-light section--tight"><div class="container prose">{draft_note(T)}
<div class="portrait reveal"><img src="{img(p['img'])}" alt=""></div>
{body}
<p><a class="back" href="{up}{page_path(lang, 'blog')}">&larr; {e(B['back'])}</a></p></div></section>
{cta(T, up, lang)}"""


def build_contact(T, lang, up):
    C = T["contact"]
    opts = "".join(f'<option value="{e(o)}">{e(o)}</option>' for o in C["topics"])
    return f"""{page_hero(C['title'], C['intro'])}
{arc(T)}
<section class="section s-light section--tight"><div class="container contact-grid">
<div><h2>{e(C['reach'])}</h2><ul class="contact-list">
<li><strong>{e(C['email'])}</strong><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li><strong>{e(C['community'])}</strong><a href="{FB_GROUP}" target="_blank" rel="noopener">{e(T['footer']['fb'])}</a></li>
</ul><p>{e(C['response'])}</p></div>
<form id="contact-form" class="form-card" action="/contact/send.php" method="post"
 data-ok="{e(C['ok'])}" data-err="{e(C['err'])}" data-cap="{e(C['cap'])}">
<h2>{e(C['form_title'])}</h2>
<input type="hidden" name="lang" value="{lang}">
<div class="hp" aria-hidden="true"><label>Website <input name="website" tabindex="-1" autocomplete="off"></label></div>
<label for="name">{e(C['name'])}</label><input id="name" name="name" autocomplete="name" maxlength="100" required>
<label for="email">{e(C['your_email'])}</label><input id="email" name="email" type="email" autocomplete="email" maxlength="200" required>
<label for="topic">{e(C['topic'])}</label><select id="topic" name="topic">{opts}</select>
<label for="message">{e(C['message'])}</label><textarea id="message" name="message" maxlength="5000" required></textarea>
<div class="cf-turnstile" data-sitekey="1x00000000000000000000AA" data-language="{lang}"></div>
{submit_button(C['send'])}
<p class="contact-status" role="status" aria-live="polite"></p>
</form></div></section>
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
<script src="{up}assets/js/contact.js" defer></script>"""


def build_styleguide(T, lang, up):
    """Living documentation of the design system: tokens and every component, rendered with the real CSS."""
    def rows(group, demo):
        return "".join(f'<div class="sg-row"><code>--{n}</code>{demo(n, v)}<span class="small">{e(v)}{" · " + e(d) if d else ""}</span></div>'
                       for n, v, d in TOKENS[group])
    sw = "".join(f'<div class="sg-swatch"><div style="background:var(--{n})"></div><p><b>--{n}</b><br>{e(v)}<br>{e(d)}</p></div>' for n, v, d in TOKENS["color"])
    sem = "".join(f'<div class="sg-swatch"><div style="background:var(--{n})"></div><p><b>--{n}</b><br>{e(v)}<br>{e(d)}</p></div>' for n, v, d in TOKENS["semantic"])
    scale = rows("type-scale", lambda n, v: f'<span class="display" style="font-size:var(--{n});white-space:nowrap;overflow:hidden;max-width:100%">{"Aa Яя" if n != "fs-mega" else "Aa"}</span>')
    space = rows("space", lambda n, v: f'<span class="sg-bar" style="width:var(--{n});max-width:60%"></span>')
    radius = rows("radius", lambda n, v: f'<span style="width:96px;height:64px;background:var(--c-green);border-radius:var(--{n})"></span>')
    shadow = rows("shadow", lambda n, v: f'<span style="width:120px;height:64px;background:var(--c-white);border-radius:var(--r-md);box-shadow:var(--{n})"></span>')
    other = rows("font", lambda n, v: "") + rows("size", lambda n, v: "") + rows("motion", lambda n, v: "")
    contact = "#"
    B = T["bold"]
    return f"""{page_hero(B['styleguide'], 'Wellness With Victoria. Tokens and components, rendered with the live CSS. Edit TOKENS in src/build.py; tokens.css and tokens.json are generated.')}
<section class="section s-light section--tight sg"><div class="container">
<h2 class="display t-2">Colour</h2><div class="sg-grid">{sw}</div>
<h3>Semantic</h3><div class="sg-grid">{sem}</div>
<h3>Surfaces</h3><div class="sg-grid">
<div class="sg-swatch"><div class="s-cream" style="padding:1rem"><b>.s-cream</b></div><p>Header, hero, page heroes</p></div>
<div class="sg-swatch"><div class="s-light" style="padding:1rem"><b>.s-light</b></div><p>Default content</p></div>
<div class="sg-swatch"><div class="s-mist" style="padding:1rem"><b>.s-mist</b></div><p>Alternate content</p></div>
<div class="sg-swatch"><div class="s-forest" style="padding:1rem"><b>.s-forest</b></div><p>Quotes, footer, CTA</p></div></div>

<h2 class="display t-2">Type</h2>
<div class="sg-demo" style="display:block">{headline(['You deserve plants.', 'You deserve more.'], 't-1')}
<p class="lead" style="margin-top:var(--s-5)">Lead · Manrope 700 · var(--fs-lead)</p><p>Body · Manrope 400 · var(--fs-body). Кириллица: Ешь растения, живи ярко.</p>
<p class="kicker">Kicker · label</p>{headline(['Eat plants.', 'Feel alive.'], 't-2', 'p', caps=True)}</div>
<h3>Scale</h3>{scale}
<h3>Font, size and motion tokens</h3>{other}

<h2 class="display t-2">Space, radius, shadow</h2>{space}{radius}{shadow}

<h2 class="display t-2">Components</h2>
<h3>Button · pill, label + arrow</h3>
<div class="sg-demo">{button(contact, 'Book a free call')}{button(contact, 'Services and prices', 'light')}{button(contact, 'All recipes', 'ghost')}{button(contact, 'Big CTA', 'big')}</div>
<div class="sg-demo dark" style="margin-top:var(--s-3)">{button(contact, 'On forest', 'light')}</div>
<h3>Pills, language switch, tags</h3>
<div class="sg-demo cream"><a class="pill" href="#">About</a><a class="pill" href="#" aria-current="page">Services</a><a class="pill" href="#">Recipes</a>
<span class="lang"><a href="#" aria-current="true">EN</a><a href="#">RU</a><a href="#">ES</a></span><span class="tag">Breakfast</span><span class="tag">5 min</span></div>
<h3>Stat circles + spinning badge</h3>
<div class="sg-demo cream" style="min-height:220px">{stat_circles(T)}<div style="position:relative;width:var(--circle);height:var(--circle)">{badge(T)}</div></div>
<h3>Arc text band</h3></div>
{arc(T)}
<div class="container">
<h3>Marquee</h3></div>{marquee(T)}<div class="container">
<h3>Tiles</h3><div class="tiles">{tiles(T)}</div>
<h3>Tilted media frames</h3><div class="sg-demo">{media_stack(T, up)}</div>
<h3>Cards</h3>{card_grid(T, lang, up, 'recipes')}
<h3>Steps, price band, FAQ</h3></div>
{steps_price(T, up, lang)}{faq(T)}
{testimonials(T, small=[0, 2, 4])}
{cta(T, up, lang)}"""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    shutil.copytree(SRC / "root", OUT, dirs_exist_ok=True)  # server files, e.g. contact/send.php
    (OUT / "assets" / "css" / "tokens.css").write_text(tokens_css(), encoding="utf-8")
    (OUT / "assets" / "tokens.json").write_text(tokens_json(), encoding="utf-8")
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

    # Style guide (English only, not indexed)
    T = content["en"]
    here = "styleguide/"
    up = "../"
    doc = layout(T, "en", here, "styleguide", T["bold"]["styleguide"], "Design system", build_styleguide(T, "en", up),
                 {l: here for l in LANGS}, noindex=True).replace("@@UP@@", up)
    (OUT / here).mkdir(parents=True, exist_ok=True)
    (OUT / here / "index.html").write_text(doc, encoding="utf-8")

    # Sitemap + robots
    urls = sorted(str(p.relative_to(OUT).parent).replace(".", "").strip("/") for p in OUT.rglob("index.html") if "styleguide" not in str(p))
    sm = "".join(f"<url><loc>{SITE_URL}/{u + '/' if u else ''}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nDisallow: /styleguide/\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print(f"Built {count} pages + style guide into {OUT}")


if __name__ == "__main__":
    main()
