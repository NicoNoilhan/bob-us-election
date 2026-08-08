#!/usr/bin/env python3
"""Download curated Pexels photos listed in scripts/image-manifest.json into assets/images/.

Requires the PEXELS_API_KEY environment variable to be set. Never hardcode
the key in this file — it must not be committed to this public repo.

Usage: PEXELS_API_KEY=xxxx python3 scripts/fetch_images.py
"""
import json
import os
import sys
import urllib.parse
import urllib.request

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
MANIFEST_PATH = os.path.join(SCRIPT_DIR, "image-manifest.json")
IMAGES_DIR = os.path.join(REPO_ROOT, "assets", "images")


def search_pexels(query, api_key):
    url = f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&per_page=1&orientation=landscape"
    req = urllib.request.Request(url, headers={"Authorization": api_key})
    with urllib.request.urlopen(req) as resp:
        data = json.load(resp)
    photos = data.get("photos", [])
    if not photos:
        raise RuntimeError(f"No Pexels results for query: {query!r}")
    photo = photos[0]
    return photo["src"]["large"], photo["photographer"], photo["url"]


def main():
    api_key = os.environ.get("PEXELS_API_KEY")
    if not api_key:
        print("ERROR: set the PEXELS_API_KEY environment variable before running this script.")
        sys.exit(1)

    os.makedirs(IMAGES_DIR, exist_ok=True)
    manifest = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    credits_lines = []
    for entry in manifest:
        filename = entry["filename"]
        dest = os.path.join(IMAGES_DIR, filename)
        if os.path.isfile(dest):
            print(f"SKIP (already downloaded): {filename}")
            continue
        src_url, photographer, page_url = search_pexels(entry["query"], api_key)
        urllib.request.urlretrieve(src_url, dest)
        credits_lines.append(f"- {filename}: photo by {photographer} on Pexels ({page_url})")
        print(f"OK: {filename} <- {entry['query']!r} (photographer: {photographer})")

    if credits_lines:
        with open(os.path.join(IMAGES_DIR, "CREDITS.md"), "a", encoding="utf-8") as f:
            f.write("\n".join(credits_lines) + "\n")


if __name__ == "__main__":
    main()
