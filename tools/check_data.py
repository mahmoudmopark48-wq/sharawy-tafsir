# -*- coding: utf-8 -*-
"""فحص سريع لجودة البيانات المولّدة."""
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

for f in ["khawatir", "tafsir", "tafsir-kamel", "khawatir-imaniya"]:
    src = open(f"data/{f}.js", encoding="utf-8").read()
    m = re.search(r"\]\s*=\s*(\{.*\})\s*;\s*$", src, re.S)
    obj = json.loads(m.group(1))
    eps = obj["episodes"]
    print("==", obj["title"], obj["count"])
    for e in eps[:3] + eps[-2:]:
        print("  #%s | %s | dur=%s | surah=%s" % (e["n"], e["title"], e["dur"], e["surah"]))
        print("      audio:", e["audio"][:70])
        print("      summary:", (e["summary"] or "")[:105])
    print("  بدون سورة:", sum(1 for e in eps if not e["surah"]),
          "| بدون مدة:", sum(1 for e in eps if not e["dur"]),
          "| بدون ملخص:", sum(1 for e in eps if not e["summary"]))
    dups = len(eps) - len({(e["title"], e["dur"], e["audio"]) for e in eps})
    print("  مكرر:", dups)
