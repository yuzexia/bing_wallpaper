#!/usr/bin/env python3
"""Fetch the China and international Bing homepage wallpapers under ./images."""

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
DEFAULT_MARKETS = "zh-CN,en-US"
INTERNATIONAL_MARKET = "en-US"
TIMEOUT = 30
SUFFIX_BY_CONTENT_TYPE = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
INVALID_TITLE_CHARS = '<>:"/\\|?*'
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)


def api_url(market: str) -> str:
    url = API_URL.format(market=market)
    if market == INTERNATIONAL_MARKET:
        # 国内网络不带 ensearch 会被强制返回国内版
        url += "&ensearch=1"
    return url


def fetch(url: str) -> Tuple[bytes, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        return response.read(), response.headers.get_content_type()


def fetch_meta(market: str) -> dict:
    body, _ = fetch(api_url(market))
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


def title_slug(meta: dict) -> str:
    title = meta.get("title", "").strip()
    for ch in INVALID_TITLE_CHARS:
        title = title.replace(ch, "")
    return "-".join(title.split()).strip(".-")


def save_wallpaper(market: str) -> None:
    meta = fetch_meta(market)
    date = meta.get("enddate") or dt.date.today().strftime("%Y%m%d")

    existing = sorted(OUTPUT_DIR.glob("bing-*{}-{}.*".format(date, market)))
    if existing:
        print("[skip] {} {} already downloaded: {}".format(date, market, existing[0].name))
        return

    data, suffix = download(meta)
    parts = ["bing"]
    title = title_slug(meta)
    if title:
        parts.append(title)
    parts.extend([date, market])
    path = OUTPUT_DIR / ("-".join(parts) + suffix)
    path.write_bytes(data)
    print("[ok] {} saved {} ({:.2f} MB)".format(market, path, len(data) / 1_048_576))
    print("     {}".format(meta.get("copyright", "").strip()))


def main() -> int:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    raw_markets = os.environ.get("BING_MARKETS", DEFAULT_MARKETS)
    markets = [m.strip() for m in raw_markets.split(",") if m.strip()]

    failed = []
    for market in markets:
        try:
            save_wallpaper(market)
        except Exception as exc:
            failed.append(market)
            print("[error] {} failed: {}".format(market, exc), file=sys.stderr)

    if failed:
        print(
            "[error] {}/{} markets failed: {}".format(len(failed), len(markets), ", ".join(failed)),
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
