"""Script-size optical variants (the `ssty` feature).

Letters and digits used in sub/superscripts come from heavier Inter cuts, so that after the engine
scales them down their stems match the surrounding full-size text.  Primes get full-size variants
positioned so that a superscripted prime lands exactly where Inter's own prime sits."""
from fontTools.misc.transform import Transform

from .alphabets import GREEK_LC, GREEK_UC, LOWER, UPPER
from .mathtable import CONSTANTS

# cut used for (script, scriptscript) per style suffix
CUTS = {"": ("m", "sb"), ".it": ("mi", "sbi"), ".bd": ("xb", "xb"), ".bi": ("xbi", "xbi")}


def build(B):
    ssty = B.feat["ssty"]

    def variant(name, srcname, suffix, slanted, base):
        cuts = CUTS[suffix]
        alts = []
        for level, cut in zip((".st", ".sts"), cuts):
            if level == ".sts" and cuts[0] == cuts[1]:
                alts.append(alts[0])
                continue
            s = B.src(cut)
            if not s.has(srcname):
                return
            new = name + level
            B.imp(cut, srcname, new)
            if slanted:
                B.slanted.add(new)
            B.style_of[new] = (suffix, base)
            alts.append(new)
        ssty[name] = alts

    # styled alphabets imported by alphabets.py
    for name, (suffix, base) in list(B.style_of.items()):
        if suffix not in CUTS or not name.endswith(suffix):
            continue
        variant(name, name[: -len(suffix)], suffix, name in B.slanted, base)
    # upright letters, digits and Greek straight from the base font
    cps = [ord(c) for c in UPPER + LOWER + "0123456789"] + [c for c in GREEK_UC + GREEK_LC if c != 0x2207] + [0x131, 0x237, 0x2113]
    redrawn = getattr(B, "redrawn", set())
    for cp in cps:
        name = B.cmap.get(cp)
        if name and (name not in B.new or name in redrawn) and name not in ssty:
            variant(name, name, "", name in B.slanted, name)
    # dotless forms must survive in scripts too
    dtls = B.feat["dtls"]
    for g, dl in list(dtls.items()):
        if g in ssty and dl in ssty:
            for a, b in zip(ssty[g], ssty[dl]):
                dtls[a] = b

    # stylistic sets must reach the script-size forms whichever feature the engine applies first
    for tag in ("ss10", "ss11", "ss12", "ss14"):
        for g, alt in list(B.feat[tag].items()):
            if g in ssty and alt in ssty:
                for a, b in zip(ssty[g], ssty[alt]):
                    B.feat[tag][a] = b

    # primes
    up = CONSTANTS["SuperscriptShiftUp"]
    sc = CONSTANTS["ScriptPercentScaleDown"] / 100
    for cp in (0x2032, 0x2033, 0x2034, 0x2057, 0x2035, 0x2036, 0x2037):
        name = B.cmap.get(cp)
        if not name:
            continue
        g = B.glyph(name)
        sh = g.shape.transform(Transform(1 / sc, 0, 0, 1 / sc, 0, -up / sc))
        B.add(name + ".st", sh, g.width / sc)
        ssty[name] = [name + ".st", name + ".st"]
