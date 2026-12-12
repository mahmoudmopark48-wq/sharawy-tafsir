# -*- coding: utf-8 -*-
"""
يبني قاعدة بيانات الحلقات للتطبيق من بودكاستات الشعراوي (RSS).

المخرجات:
  data/collections.js      -> معلومات المجموعات
  data/khawatir.js         -> خواطر الشعراوي حول القرآن
  data/tafsir.js           -> دروس التفسير (سلسلة التفسير الأسبوعية)
  data/tafsir-kamel.js     -> تفسير الشعراوي كاملاً
  data/khawatir-imaniya.js -> خواطر إيمانية مختارة
"""
import gzip
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from difflib import SequenceMatcher

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")

ITUNES = "{http://www.itunes.com/dtds/podcast-1.0.dtd}"
MEDIA = "{http://search.yahoo.com/mrss/}"

# ---------------------------------------------------------------- السور
# الاسم العربي السليم + النوع (مكية/مدنية) لكل سورة
SURAHS = [
    (1, "الفاتحة", "مكية"), (2, "البقرة", "مدنية"), (3, "آل عمران", "مدنية"),
    (4, "النساء", "مدنية"), (5, "المائدة", "مدنية"), (6, "الأنعام", "مكية"),
    (7, "الأعراف", "مكية"), (8, "الأنفال", "مدنية"), (9, "التوبة", "مدنية"),
    (10, "يونس", "مكية"), (11, "هود", "مكية"), (12, "يوسف", "مكية"),
    (13, "الرعد", "مدنية"), (14, "إبراهيم", "مكية"), (15, "الحجر", "مكية"),
    (16, "النحل", "مكية"), (17, "الإسراء", "مكية"), (18, "الكهف", "مكية"),
    (19, "مريم", "مكية"), (20, "طه", "مكية"), (21, "الأنبياء", "مكية"),
    (22, "الحج", "مدنية"), (23, "المؤمنون", "مكية"), (24, "النور", "مدنية"),
    (25, "الفرقان", "مكية"), (26, "الشعراء", "مكية"), (27, "النمل", "مكية"),
    (28, "القصص", "مكية"), (29, "العنكبوت", "مكية"), (30, "الروم", "مكية"),
    (31, "لقمان", "مكية"), (32, "السجدة", "مكية"), (33, "الأحزاب", "مدنية"),
    (34, "سبأ", "مكية"), (35, "فاطر", "مكية"), (36, "يس", "مكية"),
    (37, "الصافات", "مكية"), (38, "ص", "مكية"), (39, "الزمر", "مكية"),
    (40, "غافر", "مكية"), (41, "فصلت", "مكية"), (42, "الشورى", "مكية"),
    (43, "الزخرف", "مكية"), (44, "الدخان", "مكية"), (45, "الجاثية", "مكية"),
    (46, "الأحقاف", "مكية"), (47, "محمد", "مدنية"), (48, "الفتح", "مدنية"),
    (49, "الحجرات", "مدنية"), (50, "ق", "مكية"), (51, "الذاريات", "مكية"),
    (52, "الطور", "مكية"), (53, "النجم", "مكية"), (54, "القمر", "مكية"),
    (55, "الرحمن", "مدنية"), (56, "الواقعة", "مكية"), (57, "الحديد", "مدنية"),
    (58, "المجادلة", "مدنية"), (59, "الحشر", "مدنية"), (60, "الممتحنة", "مدنية"),
    (61, "الصف", "مدنية"), (62, "الجمعة", "مدنية"), (63, "المنافقون", "مدنية"),
    (64, "التغابن", "مدنية"), (65, "الطلاق", "مدنية"), (66, "التحريم", "مدنية"),
    (67, "الملك", "مكية"), (68, "القلم", "مكية"), (69, "الحاقة", "مكية"),
    (70, "المعارج", "مكية"), (71, "نوح", "مكية"), (72, "الجن", "مكية"),
    (73, "المزمل", "مكية"), (74, "المدثر", "مكية"), (75, "القيامة", "مكية"),
    (76, "الإنسان", "مدنية"), (77, "المرسلات", "مكية"), (78, "النبأ", "مكية"),
    (79, "النازعات", "مكية"), (80, "عبس", "مكية"), (81, "التكوير", "مكية"),
    (82, "الإنفطار", "مكية"), (83, "المطففين", "مكية"), (84, "الإنشقاق", "مكية"),
    (85, "البروج", "مكية"), (86, "الطارق", "مكية"), (87, "الأعلى", "مكية"),
    (88, "الغاشية", "مكية"), (89, "الفجر", "مكية"), (90, "البلد", "مكية"),
    (91, "الشمس", "مكية"), (92, "الليل", "مكية"), (93, "الضحى", "مكية"),
    (94, "الشرح", "مكية"), (95, "التين", "مكية"), (96, "العلق", "مكية"),
    (97, "القدر", "مكية"), (98, "البينة", "مدنية"), (99, "الزلزلة", "مدنية"),
    (100, "العاديات", "مكية"), (101, "القارعة", "مكية"), (102, "التكاثر", "مكية"),
    (103, "العصر", "مكية"), (104, "الهمزة", "مكية"), (105, "الفيل", "مكية"),
    (106, "قريش", "مكية"), (107, "الماعون", "مكية"), (108, "الكوثر", "مكية"),
    (109, "الكافرون", "مكية"), (110, "النصر", "مدنية"), (111, "المسد", "مكية"),
    (112, "الإخلاص", "مكية"), (113, "الفلق", "مكية"), (114, "الناس", "مكية"),
]

