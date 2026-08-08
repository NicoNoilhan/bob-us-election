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

# Cloudflare's WAF blocks urllib's default "Python-urllib/x.y" User-Agent
# with a 403 on both api.pexels.com and images.pexels.com; a normal browser
# UA is required to get through.
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def search_pexels(query, api_key):
    url = f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&per_page=1&orientation=landscape"
    req = urllib.request.Request(url, headers={
        "Authorization": api_key,
        "User-Agent": USER_AGENT,
    })
    with urllib.request.urlopen(req) as resp:
        data = json.load(resp)
    photos = data.get("photos", [])
    if not photos:
        raise RuntimeError(f"No Pexels results for query: {query!r}")
    photo = photos[0]
    return photo["src"]["large"], photo["photographer"], photo["url"]


def download_file(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req) as resp, open(dest, "wb") as out:
        out.write(resp.read())


def main():
    api_key = os.environ.get("PEXELS_API_KEY")
    if not api_key:
        print("ERROR: set the PEXELS_API_KEY environment variable before running this script.")
        sys.exit(1)

    os.makedirs(IMAGES_DIR, exist_ok=True)
    manifest = json.load(open(MANIFEST_PATH, encoding="utf-8"))
    credits_path = os.path.join(IMAGES_DIR, "CREDITS.md")
    for entry in manifest:
        filename = entry["filename"]
        dest = os.path.join(IMAGES_DIR, filename)
        if os.path.isfile(dest):
            print(f"SKIP (already downloaded): {filename}")
            continue
        src_url, photographer, page_url = search_pexels(entry["query"], api_key)
        download_file(src_url, dest)
        with open(credits_path, "a", encoding="utf-8") as f:
            f.write(f"- {filename}: photo by {photographer} on Pexels ({page_url})\n")
        print(f"OK: {filename} <- {entry['query']!r} (photographer: {photographer})")


if __name__ == "__main__":
    main()
