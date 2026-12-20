"""Mathematical alphanumerics: every styled alphabet of U+1D400..1D7FF plus the Letterlike exceptions."""
from fontTools.misc.transform import Transform

from . import redesign
from .core import CAP, SLANT, XH
from .geom import Shape, rect

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = "abcdefghijklmnopqrstuvwxyz"
GREEK_UC = [0x391 + i for i in range(17)] + [0x3F4] + [0x3A3 + i for i in range(7)] + [0x2207]
GREEK_LC = [0x3B1 + i for i in range(25)] + [0x2202, 0x3F5, 0x3D1, 0x3F0, 0x3D5, 0x3F1, 0x3D6]

# Unicode left holes in the block for letters that already existed in Letterlike Symbols.
HOLES = {
    0x1D455: 0x210E,
    0x1D49D: 0x212C, 0x1D4A0: 0x2130, 0x1D4A1: 0x2131, 0x1D4A3: 0x210B, 0x1D4A4: 0x2110, 0x1D4A7: 0x2112,
    0x1D4A8: 0x2133, 0x1D4AD: 0x211B, 0x1D4BA: 0x212F, 0x1D4BC: 0x210A, 0x1D4C4: 0x2134,
    0x1D506: 0x212D, 0x1D50B: 0x210C, 0x1D50C: 0x2111, 0x1D515: 0x211C, 0x1D51D: 0x2128,
    0x1D53A: 0x2102, 0x1D53F: 0x210D, 0x1D545: 0x2115, 0x1D547: 0x2119, 0x1D548: 0x211A, 0x1D549: 0x211D,
    0x1D551: 0x2124,
}

# Shapes chosen for formulas rather than running text: a tailed l and a serifed I keep
# l / I / 1 / | apart when they stand alone as variables.
MATH_FORMS = {"l": "l.ss02", "I": "I.1"}

# (upper start, lower start, source cut, suffix, use math forms)
LATIN = [
    (0x1D400, 0x1D41A, "b", ".bd", True),
    (0x1D434, 0x1D44E, "i", ".it", True),
    (0x1D468, 0x1D482, "bi", ".bi", True),
    (0x1D5D4, 0x1D5EE, "b", ".bd", False),     # sans-serif bold: Inter's plain forms
    (0x1D608, 0x1D622, "i", ".it", False),
    (0x1D63C, 0x1D656, "bi", ".bi", False),
]
GREEK = [
    (0x1D6A8, 0x1D6C2, "b", ".bd"),
    (0x1D6E2, 0x1D6FC, "i", ".it"),
    (0x1D71C, 0x1D736, "bi", ".bi"),
    (0x1D756, 0x1D770, "b", ".bd"),
    (0x1D790, 0x1D7AA, "bi", ".bi"),
]
NOTO_BLOCKS = [  # (first, last) taken from Noto Sans Math, rescaled to Inter's cap height
    (0x1D504, 0x1D537), (0x1D56C, 0x1D59F),      # Fraktur (blackboard bold is drawn in bb.py)
]


def tgt(cp):
    return HOLES.get(cp, cp)


