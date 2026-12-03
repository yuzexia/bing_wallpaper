#!/usr/bin/env python3
"""Fetch the current Bing homepage wallpaper and save it under ./images."""

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Tuple

API_URL = "https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt={market}"
IMAGE_HOST = "https://www.bing.com"
OUTPUT_DIR = Path(__file__).resolve().parent / "images"
TIMEOUT = 30
SUFFIX_BY_CONTENT_TYPE = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def fetch(url: str) -> Tuple[bytes, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read(), response.headers.get_content_type()


def fetch_meta(market: str) -> dict:
    body, _ = fetch(API_URL.format(market=market))
    return json.loads(body)["images"][0]


def download(meta: dict) -> Tuple[bytes, str]:
    urlbase = IMAGE_HOST + meta["urlbase"]
    candidates = [
        urlbase + "_UHD.jpg",
        urlbase + "_1920x1080.jpg",
        IMAGE_HOST + meta["url"],
    ]
    for url in candidates:
        try:
            data, content_type = fetch(url)
        except OSError as exc:
            print("[warn] {} failed: {}".format(url, exc), file=sys.stderr)
            continue
        if content_type.startswith("image/"):
            return data, SUFFIX_BY_CONTENT_TYPE.get(content_type, ".jpg")
        print("[warn] {} returned {}".format(url, content_type), file=sys.stderr)
    raise RuntimeError("could not download a valid image from any Bing URL")


def main() -> int:
    market = os.environ.get("BING_MARKET", "zh-CN")
    meta = fetch_meta(market)
    date = meta.get("enddate") or dt.date.today().strftime("%Y%m%d")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    existing = sorted(OUTPUT_DIR.glob("bing-{}.*".format(date)))
    if existing:
        print("[skip] {} wallpaper already downloaded: {}".format(date, existing[0].name))
        return 0

    data, suffix = download(meta)
    path = OUTPUT_DIR / "bing-{}{}".format(date, suffix)
    path.write_bytes(data)
    print("[ok] saved {} ({:.2f} MB)".format(path, len(data) / 1_048_576))
    print("     {}".format(meta.get("copyright", "").strip()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
