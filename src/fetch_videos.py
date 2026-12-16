#!/usr/bin/env python3
"""Finds the .mp4 videos on the old WordPress site, downloads them into
src/assets/video/, and writes src/assets/video/REPORT.md listing each video
and the old pages/posts that used it. Run by .github/workflows/fetch-images.yml."""
import json
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import unquote, urlparse

SITE = "https://wellnesswithvictoria.com"
OUT = Path(__file__).resolve().parent / "assets" / "video"
UA = {"User-Agent": "Mozilla/5.0"}
MP4 = re.compile(r'https?://[^\s"\'<>()]+?\.mp4', re.I)


def get(url, binary=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def get_json_pages(endpoint):
    items, page = [], 1
    while True:
        try:
            batch = json.loads(get(f"{SITE}/wp-json/wp/v2/{endpoint}&per_page=100&page={page}"))
        except Exception as ex:
            print(f"note: {endpoint} page {page}: {ex}")
            break
        if not isinstance(batch, list) or not batch:
            break
        items += batch
        page += 1
    return items


def norm(u):
    u = u.replace("\\/", "/").split("?")[0]
    return re.sub(r"^https?://[^/]+", SITE, u)


videos = {}  # url -> title
for m in get_json_pages("media?media_type=video"):
    if m.get("source_url", "").lower().endswith(".mp4"):
        videos[norm(m["source_url"])] = m.get("title", {}).get("rendered", "")

# Pages and posts: where each video is used (and any video not in the media library)
usage = {}
docs = [(p, "page") for p in get_json_pages("pages?context=view")] + \
       [(p, "post") for p in get_json_pages("posts?context=view")]
for d, kind in docs:
    title = re.sub("<[^>]+>", "", d.get("title", {}).get("rendered", "")) or d.get("slug", "")
    text = d.get("content", {}).get("rendered", "")
    try:  # Elementor widgets can be missing from content.rendered; read the live page too
        text += get(d["link"])
    except Exception:
        pass
    for u in set(norm(x) for x in MP4.findall(text)):
        if "/wp-content/uploads/" in u:
            videos.setdefault(u, "")
            usage.setdefault(u, set()).add(f"{kind}: {title} ({d.get('link', '')})")

OUT.mkdir(parents=True, exist_ok=True)
lines = ["# Videos from the old site", "", "| File | Size | Title | Used on |", "|---|---|---|---|"]
failed = []
for url in sorted(videos):
    name = unquote(Path(urlparse(url).path).name)
    dest = OUT / name
    try:
        if not dest.exists():
            dest.write_bytes(get(url, binary=True))
        size = f"{dest.stat().st_size // 1024} KB"
        print(f"ok   {name} ({size})")
    except Exception as ex:
        size = "FAILED"
        failed.append(f"{url}: {ex}")
    used = "<br>".join(sorted(usage.get(url, []))) or "not found on any page"
    lines.append(f"| {name} | {size} | {videos[url]} | {used} |")

if not videos:
    lines.append("| (none found) | | | |")
(OUT / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
if failed:
    print("FAILED:\n" + "\n".join(failed))
    sys.exit(1)
