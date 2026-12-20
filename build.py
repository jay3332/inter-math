#!/usr/bin/env python3
"""Build Inter Math:  python3 build.py  ->  dist/InterMath-Regular.otf and .woff2

--draft skips subroutinisation and the web font (faster while drawing)."""
import os
import sys
import time

from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib import TTFont

from intermath import alphabets, features, mathtable
from intermath.core import ROOT, Builder

VERSION = "1.000"
FAMILY = "Inter Math"
PSNAME = "InterMath-Regular"
MODULES = ("bb", "script", "operators", "relations", "arrows", "arrows2", "delimiters", "bigops", "supops", "accents", "misc", "miscmath", "shapes", "extras", "ssty")


def metadata(B, tt):
    name = tt["name"]
    inter_version = name.getDebugName(5)
    name.names = [r for r in name.names if r.platformID == 3]  # Windows records only
    def setn(i, s):
        name.setName(s, i, 3, 1, 0x409)
    setn(0, "Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter). "
            "Copyright 2026 The Inter Math Project Authors. "
            "Fraktur alphabets and a few symbols: Copyright 2022 The Noto Project Authors (https://github.com/notofonts/math). "
            "Monospace alphabet: Copyright 2025 The Paper Mono Project Authors (https://github.com/paper-design/paper-mono).")
    setn(13, "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
             "This license is available with a FAQ at: https://openfontlicense.org")
    setn(14, "https://openfontlicense.org")
    setn(1, FAMILY); setn(2, "Regular"); setn(4, FAMILY + " Regular"); setn(6, PSNAME)
    setn(3, "%s;%s" % (VERSION, PSNAME))
    setn(5, "Version %s; based on Inter %s" % (VERSION, inter_version.replace("Version ", "")))
    setn(10, "An OpenType math companion to the Inter typeface: math alphabets, operators, arrows, "
             "extensible delimiters and a MATH table, drawn to Inter's metrics and stroke.")
    for i in (7, 8, 9, 11, 12, 16, 17):
        name.removeNames(nameID=i)
    cff = tt["CFF "].cff
    top = cff.topDictIndex[0]
    cff.fontNames = [PSNAME]
    top.FullName = FAMILY + " Regular"
    top.FamilyName = FAMILY
    top.version = VERSION
    top.Copyright = name.getDebugName(0)
    if hasattr(top, "Notice"):
        top.Notice = ""
    tt["head"].fontRevision = float(VERSION)
    tt["OS/2"].achVendID = "IMTH"


def build(out_dir="dist", modules=None, release=False):
    t0 = time.time()
    B = Builder()
    alphabets.build(B)
    for modname in modules if modules is not None else MODULES:
        try:
            mod = __import__("intermath." + modname, fromlist=["build"])
        except ModuleNotFoundError:
            continue
        mod.build(B)
    mathtable.compute_glyph_info(B)
    cmap = dict(B.cmap)
    tt = B.assemble()
    FontBuilder(font=tt).setupCharacterMap(cmap)
    features.apply(B, tt)
    mathtable.write(B, tt)
    metadata(B, tt)
    tt["OS/2"].recalcUnicodeRanges(tt)
    top = tt["CFF "].cff.topDictIndex[0]
    top.recalcFontBBox()
    os.makedirs(os.path.join(ROOT, out_dir), exist_ok=True)
    path = os.path.join(ROOT, out_dir, PSNAME + ".otf")
    if release:
        import cffsubr
        cffsubr.subroutinize(tt)
    tt.save(path)
    if release:
        web = TTFont(path)
        web.flavor = "woff2"
        web.save(os.path.join(ROOT, out_dir, PSNAME + ".woff2"))
    print("built %s: %d glyphs, %d mapped characters, %.1fs" % (path, len(tt.getGlyphOrder()), len(cmap), time.time() - t0))
    return path


if __name__ == "__main__":
    build(release="--draft" not in sys.argv)
