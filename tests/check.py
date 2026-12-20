#!/usr/bin/env python3
"""Sanity checks on the built font:  python3 tests/check.py [path/to/InterMath-Regular.otf]"""
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist", "InterMath-Regular.otf")
font = TTFont(path)
cmap = font.getBestCmap()
glyphs = font.getGlyphSet()
math = font["MATH"].table
failures = []


def check(ok, message):
    if not ok:
        failures.append(message)


def bounds(name):
    pen = BoundsPen(glyphs)
    glyphs[name].draw(pen)
    return pen.bounds


# 1. every Mathematical Alphanumeric Symbol (the block's reserved holes live in Letterlike Symbols)
HOLES = {0x1D455, 0x1D49D, 0x1D4A0, 0x1D4A1, 0x1D4A3, 0x1D4A4, 0x1D4A7, 0x1D4A8, 0x1D4AD, 0x1D4BA, 0x1D4BC,
         0x1D4C4, 0x1D506, 0x1D50B, 0x1D50C, 0x1D515, 0x1D51D, 0x1D53A, 0x1D53F, 0x1D545, 0x1D547, 0x1D548,
         0x1D549, 0x1D551, 0x1D6A6, 0x1D6A7, 0x1D7CC, 0x1D7CD}
missing = [cp for cp in range(0x1D400, 0x1D800) if cp not in HOLES and cp not in cmap]
check(not missing, "missing math alphanumerics: " + " ".join("%X" % c for c in missing[:20]))
for cp in (0x210E, 0x212C, 0x2130, 0x2131, 0x210B, 0x2110, 0x2112, 0x2133, 0x211B, 0x212F, 0x210A, 0x2134,
           0x212D, 0x210C, 0x2111, 0x211C, 0x2128, 0x2102, 0x210D, 0x2115, 0x2119, 0x211A, 0x211D, 0x2124, 0x2113):
    check(cp in cmap, "missing letterlike U+%04X" % cp)

# 1b. every symbol unicode-math can ask for (the two stretchy Arabic operators are out of scope)
SKIP = {0x1EEF0, 0x1EEF1}
table = [line.split() for line in open(os.path.join(ROOT, "tests", "unicode-math-symbols.txt")) if not line.startswith("#")]
absent = [(cp, name) for cp, name in ((int(a, 16), b) for a, b in table) if cp not in cmap and cp not in SKIP]
check(not absent, "%d unicode-math symbols missing: %s" % (len(absent), " ".join("%04X" % cp for cp, _ in absent[:40])))
empty = [cp for cp in (int(a, 16) for a, _ in table) if cp in cmap and cp > 0x2064 and bounds(cmap[cp]) is None]
check(not empty, "symbols with no outline: " + " ".join("%04X" % cp for cp in empty[:40]))

# 2. the symbols every engine reaches for
CORE = ("+−×÷±∓=≠<>≤≥≪≫≈≡∼≃≅∝∈∉∋⊂⊃⊆⊇∪∩∖∅∀∃∄¬∧∨⊕⊗⊙∘∙⋅∗∞∂∇√∛∜∑∏∐∫∬∭∮∯∰"
        "←→↑↓↔↕⇐⇒⇑⇓⇔↦⟵⟶⟷⟸⟹⟺⟼↪↩↠⇀↼⌈⌉⌊⌋⟨⟩⟦⟧‖∣∥∦′″‴ℏℓ℘ℵ⊥⊤⊢⊣⊨⋮⋯⋰⋱∴∵⋃⋂⨁⨂⨀⨆⋁⋀⏞⏟⏜⏝⎴⎵")
for ch in CORE:
    check(ord(ch) in cmap, "missing U+%04X %s" % (ord(ch), ch))

# 3. MATH table
consts = math.MathConstants
check(consts.AxisHeight.Value == 583, "axis height")
check(consts.ScriptPercentScaleDown == 70 and consts.ScriptScriptPercentScaleDown == 55, "script scaling")
variants = math.MathVariants
vert = dict(zip(variants.VertGlyphCoverage.glyphs, variants.VertGlyphConstruction))
horiz = dict(zip(variants.HorizGlyphCoverage.glyphs, variants.HorizGlyphConstruction))
for ch in "()[]{}|‖⟨⟩⌈⌉⌊⌋√/":
    c = vert.get(cmap[ord(ch)])
    check(c is not None and len(c.MathGlyphVariantRecord) >= 4, "few vertical sizes for " + ch)
    if ch not in "⟨⟩/":
        check(c is not None and c.GlyphAssembly is not None, "no vertical assembly for " + ch)
for ch in "∑∏∫∮⋃⨁":
    c = vert.get(cmap[ord(ch)])
    check(c is not None and len(c.MathGlyphVariantRecord) >= 2, "no display size for " + ch)
for cp in (0x2192, 0x2190, 0x2194, 0x21D2, 0x23DE, 0x23DF, 0x0302, 0x0303, 0x0305, 0x20D7):
    check(cmap.get(cp) in horiz, "no horizontal stretch for U+%04X" % cp)
for construction in list(vert.values()) + list(horiz.values()):
    asm = construction.GlyphAssembly
    if asm:
        for part in asm.PartRecords:
            check(part.glyph in glyphs, "assembly part missing: %s" % part.glyph)
            if part.PartFlags & 1:
                check(min(part.StartConnectorLength, part.EndConnectorLength) >= variants.MinConnectorOverlap,
                      "extender connectors shorter than the minimum overlap: %s" % part.glyph)

# 4. display operators really are bigger, and sit on the axis
for ch in "∑∫⋃":
    c = vert[cmap[ord(ch)]]
    big = bounds(c.MathGlyphVariantRecord[1].VariantGlyph)
    check(big[3] - big[1] >= consts.DisplayOperatorMinHeight, "display %s too small" % ch)
    check(abs((big[3] + big[1]) / 2 - 583) < 40, "display %s off the axis" % ch)

# 5. features
tags = {r.FeatureTag for r in font["GSUB"].table.FeatureList.FeatureRecord}
for tag in ("ssty", "dtls", "ss09", "ss10", "ss11", "ss12", "ss13", "ss14"):
    check(tag in tags, "missing feature " + tag)
scripts = {r.ScriptTag for r in font["GSUB"].table.ScriptList.ScriptRecord}
check("math" in scripts, "no 'math' script in GSUB")

# 6. no empty outlines among mapped, visible characters
INVISIBLE = {0x20, 0xA0, 0x2061, 0x2062, 0x2063, 0x2064, 0x205F, 0xAD}
for cp, name in cmap.items():
    if cp in INVISIBLE or 0x2000 <= cp <= 0x200F or 0x2028 <= cp <= 0x202F or cp in (0xFEFF, 0x034F, 0x2060):
        continue
    if bounds(name) is None and cp > 0x20:
        failures.append("empty glyph for U+%04X (%s)" % (cp, name))

print("%s: %d glyphs, %d characters" % (os.path.basename(path), len(font.getGlyphOrder()), len(cmap)))
if failures:
    print("%d problem(s):" % len(failures))
    for f in failures[:60]:
        print("  -", f)
    sys.exit(1)
print("all checks passed")