# أسماء السور بالإنجليزية كما تظهر في عناوين ملفات التفسير
SLUG2NUM = {
    "fatiha": 1, "al-fatiha": 1, "alfatiha": 1, "albaqarah": 2, "al-imran": 3, "alimran": 3, "an-nisa": 4,
    "annisa": 4, "almaidah": 5, "al-maidah": 5, "al-anam": 6, "alanam": 6,
    "al-aaraf": 7, "al-araf": 7, "alaaraf": 7, "al-anfal": 8, "alanfal": 8,
    "at-taubah": 9, "attaubah": 9, "attauba": 9, "yunus": 10, "hud": 11,
    "yusuf": 12, "ar-rad": 13, "arrad": 13, "ibrahim": 14, "al-hijr": 15,
    "alhijr": 15, "an-nahl": 16, "annahl": 16, "al-isra": 17, "alisra": 17,
    "al-kahf": 18, "alkahf": 18, "maryam": 19, "ta-ha": 20, "taha": 20,
    "al-anbiya": 21, "alanbiya": 21, "al-hajj": 22, "alhajj": 22,
    "al-muminen": 23, "al-mu'minun": 23, "an-nur": 24, "annur": 24,
    "al-furqan": 25, "alfurqan": 25, "ash-shuara": 26, "ashshuara": 26,
    "ash-shu'ara": 26, "an-naml": 27, "annaml": 27, "al-qasas": 28,
    "alqasas": 28, "al-ankabot": 29, "alankabot": 29, "ar-rum": 30,
    "arrum": 30, "luqman": 31, "as-sajdah": 32, "assajdah": 32,
    "al-ahzab": 33, "alahzab": 33, "saba": 34, "fatir": 35, "yaseen": 36,
    "ya-sin": 36, "yasseen": 36, "as-saffat": 37, "assaffat": 37,
    "sad": 38, "az-zumar": 39, "azzumar": 39, "ghafir": 40, "fussilat": 41,
    "ash-shura": 42, "ashshura": 42, "az-zukhruf": 43, "azzukhruf": 43,
    "ad-dukh": 44, "al-dukh": 44, "ad-duhan": 44, "al-jathiyah": 45,
    "al-ahqaf": 46, "alahqaf": 46, "muhammad": 47, "al-fath": 48,
    "alfath": 48, "al-hujurat": 49, "alhujurat": 49, "qaf": 50,
    "adh-dhariyat": 51, "ath-thariyat": 51, "at-tur": 52, "annajm": 53,
    "an-najm": 53, "al-qamar": 54, "alqamar": 54, "ar-rahman": 55,
    "arrahum": 55, "ar-rahman": 55, "al-waqiah": 56, "alwaqiah": 56,
    "al-hadid": 57, "alhadid": 57, "al-mujadilah": 58, "alhashr": 59,
    "al-hashr": 59, "al-mumtahanah": 60, "as-saff": 61, "assaff": 61,
    "al-jumuah": 62, "aljumuah": 62, "al-munafiqun": 63, "al-munafiqoon": 63,
    "at-taghabun": 64, "at-talaq": 65, "at-tahrim": 66, "al-mulk": 67,
    "almulk": 67, "al-qalam": 68, "alqalam": 68, "al-haqqah": 69,
    "alhaqqah": 69, "al-maarij": 70, "almaarij": 70, "nuh": 71, "al-jinn": 72,
    "aljinn": 72, "al-muzzammil": 73, "almuzzammil": 73, "al-muddaththir": 74,
    "al-muddathir": 74, "al-qiyamah": 75, "alqiyamah": 75, "al-insan": 76,
    "alinsan": 76, "al-mursalat": 77, "alnaba": 78, "an-naba": 78,
    "an-naziat": 79, "abasa": 80, "at-takwir": 81, "al-infitar": 82,
    "al-mutaffifin": 83, "al-inshiqaq": 84, "al-buruj": 85, "at-tariq": 86,
    "al-ala": 87, "alaala": 87, "al-aala": 87, "al-ghashiyah": 88,
    "al-ghashiya": 88, "al-fajr": 89, "alfajr": 89, "al-balad": 90,
    "ash-shams": 91, "al-layl": 92, "ad-duha": 93, "ash-sharh": 94,
    "at-tin": 95, "al-alaq": 96, "al-qadr": 97, "al-bayyinah": 98,
    "az-zalzalah": 99, "al-adiyat": 100, "al-qariah": 101, "at-takathur": 102,
    "al-asr": 103, "al-humazah": 104, "al-fil": 105, "quraysh": 106,
    "al-maun": 107, "al-kawthar": 108, "al-kafirun": 109, "an-nasr": 110,
    "al-masad": 111, "al-ikhlas": 112, "al-falaq": 113, "an-nas": 114,
}

