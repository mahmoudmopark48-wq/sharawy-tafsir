# -*- coding: utf-8 -*-
"""يولّد أيقونات التطبيق (زخرفة هندسية ذهبية على أخضر غامق)."""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "icons")
os.makedirs(OUT, exist_ok=True)

SIZE = 512
DARK_TOP = (11, 59, 46)     # #0b3b2e
DARK_BOT = (4, 26, 21)      # #041a15
GOLD = (217, 180, 91)
GOLD_LIGHT = (242, 221, 166)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def star_points(cx, cy, r_out, r_in, points=8, rot=-math.pi / 2):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * math.pi / points
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rounded(draw, box, rad, **kw):
    draw.rounded_rectangle(box, radius=rad, **kw)


def make(size, path, opaque_square=False):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    s = size
    # الخلفية
    for y in range(s):
        t = y / max(s - 1, 1)
        rounded(d, [0, y, s - 1, y], 0, fill=lerp(DARK_TOP, DARK_BOT, t) + (255,))
    if not opaque_square:
        # قصّ الزوايا لشكل أيقونة دائري ناعم
        mask = Image.new("L", (s, s), 0)
        md = ImageDraw.Draw(mask)
        r = int(s * 0.22)
        md.rounded_rectangle([0, 0, s - 1, s - 1], radius=r, fill=255)
        img.putalpha(mask)

    cx = cy = s / 2
    # حلقات ذهبية
    for rr, w, col in [
        (0.40 * s, max(3, s // 90), GOLD),
        (0.32 * s, max(2, s // 120), GOLD_LIGHT),
    ]:
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=col + (255,), width=w)

    # نجمة ثمانية مزدوجة
    for rot, col, alpha in [(-math.pi / 2, GOLD, 255), (-math.pi / 2 + math.pi / 8, GOLD_LIGHT, 230)]:
        pts = star_points(cx, cy, 0.26 * s, 0.13 * s, 8, rot)
        d.polygon(pts, outline=col + (alpha,), width=max(2, s // 110))

    # دائرة مركزية
    cr = 0.085 * s
    d.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=GOLD + (255,))
    cr2 = 0.045 * s
    d.ellipse([cx - cr2, cy - cr2, cx + cr2, cy + cr2], fill=DARK_BOT + (255,))

    # نقاط زخرفية حول الحلقة
    for i in range(16):
        a = i * 2 * math.pi / 16
        px = cx + 0.36 * s * math.cos(a)
        py = cy + 0.36 * s * math.sin(a)
        r = max(2, s // 130)
        d.ellipse([px - r, py - r, px + r, py + r], fill=GOLD_LIGHT + (220,))

    img.save(path)
    print("تم:", path, img.size)


make(512, os.path.join(OUT, "icon-512.png"))
make(192, os.path.join(OUT, "icon-192.png"))
make(180, os.path.join(OUT, "apple-touch-icon.png"), opaque_square=True)
