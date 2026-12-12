# -*- coding: utf-8 -*-
"""يولّد js/surahs.js من قائمة السور في build_data."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

from build_data import SURAHS  # noqa: E402

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(root, "js", "surahs.js")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w", encoding="utf-8") as fh:
    fh.write("window.SHARAWY_SURAHS=")
    fh.write(str([[n, name, kind] for n, name, kind in SURAHS]).replace("'", '"'))
    fh.write(";\n")
print("تم:", path, os.path.getsize(path), "بايت")