FEEDS = {
    "khawatir": "https://anchor.fm/s/d9330c78/podcast/rss",
    "tafsir": "https://podcasts.mhammady.info/feed/podcast/tafseer/",
    "tafsir-kamel": "https://spreaker.com/show/5785696/episodes/feed",
    "khawatir-imaniya": "https://media.podeo.co/rss/MjYwODk",
}


# ---------------------------------------------------------------- أدوات
def http_get(url, tries=3, timeout=60):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/rss+xml, application/xml, text/xml, */*",
                "Accept-Encoding": "gzip",
            })
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip" or data[:2] == b"\x1f\x8b":
                    try:
                        data = gzip.decompress(data)
                    except OSError:
                        pass
                return data
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"فشل تحميل {url}: {last}")


def strip_html(text):
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", text or "", flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</p\s*>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t ]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n", text)
    return text.strip()


def norm(text):
    """تطبيع النص العربي للمطابقة."""
    text = text or ""
    text = re.sub(r"[ً-ْٰـ]", "", text)          # حركات وتطويل
    text = text.replace("ٱ", "ا").replace("أ", "ا").replace("إ", "ا")
    text = text.replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    text = text.replace("ؤ", "و").replace("ئ", "ي")
    text = re.sub(r"^سورة\s*", "", text)
    text = re.sub(r"[^\wء-ي]+", "", text)
    return text.lower()


NORM_SURAHS = [(num, name, kind, norm(name)) for num, name, kind in SURAHS]


def match_surah(name):
    """يطابق اسم سورة عربياً بأقرب سورة في القائمة. يرجع (رقم، اسم، نوع) أو None."""
    n = norm(name)
    if not n:
        return None
    best, best_score = None, 0.0
    for num, plain, kind, nn in NORM_SURAHS:
        if nn == n:
            return num, plain, kind
        score = SequenceMatcher(None, n, nn).ratio()
        # مكافأة لابتداء الاسم بالمطابقة (مثل: الاعلي / الاعلى)
        if nn.startswith(n) or n.startswith(nn):
            score = max(score, 0.93)
        if score > best_score:
            best, best_score = (num, plain, kind), score
    return best if best_score >= 0.82 else None


def slug_to_num(slug):
    key = re.sub(r"[^a-z0-9\- ]", "", slug.lower()).strip()
    key = re.sub(r"\s+", "-", key)
    for cand in (key, key.replace("-", ""), key.replace("-", " ")):
        if cand in SLUG2NUM:
            return SLUG2NUM[cand]
    compact = key.replace("-", "")
    for k, v in SLUG2NUM.items():
        if k.replace("-", "") == compact:
            return v
    return None


def parse_duration(text):
    if not text:
        return None
    text = text.strip()
    if not text or text in ("0:00", "00:00", "00:00:00"):
        return None
    parts = [int(p) for p in re.findall(r"\d+", text)]
    if not parts:
        return None
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return parts[0]


def parse_date(text):
    if not text:
        return None
    try:
        from email.utils import parsedate_to_datetime
        return parsedate_to_datetime(text).date().isoformat()
    except Exception:  # noqa: BLE001
        return None


def direct_audio(url, collection):
    """روابط أسرع (بدون عمليات تحويل) عند الإمكان."""
    if not url:
        return url
    if collection == "khawatir":
        m = re.search(r"/play/\d+/(.+)$", url)
        if m:
            decoded = urllib.parse.unquote(m.group(1))
            if decoded.startswith("http"):
                return decoded
    if "dts.podtrac.com/redirect.mp3/" in url:
        return "https://" + url.split("dts.podtrac.com/redirect.mp3/", 1)[1]
    return url


def item_fields(item):
    title = strip_html((item.findtext("title") or "").strip())
    desc = strip_html(item.findtext("description") or "")
    enc = item.find("enclosure")
    audio = enc.get("url", "") if enc is not None else ""
    if not audio:
        mc = item.find(f"{MEDIA}content")
        audio = mc.get("url", "") if mc is not None else ""
    dur = parse_duration(item.findtext(f"{ITUNES}duration") or "")
    if dur is None:
        mc = item.find(f"{MEDIA}content")
        if mc is not None:
            dur = parse_duration(mc.get("duration", ""))
    return {
        "title": title,
        "desc": desc,
        "audio": audio,
        "dur": dur,
        "date": parse_date(item.findtext("pubDate") or ""),
        "guid": (item.findtext("guid") or "").strip(),
    }


def clean_summary(text, limit=320):
    text = re.sub(r"\s+", " ", text or "").strip()
    # إزالة أي نصوص إعلانية متسربة في وصف المصدر
    text = re.split(r"\s+Ad\s*:\s*", text, maxsplit=1, flags=re.I)[0]
    text = re.split(r"\s+إعلان\s*:", text, maxsplit=1)[0]
    text = text.strip(" -–—|")
    if not text:
        return ""
    if len(text) > limit:
        text = text[:limit].rsplit(" ", 1)[0] + " …"
    return text


# ---------------------------------------------------------------- المجموعات
def build_khawatir():
    """خواطر الشعراوي حول القرآن الكريم (anchor)."""
    root = ET.fromstring(http_get(FEEDS["khawatir"]))
    eps = []
    for item in root.find("channel").findall("item"):
        f = item_fields(item)
        if not f["audio"] or not f["title"]:
            continue
        title = f["title"]
        # تنظيف العنوان: "الأعلي 02 ( الأخيرة )" / "المائدة 50 والأخيرة" / "هود 17 ج2"
        t = re.sub(r"\s*\([^)]*\)\s*$", "", title).strip()
        t = re.sub(r"\s*و(?:ال)?أخيرة\s*$", "", t).strip()
        t = re.sub(r"\s*ج\s*\d+\s*$", "", t).strip()
        m = re.match(r"^(.*?)[\s\-]+(\d{1,3})$", t)
        if m:
            sname, ep = m.group(1).strip(), int(m.group(2))
        else:
            sname, ep = t, None
        s = match_surah(sname)
        if not s and f["desc"]:
            # هروب عبر الوصف: "سورة هود الحلقة 17 ج2 ..."
            md = re.search(r"سورة\s+([^\s،.؛]+)", f["desc"])
            if md:
                s = match_surah(md.group(1))
        surah, surah_name, kind = (s if s else (None, None, None))
        eps.append({
            "title": (f"سورة {surah_name} — الحلقة {ep}" if surah_name and ep
                      else title),
            "raw": title,
            "summary": clean_summary(f["desc"]) or
                       (f"من سلسلة خواطر الشيخ محمد متولي الشعراوي حول "
                        f"تفسير سورة {surah_name}." if surah_name else ""),
            "audio": direct_audio(f["audio"], "khawatir"),
            "dur": f["dur"], "date": f["date"],
            "surah": surah, "ep": ep, "kind": kind,
        })
    eps.sort(key=lambda e: (e["surah"] or 999, e["ep"] or 999))
    return eps


def build_tafsir():
    """سلسلة التفسير الأسبوعية (mhammady)."""
    root = ET.fromstring(http_get(FEEDS["tafsir"]))
    eps, seen = [], set()
    for item in root.find("channel").findall("item"):
        f = item_fields(item)
        if not f["audio"] or not f["title"]:
            continue
        raw = f["title"]
        # صيغ: 032_As-Sajdah027_030 | AshShuara224_227 | Al-Araf204-206
        t = re.sub(r"\s*Part\s*\d+\s*$", "", raw, flags=re.I).strip()
        t = re.sub(r"(\d{3}_\d{3})(?:_\d+)+$", r"\1", t)  # Al-Maidah054_054_2
        lead = re.match(r"^(\d{3})[_\s]+(.+)$", t)
        body = lead.group(2) if lead else t
        rng = re.search(r"(\d{1,3})\s*[_-]\s*(\d{1,3})\s*$", body)
        start = end = None
        slug = body
        if rng:
            start, end = int(rng.group(1)), int(rng.group(2))
            slug = body[: rng.start()].strip()
        else:
            m2 = re.search(r"(\d{1,3})\s*$", body)
            if m2:
                start = end = int(m2.group(1))
                slug = body[: m2.start()].strip()
        surah = None
        if lead:
            surah = int(lead.group(1))
        if surah is None:
            surah = slug_to_num(slug)
        if surah is None:
            s = match_surah(slug)
            surah = s[0] if s else None
        surah_name = SURAHS[surah - 1][1] if surah else None
        kind = SURAHS[surah - 1][2] if surah else None
        key = (surah, start, end)
        if key in seen:
            continue
        seen.add(key)
        if surah_name and start is not None:
            if start == end:
                scope = f"الآية {start} من سورة {surah_name}"
            else:
                scope = f"الآيات من {start} إلى {end} من سورة {surah_name}"
            title = f"سورة {surah_name} — " + (
                f"الآية {start}" if start == end else f"الآيات {start}–{end}")
            summary = (f"من دروس التفسير لفضيلة الشيخ محمد متولي الشعراوي "
                       f"رحمه الله: شرح {scope}، وبيان معانيها وما تبعها من "
                       f"أحكام ودروس ({kind}).")
        else:
            title, summary = raw, clean_summary(f["desc"])
        eps.append({
            "title": title, "raw": raw, "summary": summary,
            "audio": direct_audio(f["audio"], "tafsir"),
            "dur": f["dur"], "date": f["date"],
            "surah": surah, "from": start, "to": end, "kind": kind,
        })
    eps.sort(key=lambda e: (e["surah"] or 999, e["from"] or 0, e["to"] or 0))
    return eps


def build_tafsir_kamel():
    """تفسير الشعراوي كاملاً (spreaker)."""
    root = ET.fromstring(http_get(FEEDS["tafsir-kamel"]))
    eps = []
    for item in root.find("channel").findall("item"):
        f = item_fields(item)
        if not f["audio"] or not f["title"]:
            continue
        title = f["title"]
        s = match_surah(re.sub(r"^\d+[\s_\-]+", "", title))
        surah = s[0] if s else None
        summary = (f"من سلسلة تفسير القرآن الكريم كاملاً للشيخ محمد متولي "
                   f"الشعراوي رحمه الله — {title}.")
        eps.append({
            "title": title, "raw": title, "summary": summary,
            "audio": direct_audio(f["audio"], "tafsir-kamel"),
            "dur": f["dur"], "date": f["date"],
            "surah": surah, "kind": SURAHS[surah - 1][2] if surah else None,
        })
    return eps


def build_khawatir_imaniya():
    """خواطر إيمانية مختارة (podeo) — عناوين وملخصات غنية."""
    root = ET.fromstring(http_get(FEEDS["khawatir-imaniya"]))
    eps = []
    for item in root.find("channel").findall("item"):
        f = item_fields(item)
        if not f["audio"] or not f["title"]:
            continue
        eps.append({
            "title": f["title"], "raw": f["title"],
            "summary": clean_summary(f["desc"], 420),
            "audio": direct_audio(f["audio"], "khawatir-imaniya"),
            "dur": f["dur"], "date": f["date"],
            "surah": None, "kind": None,
        })
    return eps


COLLECTIONS = [
    {
        "id": "khawatir",
        "title": "خواطر الشعراوي حول القرآن",
        "desc": ("خواطر فضيلة الشيخ محمد متولي الشعراوي الإيمانية حول آيات "
                 "القرآن الكريم — مرتبة حسب السور معترقة ومرقّمة."),
        "file": "khawatir",
        "build": build_khawatir,
        "filter": "surah",
    },
    {
        "id": "tafsir",
        "title": "دروس التفسير — الجمعة بعد الظهر",
        "desc": ("سلسلة دروس التفسير الأسبوعية التي كان يقدّمها الشيخ على "
                 "القناة الأولى يوم الجمعة بعد صلاة الظهر، مرتّبة حسب السور "
                 "والآيات."),
        "file": "tafsir",
        "build": build_tafsir,
        "filter": "surah",
    },
    {
        "id": "tafsir-kamel",
        "title": "تفسير الشعراوي كاملاً",
        "desc": "سلسلة تفسير القرآن الكريم كاملًا للشيخ محمد متولي الشعراوي رحمه الله.",
        "file": "tafsir-kamel",
        "build": build_tafsir_kamel,
        "filter": "surah",
    },
    {
        "id": "khawatir-imaniya",
        "title": "خواطر إيمانية مختارة",
        "desc": "خواطر إيمانية مختارة بعناوينها وملخصاتها الكاملة.",
        "file": "khawatir-imaniya",
        "build": build_khawatir_imaniya,
        "filter": None,
    },
]


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    meta = []
    for col in COLLECTIONS:
        print(f"--> {col['title']} ...", flush=True)
        try:
            eps = col["build"]()
        except Exception as exc:  # noqa: BLE001
            print(f"    فشل: {exc}")
            continue
        # ترقيم الحلقات داخل المجموعة
        for i, ep in enumerate(eps, 1):
            ep["n"] = i
        out = {
            "id": col["id"],
            "title": col["title"],
            "count": len(eps),
            "episodes": eps,
        }
        path = os.path.join(DATA_DIR, f"{col['file']}.js")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("window.SHARAWY_DATA=window.SHARAWY_DATA||{};\n")
            fh.write(f"window.SHARAWY_DATA[{json.dumps(col['id'])}]=")
            json.dump(out, fh, ensure_ascii=False, separators=(",", ":"))
            fh.write(";\n")
        size = os.path.getsize(path) / 1024
        print(f"    {len(eps)} حلقة | {size:.0f} كيلوبايت")
        meta.append({
            "id": col["id"], "title": col["title"], "desc": col["desc"],
            "count": len(eps), "file": col["file"], "filter": col["filter"],
        })

    path = os.path.join(DATA_DIR, "collections.js")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("window.SHARAWY_COLLECTIONS=")
        json.dump(meta, fh, ensure_ascii=False, separators=(",", ":"))
        fh.write(";\n")
    print("تم إنشاء قاعدة البيانات في:", DATA_DIR)
    print("إجمالي الحلقات:", sum(c["count"] for c in meta))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
