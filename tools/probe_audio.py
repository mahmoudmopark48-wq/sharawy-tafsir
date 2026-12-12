# -*- coding: utf-8 -*-
"""يفحص روابط الصوت: هل تفتح؟ هل تدعم التنقل (Range)؟ هل mp3؟"""
import gzip
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Encoding": "gzip",
}


def fetch(url, extra=None, timeout=45):
    headers = dict(HEADERS)
    if extra:
        headers.update(extra)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip" or data[:2] == b"\x1f\x8b":
            try:
                data = gzip.decompress(data)
            except OSError:
                pass
        return data, resp.headers, resp.status


def direct_anchor(url: str) -> str:
    """https://anchor.fm/.../play/<id>/<encoded-direct-url> -> direct url"""
    m = re.search(r"/play/\d+/(.+)$", url)
    if m:
        return urllib.parse.unquote(m.group(1))
    return url


def probe(label, url):
    print("-" * 60)
    print(label)
    print("  url:", url[:150])
    try:
        # طلب جزئي 0-1023 للتأكد من دعم التنقل
        data, headers, status = fetch(url, {"Range": "bytes=0-1023"})
        print("  status:", status, "| type:", headers.get("Content-Type"),
              "| len:", headers.get("Content-Length"),
              "| range-len:", headers.get("Content-Range"),
              "| accept-ranges:", headers.get("Accept-Ranges"))
        print("  first bytes:", data[:16])
    except Exception as exc:  # noqa: BLE001
        print("  FAILED:", exc)


def main():
    # 1) خواطر (anchor)
    raw, _, _ = fetch("https://anchor.fm/s/d9330c78/podcast/rss")
    root = ET.fromstring(raw)
    items = root.find("channel").findall("item")
    enc = items[0].find("enclosure").get("url")
    probe("anchor khawatir (redirect)", enc)
    probe("anchor khawatir (direct cloudfront)", direct_anchor(enc))

    # 2) تفسير (spreaker)
    raw, _, _ = fetch("https://spreaker.com/show/5785696/episodes/feed")
    root = ET.fromstring(raw)
    items = root.find("channel").findall("item")
    enc = items[1].find("enclosure").get("url")
    probe("spreaker tafseer", enc)

    # 3) تفسير (mhammady)
    raw, _, _ = fetch("https://podcasts.mhammady.info/feed/podcast/tafseer/")
    root = ET.fromstring(raw)
    items = root.find("channel").findall("item")
    enc = items[0].find("enclosure").get("url")
    probe("mhammady tafseer", enc)

    # 4) podeo
    raw, _, _ = fetch("https://media.podeo.co/rss/MjYwODk")
    root = ET.fromstring(raw)
    items = root.find("channel").findall("item")
    enc = items[0].find("enclosure").get("url")
    probe("podeo khawatir", enc)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
