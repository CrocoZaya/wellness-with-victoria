#!/usr/bin/env python3
"""Downloads the site's images from the old WordPress site into src/assets/img/.
Run by .github/workflows/fetch-images.yml. Skips files already downloaded."""
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build  # noqa: E402

build.IMG_DIR.mkdir(parents=True, exist_ok=True)
failed = []
for key, path in build.IMG.items():
    dest = build.IMG_DIR / build.local_name(key)
    if dest.exists():
        print("skip", dest.name)
        continue
    url = build.IMG_REMOTE + path
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        dest.write_bytes(data)
        print(f"ok   {dest.name} ({len(data) // 1024} KB)")
    except Exception as ex:  # keep going, report at the end
        failed.append(f"{key}: {url} -> {ex}")
if failed:
    print("FAILED:\n" + "\n".join(failed))
    sys.exit(1)
