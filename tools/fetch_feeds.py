# -*- coding: utf-8 -*-
"""يتصل ببودكاستات الشعراوي ويحمّل ملفات RSS ويفحصها."""
import gzip
import io
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

FEEDS = {
    "podeo-khawatir": "https://media.podeo.co/rss/MjYwODk",
    "anchor-sharawy": "https://anchor.fm/s/d9330c78/podcast/rss",
    "spreaker-tafseer": "https://spreaker.com/show/5785696/episodes/feed",
    "spreaker-6539902": "https://spreaker.com/show/6539902/episodes/feed",
    "mhammady-tafseer": "https://podcasts.mhammady.info/feed/podcast/tafseer/",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "application/rss+xml, application/xml, text/xml, */*",
    "Accept-Encoding": "gzip",
}


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip" or data[:2] == b"\x1f\x8b":
            try:
                data = gzip.decompress(data)
            except OSError:
                pass
        return data


def text(el, path, default=""):
    node = el.find(path)
    return (node.text or "").strip() if node is not None else default


def main():
    for name, url in FEEDS.items():
        print("=" * 70)
        print(name, url)
        try:
            raw = fetch(url)
        except Exception as exc:  # noqa: BLE001
            print("  FAILED:", exc)
            continue
        print("  bytes:", len(raw))
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            print("  PARSE FAILED:", exc)
            continue
        channel = root.find("channel")
        if channel is None:
            print("  no channel")
            continue
        print("  feed title:", text(channel, "title"))
        items = channel.findall("item")
        print("  items:", len(items))
        for item in items[:8]:
            title = text(item, "title")
            enc = item.find("enclosure")
            href = enc.get("url") if enc is not None else ""
            desc = re.sub(r"\s+", " ", text(item, "description"))[:160]
            print("   -", title)
            print("     audio:", href[:120])
            print("     desc :", desc)
        # هل في صفحات تالية؟
        itunes_ns = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
        link = text(channel, "link")
        nxt = text(channel, "atom:link", "")
        print("  link:", link)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