def build(B):
    B.slanted = set()     # glyphs drawn on Inter's italic angle
    B.style_of = {}       # glyph -> (style suffix, base glyph name in Inter Regular)
    redesign.install(B)
    B.slanted.add("uni2113")

    def imp(srckey, cp_src, suffix, math_forms=True, name_override=None):
        s = B.src(srckey)
        g = name_override or s.name(cp_src)
        if g is None:
            return None
        base = g
        if math_forms and g in MATH_FORMS:
            g = MATH_FORMS[g]
        new = g + suffix
        if not B.has(new):
            B.imp(srckey, g, new)
            if "i" in srckey:
                B.slanted.add(new)
            B.style_of[new] = (suffix, base)
        return new

    # nabla does not exist in Inter: it is Delta turned upside down (per cut).
    for key, suffix in (("r", ""), ("b", ".bd"), ("i", ".it"), ("bi", ".bi")):
        up = B.src("r" if key in ("r", "i") else "b")
        d = up.shape("uni0394").flipy(CAP / 2)
        w = up.width("uni0394")
        if "i" in key:
            d = d.skew(SLANT)
            B.slanted.add("uni2207" + suffix)
        B.add("uni2207" + suffix, d, w, 0x2207 if key == "r" else None)

    def name_in(srckey, cp, suffix, math_forms=True):
        if cp == 0x2207:
            return "uni2207" + suffix
        return imp(srckey, cp, suffix, math_forms)

    # Latin
    for u0, l0, key, suffix, mf in LATIN:
        for i, ch in enumerate(UPPER):
            B.map(tgt(u0 + i), name_in(key, ord(ch), suffix, mf))
        for i, ch in enumerate(LOWER):
            B.map(tgt(l0 + i), name_in(key, ord(ch), suffix, mf))
    # sans-serif upright = Inter Regular itself
    for i, ch in enumerate(UPPER):
        B.map(0x1D5A0 + i, B.gname(ch))
    for i, ch in enumerate(LOWER):
        B.map(0x1D5BA + i, B.gname(ch))
    # dotless italic i, j
    B.map(0x1D6A4, imp("i", 0x131, ".it"))
    B.map(0x1D6A5, imp("i", 0x237, ".it"))
    for key, suffix in (("b", ".bd"), ("bi", ".bi")):
        imp(key, 0x131, suffix)
        imp(key, 0x237, suffix)

    # Greek
    for u0, l0, key, suffix in GREEK:
        for i, cp in enumerate(GREEK_UC):
            B.map(u0 + i, name_in(key, cp, suffix))
        for i, cp in enumerate(GREEK_LC):
            B.map(l0 + i, name_in(key, cp, suffix))
    # opt-in cursive forms: hooked x i u q (ss10), wavy z (ss11), swash z (ss12), hooked v w (ss14)
    B.feat_names["ss10"] = "Hooked math italics"
    B.feat_names["ss11"] = "Wavy z"
    B.feat_names["ss12"] = "Swash z"
    B.feat_names["ss14"] = "Hooked v and w"
    hooked = tuple(g for g in redesign.HOOKED if g not in ("z", "v", "w"))
    for key, suffix in (("i", ".it"), ("bi", ".bi")):
        for tag, variant, names in (("ss10", ".hk", hooked), ("ss14", ".hk", ("v", "w")),
                                    ("ss12", ".hk", ("z",)), ("ss11", ".wv", ("z",))):
            for g in names:
                if not B.has(g + suffix):
                    continue
                new = g + variant + suffix
                B.imp(key, g + variant, new)
                B.slanted.add(new)
                B.style_of[new] = (suffix, g)
                B.feat[tag][g + suffix] = new
        B.feat["ss11"]["z.hk" + suffix] = "z.wv" + suffix      # ss11 + ss12 together: wavy wins
    # digamma (bold)
    B.map(0x1D7CA, imp("b", 0x3DC, ".bd"))
    B.map(0x1D7CB, imp("b", 0x3DD, ".bd"))

    # digits
    for i in range(10):
        d = B.gname(chr(0x30 + i))
        B.map(0x1D7CE + i, imp("b", 0x30 + i, ".bd"))      # bold
        B.map(0x1D7EC + i, imp("b", 0x30 + i, ".bd"))      # sans bold
        B.map(0x1D7E2 + i, d)                               # sans

    # Fraktur: donor outlines from Noto Sans Math
    noto = B.src("noto")
    k = CAP / noto.tt["OS/2"].sCapHeight
    for a, b in NOTO_BLOCKS:
        for cp in range(a, b + 1):
            t = tgt(cp)
            g = noto.name(t)
            if g is None:
                continue
            name = B.uname(t)
            sh = Shape.from_ops(noto.ops(g)).scale(k)
            B.add(name, sh, noto.gs[g].width * k, t)
    # monospace: Paper Mono, scaled to Inter's cap height (Medium for script sizes)
    paper, paper_m = B.src("paper"), B.src("paperm")
    k = CAP / paper.tt["OS/2"].sCapHeight
    for start, chars in ((0x1D670, UPPER), (0x1D68A, LOWER), (0x1D7F6, "0123456789")):
        for i, ch in enumerate(chars):
            g = paper.name(ord(ch))
            name = B.uname(start + i)
            B.add(name, Shape.from_ops(paper.ops(g)).scale(k), round(paper.gs[g].width * k), start + i)
            B.add(name + ".st", Shape.from_ops(paper_m.ops(g)).scale(k), round(paper_m.gs[g].width * k))
            B.feat["ssty"][name] = [name + ".st", name + ".st"]
    # dotless forms for accents
    B.feat["dtls"]["i"] = "dotlessi"
    B.feat["dtls"]["j"] = "uni0237"
    for suffix in (".it", ".bd", ".bi"):
        B.feat["dtls"]["i" + suffix] = "dotlessi" + suffix
        B.feat["dtls"]["j" + suffix] = "uni0237" + suffix
    for suffix in (".it", ".bi"):
        B.feat["dtls"]["i.hk" + suffix] = "dotlessi.hk" + suffix
    return B
