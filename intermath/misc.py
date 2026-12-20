"""Miscellaneous symbols: quantifiers, angles, letterlike forms, invisible operators, donor glyphs."""
from .core import AXIS, CAP, SLANT, SW, XH
from .geom import Shape, arc, curve, hbar, line, poly, polyline, rect, vbar
from .kit import negate, slash

A = AXIS


def build(B):
    r = B.src("r")
    # quantifiers: Inter's A and E turned round
    a = r.shape("A")
    B.add("uni2200", a.flipy(CAP / 2), r.width("A"), 0x2200)
    e = r.shape("E")
    we = r.width("E")
    ex = e.flipx(we / 2)
    B.add("uni2203", ex, we, 0x2203)
    B.add("uni2204", ex | slash(-190, CAP + 190, we / 2, CAP / 2, w=160, slope=0.34), we, 0x2204)
    B.add("uni2201", r.shape("C"), r.width("C"), 0x2201)
    # reversed not sign
    n = B.shape("logicalnot")
    B.add("uni2310", n.flipx(B.width("logicalnot") / 2), B.width("logicalnot"), 0x2310)
    # end of proof
    B.add("uni220E", rect(190, 0, 190 + 760, 1118), 1140, 0x220E)
    # angles
    x0, x1, y0, y1 = 190, 1250, 0, 1040
    ang = polyline([(x1 - 60, y1 + 40), (x0 + 120, y0 + SW / 2), (x1 + 400, y0 + SW / 2)], SW, miter_limit=20) & rect(x0 - 200, y0, x1, y1)
    B.add("uni2220", ang, x1 + 190, 0x2220)
    arcm = arc(x0 + 120, y0 + SW / 2, 560, 560, 0, 44.5, 140)
    B.add("uni2221", ang | arcm, x1 + 190, 0x2221)
    sph = polyline([(x1 + 300, A + 480 + 140), (x0 + 60, A), (x1 + 300, A - 480 - 140)], SW, miter_limit=20) & rect(x0 - 200, A - 480, x1, A + 480)
    B.add("uni2222", sph | arc(x0 + 60, A, 620, 620, -24, 24, 140), x1 + 190, 0x2222)
    B.add("uni221F", rect(190, 0, 190 + SW, 1040) | rect(190, 0, 1230, SW), 1420, 0x221F)
    # mho: Omega turned upside down
    om = r.shape("Omega") if r.has("Omega") else r.shape(r.name(0x3A9))
    wom = r.width(r.name(0x3A9))
    B.add("uni2127", om.flipy(CAP / 2).flipx(wom / 2), wom, 0x2127)
    # Planck constant over two pi: Inter Italic's barred h
    it = B.src("i")
    B.imp("i", "hbar", "hbar.it", 0x210F)
    B.slanted.add("hbar.it")
    B.style_of["hbar.it"] = (".it", "hbar")
    # turned sans-serif capitals (game quantifier etc.)
    for cp, g in ((0x2141, "G"), (0x2142, "L"), (0x2144, "Y")):
        sh = r.shape(g)
        w = r.width(g)
        B.add(B.uname(cp), sh.flipy(CAP / 2).flipx(w / 2), w, cp)
    B.add("uni2143", r.shape("L").flipx(r.width("L") / 2), r.width("L"), 0x2143)

    # primes: a tapered stroke leaning well past the italic angle, so that it cannot be taken for an
    # apostrophe; multiple and reversed primes are built from the same stroke
    P_Y0, P_Y1, P_LEAN, P_WB, P_WT, P_LSB, P_RSB, P_PITCH = 915, 1490, 215, 104, 216, 92, 64, 345
    def prime_strokes(n, rev=False):
        sh = None
        for i in range(n):
            xb = P_LSB + P_WB / 2 + i * P_PITCH
            st = poly([(xb - P_WB / 2, P_Y0), (xb + P_WB / 2, P_Y0), (xb + P_LEAN + P_WT / 2, P_Y1), (xb + P_LEAN - P_WT / 2, P_Y1)])
            sh = st if sh is None else sh | st
        w = P_LSB + P_WB / 2 + (n - 1) * P_PITCH + P_LEAN + P_WT / 2 + P_RSB
        return (sh.flipx(w / 2) if rev else sh), w
    for cp, n, rev in ((0x2032, 1, False), (0x2033, 2, False), (0x2034, 3, False), (0x2057, 4, False),
                       (0x2035, 1, True), (0x2036, 2, True), (0x2037, 3, True)):
        sh, w = prime_strokes(n, rev)
        B.add(B.cmap.get(cp) or B.uname(cp), sh, w, cp)

    # invisible operators and the medium mathematical space
    for cp in (0x2061, 0x2062, 0x2063, 0x2064):
        B.add(B.uname(cp), [], 0, cp)
    if 0x205F not in B.cmap:
        B.add("uni205F", [], 455, 0x205F)

    # Weierstrass p: a monoline script p (entry curl, descending stem, loop, bowl), on the italic angle
    wp = curve([
        ((100, 690), (100, 900), (140, 1035), (250, 1035)),
        ((250, 1035), (365, 1035), (400, 930), (400, 780)),
        ((400, 780), (400, 450), (300, 150), (300, -180)),
        ((300, -180), (300, -280), (360, -335), (445, -335)),
        ((445, -335), (530, -335), (590, -280), (590, -180)),
        ((590, -180), (590, 220), (600, 1035), (840, 1035)),
        ((840, 1035), (1000, 1035), (1080, 860), (1080, 640)),
        ((1080, 640), (1080, 330), (990, 55), (840, 55)),
        ((840, 55), (740, 55), (680, 120), (600, 200)),
    ], 170).skew(SLANT, XH / 2)
    B.add("uni2118", wp.t(60 - wp.bounds[0], 0), 1300, 0x2118)
    B.slanted.add("uni2118")

    # donor glyphs from Noto Sans Math: Hebrew letterlike symbols, card suits, music signs, Maltese cross
    noto = B.src("noto")
    k = CAP / noto.tt["OS/2"].sCapHeight
    for cp in (0x2135, 0x2136, 0x2137, 0x2138, 0x2660, 0x2661, 0x2662, 0x2663, 0x2664, 0x2665, 0x2666, 0x2667, 0x266D, 0x266E, 0x266F, 0x2720,
               0x2311, 0x237C, 0x23E7, 0x2621, 0x263B, 0x273D, 0x279B):
        g = noto.name(cp)
        if g is None:
            continue
        B.add(B.uname(cp), Shape.from_ops(noto.ops(g)).scale(k), noto.gs[g].width * k, cp)
