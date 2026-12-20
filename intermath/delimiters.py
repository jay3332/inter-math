"""Fences and radicals with size variants and extensible assemblies."""
import math

from .core import AXIS, SW
from .geom import BIG, Shape, curve, hbar, line, poly, polyline, rect, vbar

A = AXIS
BASE_H = 1860                       # Inter's ( ) [ ] { } run from -279 to 1581
BASE_Y0, BASE_Y1 = -279, 1581
SIZES = [2458, 3072, 3686, 4915, 6144]   # 1.2, 1.5, 1.8, 2.4, 3.0 em: the classic big/Big/bigg/Bigg ladder
CONN = 250
RULE = SW


def _s(h):
    return h / BASE_H


# --- parenthesis -----------------------------------------------------------
def paren_dims(h):
    s = _s(h)
    return 258 * s ** 0.72, 183 * s ** 0.33, 175 * s ** 0.25   # bulge, mid thickness, end width


def paren_half(h, upper=True):
    """Upper half of a left parenthesis; mid-left point at the origin."""
    L = h / 2
    Bu, tm, te = paren_dims(h)
    Bi = Bu + te - tm
    sh = Shape()
    pen = sh.pen()
    pen.moveTo((0, 0))
    pen.curveTo((0, 0.333 * L), (0.38 * Bu, 0.71 * L), (Bu, L))
    pen.lineTo((Bu + te, L))
    pen.curveTo((tm + 0.345 * Bi, 0.64 * L), (tm, 0.30 * L), (tm, 0))
    pen.closePath()
    return sh if upper else sh.flipy(0)


def paren(h):
    return paren_half(h, True) | paren_half(h, False)


# --- brackets --------------------------------------------------------------
def bracket_dims(h):
    s = _s(h)
    return 172 * s ** 0.3, 153 * s ** 0.3, 398 * s ** 0.45    # stem, arm thickness, width


def bracket(h, top=True, bottom=True):
    ts, ta, wd = bracket_dims(h)
    L = h / 2
    sh = rect(0, -L, ts, L)
    if top:
        sh = sh | rect(0, L - ta, wd, L)
    if bottom:
        sh = sh | rect(0, -L, wd, -L + ta)
    return sh


def dbracket(h):
    ts, ta, wd = bracket_dims(h)
    ts *= 0.88
    L = h / 2
    gap = 150 * _s(h) ** 0.3
    wd = wd + gap * 0.6
    return rect(0, -L, ts, L) | rect(ts + gap, -L, 2 * ts + gap, L) | rect(0, L - ta, wd, L) | rect(0, -L, wd, -L + ta)


# --- braces ----------------------------------------------------------------
K = 0.72   # Inter's brace corners are squarer than circular arcs


def brace_dims(h):
    s = _s(h)
    return dict(w=166 * s ** 0.3, dx1=301 * s ** 0.42, dx2=305 * s ** 0.42, ryt=318 * s ** 0.5, rym=290 * s ** 0.5, off=8 * s ** 0.3)


def brace_top(d, L, y_from):
    """Stroke from the straight stem at y_from up round the corner to the right-hand end."""
    w = d["w"]
    yt = L - 151 / 166 * w / 2
    y1 = yt - d["ryt"]
    segs = []
    if y_from < y1 - 1:
        segs.append(((0, y_from), (0, y1)))
    segs.append(((0, y1), (0, y1 + K * d["ryt"]), (d["dx2"] * (1 - K), yt), (d["dx2"], yt)))
    return curve(segs, w, w * 151 / 166)


def brace_mid(d, y_to):
    """Stroke from the tip at the centre up round the corner to the straight stem at y_to."""
    w = d["w"]
    y2 = d["off"] + d["rym"]
    segs = [((-d["dx1"], d["off"]), (-d["dx1"] * (1 - K), d["off"]), (0, y2 - K * d["rym"]), (0, y2))]
    if y_to > y2 + 1:
        segs.append(((0, y2), (0, y_to)))
    return curve(segs, w)


def brace(h):
    d = brace_dims(h)
    L = h / 2
    ymid = (d["off"] + d["rym"] + L - d["ryt"]) / 2
    up = brace_top(d, L, ymid - 1) | brace_mid(d, ymid + 1)
    return up | up.flipy(0)


# --- angle brackets, bars, slashes ---------------------------------------------
def angle(h):
    s = _s(h)
    w = 152 * s ** 0.3
    wd = 430 * s ** 0.62
    L = h / 2
    ext = 400
    k = (wd - w * 0.6) / L
    pts = [((wd - w * 0.6) + k * ext, L + ext), (0, 0), ((wd - w * 0.6) + k * ext, -L - ext)]
    sh = polyline([(p[0] + w * 0.55, p[1]) for p in pts], w, miter_limit=20)
    return sh & rect(-BIG, -L, BIG, L)


def dangle(h):
    a = angle(h)
    return a | a.t(250 * _s(h) ** 0.4, 0)


def _barw(h):
    return 157 * max(1.0, _s(h)) ** 0.22


def vline(h, ref=None):
    w = _barw(ref or h)
    return rect(0, -h / 2, w, h / 2)


def dvline(h, ref=None):
    w = _barw(ref or h)
    gap = 200 * max(1.0, _s(ref or h)) ** 0.22
    return rect(0, -h / 2, w, h / 2) | rect(w + gap, -h / 2, 2 * w + gap, h / 2)


def tvline(h, ref=None):
    w = _barw(ref or h) * 0.95
    gap = 180 * max(1.0, _s(ref or h)) ** 0.22
    return rect(0, -h / 2, w, h / 2) | rect(w + gap, -h / 2, 2 * w + gap, h / 2) | rect(2 * (w + gap), -h / 2, 3 * w + 2 * gap, h / 2)


def fslash(h):
    s = _s(h)
    w = 160 * s ** 0.3
    dx = 0.272 * h * s ** -0.12
    return poly([(0, -h / 2), (w, -h / 2), (dx + w, h / 2), (dx, h / 2)])


# --- radical -------------------------------------------------------------------
RAD_OVER = RULE // 2   # the nub runs this far past the advance, under the start of the rule


def radical(h, m, nub=30, over=RAD_OVER):
    """Radical of total height h with bottom at y=0; m = lean (dx/dy) of the long stroke.
    Returns (shape, advance).  The top-right nub has the rule thickness and overlaps the rule that the
    engine starts at the advance: outlines that only touch leave a light seam on screen."""
    s = h / 1700
    q = s ** 0.3
    tperp = 190 * s ** 0.2
    tw = tperp * math.sqrt(1 + m * m)
    xb1, xb2 = 513 * q, 673 * q
    xr = xb2 + m * h
    # inner vertex: short stroke's right edge meets long stroke's left edge
    # short: x = 413q - 0.366 (y - 785q);  long: x = xr - tw - m (h - y)
    yv = (413 * q + 0.366 * 785 * q - (xr - tw - m * h)) / (m + 0.366)
    xv = xr - tw - m * (h - yv)
    pts = [(413 * q, 785 * q), (76 * q, 785 * q), (76 * q, 619 * q), (270 * q, 619 * q), (xb1, 0), (xb2, 0),
           (xr - m * RULE, h - RULE), (xr + nub + over, h - RULE), (xr + nub + over, h), (xr - tw, h), (xv, yv)]
    sh = poly(pts)
    lsb = 70
    return sh.t(lsb - 76 * q, 0), xr + nub + lsb - 76 * q


def build(B):
    def lsb_rsb(k):
        return 150 + 14 * k, 100 + 10 * k

    def fence(cp_l, cp_r, maker, base=None, parts=None, sizes=SIZES, name_l=None, name_r=None, lsb=None):
        """Create size variants (and optionally an assembly) for a left fence and its mirrored right fence.
        maker(h) draws the left fence about y=0 with its left edge at x=0."""
        nl = name_l or B.cmap.get(cp_l) or B.uname(cp_l)
        nr = name_r or (B.cmap.get(cp_r) or B.uname(cp_r)) if cp_r else None
        if base == "draw":
            sh = maker(BASE_H)
            b = sh.bounds
            l, r = lsb_rsb(0) if lsb is None else lsb
            adv = round(b[2] - b[0] + l + r)
            yc = (BASE_Y0 + BASE_Y1) / 2
            sh = sh.t(l - b[0], yc)
            B.add(nl, sh, adv, cp_l)
            if cp_r:
                B.add(nr, sh.flipx(adv / 2), adv, cp_r)
        lv, rv = [nl], [nr]
        for k, h in enumerate(sizes, 1):
            sh = maker(h)
            b = sh.bounds
            l, r = lsb_rsb(k) if lsb is None else lsb
            adv = round(b[2] - b[0] + l + r)
            sh = sh.t(l - b[0], A)
            B.add("%s.s%d" % (nl, k), sh, adv)
            lv.append("%s.s%d" % (nl, k))
            if cp_r:
                B.add("%s.s%d" % (nr, k), sh.flipx(adv / 2), adv)
                rv.append("%s.s%d" % (nr, k))
        B.vvar[nl] = lv
        B.extended.update(lv[1:])
        if cp_r:
            B.vvar[nr] = rv
            B.extended.update(rv[1:])
        if parts:
            # parts: list of (suffix, shape, is_extender, start_conn, end_conn), bottom to top
            l, r = lsb_rsb(len(sizes)) if lsb is None else lsb
            allb = [p[1].bounds for p in parts]
            x0 = min(b[0] for b in allb)
            x1 = max(b[2] for b in allb)
            adv = round(x1 - x0 + l + r)
            recl, recr = [], []
            for suffix, sh, ext, sc, ec in parts:
                b = sh.bounds
                sh = sh.t(l - x0, -b[1])
                B.add(nl + suffix, sh, adv)
                recl.append((nl + suffix, ext, sc, ec))
                if cp_r:
                    B.add(nr + suffix, sh.flipx(adv / 2), adv)
                    recr.append((nr + suffix, ext, sc, ec))
            B.vasm[nl] = (recl, 0)
            if cp_r:
                B.vasm[nr] = (recr, 0)
        return nl, nr

    HMAX = SIZES[-1]
    EXT = 500

    # parentheses
    Bu, tm, te = paren_dims(HMAX)
    straight = rect(0, 0, tm, CONN)
    p_top = paren_half(HMAX, True).t(0, CONN) | straight
    p_bot = paren_half(HMAX, False).t(0, -CONN) | straight.t(0, -CONN)
    p_ext = rect(0, 0, tm, EXT)
    fence(0x28, 0x29, paren, parts=[(".bot", p_bot, False, 0, CONN), (".ext", p_ext, True, CONN, CONN), (".top", p_top, False, CONN, 0)])
    for cp, n in ((0x239B, "parenleft.top"), (0x239C, "parenleft.ext"), (0x239D, "parenleft.bot"),
                  (0x239E, "parenright.top"), (0x239F, "parenright.ext"), (0x23A0, "parenright.bot")):
        B.map(cp, n)

    # square brackets, floor, ceiling
    ts, ta, wd = bracket_dims(HMAX)
    PH = 900
    def br_parts(top, bottom):
        t = rect(0, 0, ts, PH) | (rect(0, PH - ta, wd, PH) if top else rect(0, 0, 0, 0))
        b = rect(0, 0, ts, PH) | (rect(0, 0, wd, ta) if bottom else rect(0, 0, 0, 0))
        if not top:
            t = rect(0, 0, ts, PH)
        if not bottom:
            b = rect(0, 0, ts, PH)
        e = rect(0, 0, ts, EXT)
        # keep piece widths identical so they align
        return [(".bot", b | rect(0, 0, 1, 1), False, 0, CONN), (".ext", e, True, CONN, CONN), (".top", t, False, CONN, 0)], wd
    parts, _ = br_parts(True, True)
    fence(0x5B, 0x5D, bracket, parts=parts)
    for cp, n in ((0x23A1, "bracketleft.top"), (0x23A2, "bracketleft.ext"), (0x23A3, "bracketleft.bot"),
                  (0x23A4, "bracketright.top"), (0x23A5, "bracketright.ext"), (0x23A6, "bracketright.bot")):
        B.map(cp, n)
    # ceiling / floor: the unused arm is replaced by an invisible-width-preserving sliver avoided: pad via lsb/rsb
    def onearm(top):
        def mk(h):
            return bracket(h, top=top, bottom=not top)
        return mk
    def arm_parts(top):
        t = rect(0, 0, ts, PH) | (rect(0, PH - ta, wd, PH) if top else rect(0, 0, ts, 1))
        b = rect(0, 0, ts, PH) | (rect(0, 0, wd, ta) if not top else rect(0, 0, ts, 1))
        e = rect(0, 0, ts, EXT)
        return [(".bot", b, False, 0, CONN), (".ext", e, True, CONN, CONN), (".top", t, False, CONN, 0)]
    fence(0x2308, 0x2309, onearm(True), base="draw", parts=arm_parts(True))
    fence(0x230A, 0x230B, onearm(False), base="draw", parts=arm_parts(False))
    # white square brackets
    fence(0x27E6, 0x27E7, dbracket, base="draw")

    # braces
    d = brace_dims(HMAX)
    L = HMAX / 2
    y_top_straight = L - d["ryt"] - 151 / 166 * d["w"] / 2
    y_mid_straight = d["off"] + d["rym"]
    tp = brace_top(d, L, y_top_straight - CONN)          # spans y_top_straight-CONN .. L
    md_half = brace_mid(d, y_mid_straight + CONN)
    md = md_half | md_half.flipy(0)
    ex = rect(-d["w"] / 2, 0, d["w"] / 2, EXT)
    fence(0x7B, 0x7D, brace, parts=[(".bot", tp.flipy(0), False, 0, CONN), (".ext", ex, True, CONN, CONN),
                                    (".mid", md, False, CONN, CONN), (".ext2", ex, True, CONN, CONN), (".top", tp, False, CONN, 0)])
    for cp, n in ((0x23A7, "braceleft.top"), (0x23A8, "braceleft.mid"), (0x23A9, "braceleft.bot"), (0x23AA, "braceleft.ext"),
                  (0x23AB, "braceright.top"), (0x23AC, "braceright.mid"), (0x23AD, "braceright.bot")):
        B.map(cp, n)

    # angle brackets
    fence(0x27E8, 0x27E9, angle, base="draw", sizes=SIZES)
    fence(0x27EA, 0x27EB, dangle, base="draw", sizes=SIZES)
    B.map(0x2329, B.cmap[0x27E8])
    B.map(0x232A, B.cmap[0x27E9])
    B.map(0x3008, B.cmap[0x27E8])
    B.map(0x3009, B.cmap[0x27E9])

    # vertical bars (drawn at parenthesis height: Inter's text bar is taller than its parentheses)
    def bars(cp, maker, name=None):
        ext = maker(EXT * 2, ref=HMAX)          # extender as heavy as the largest variant
        nl, _ = fence(cp, None, maker, base="draw", lsb=(190, 190), name_l=name,
                      parts=[(".ext", ext, True, CONN, CONN)])
        return nl
    bars(0x7C, vline, "bar")
    bars(0x2016, dvline)
    bars(0x2980, tvline)
    B.map(0x23D0, "bar.ext")

    # solidus / reverse solidus as stretchy fences
    def slash_pair(cp, name, mirror):
        mk = (lambda h: fslash(h).flipx(0)) if mirror else fslash
        lv = [name]
        for k, h in enumerate(SIZES, 1):
            sh = mk(h)
            b = sh.bounds
            adv = round(b[2] - b[0] + 100)
            B.add("%s.s%d" % (name, k), sh.t(50 - b[0], A), adv)
            lv.append("%s.s%d" % (name, k))
        B.vvar[name] = lv
        B.extended.update(lv[1:])
    slash_pair(0x2F, "slash", False)
    slash_pair(0x5C, "backslash", True)
    B.vvar["uni2215"] = ["uni2215"] + B.vvar["slash"][1:]
    B.vvar["uni2216"] = ["uni2216"] + B.vvar["backslash"][1:]

    # corners
    cw, cl = 150, 420
    top = BASE_Y1 - 120
    B.add("uni231C", rect(150, top - cl, 150 + cw, top) | rect(150, top - cw, 150 + cl, top), 150 + cl + 60, 0x231C)
    B.add("uni231D", (rect(150, top - cl, 150 + cw, top) | rect(150, top - cw, 150 + cl, top)).flipx((210 + cl) / 2), 150 + cl + 60, 0x231D)
    bot = BASE_Y0 + 120
    B.add("uni231E", rect(150, bot, 150 + cw, bot + cl) | rect(150, bot, 150 + cl, bot + cw), 150 + cl + 60, 0x231E)
    B.add("uni231F", (rect(150, bot, 150 + cw, bot + cl) | rect(150, bot, 150 + cl, bot + cw)).flipx((210 + cl) / 2), 150 + cl + 60, 0x231F)

    # --- radicals ---------------------------------------------------------------
    specs = [(1700, 0.37), (2200, 0.30), (2800, 0.24), (3686, 0.18), (4915, 0.13), (6144, 0.10)]
    names = []
    for k, (h, m) in enumerate(specs):
        sh, adv = radical(h, m)
        y0 = -180 if k == 0 else A - h / 2
        name = "radical" if k == 0 else "radical.s%d" % k
        B.add(name, sh.t(0, y0), adv, 0x221A if k == 0 else None)
        names.append(name)
    B.vvar["radical"] = names
    B.extended.update(names[1:])
    # assembly: hook with an upright stroke, upright extender, top piece with the rule nub
    h_asm = 3000
    shb, advb = radical(h_asm, 0.0, nub=0, over=0)
    s = h_asm / 1700
    tw = 190 * s ** 0.2
    bb = shb.bounds
    xr = bb[2]                      # right edge of the upright stroke
    nub = 150                       # the stroke is upright here: keep the radicand off it
    adv = round(xr + nub)
    bot_piece = shb & rect(-BIG, -BIG, BIG, h_asm - 300)
    ext_piece = rect(xr - tw, 0, xr, EXT)
    top_piece = rect(xr - tw, 0, xr, 700) | rect(xr - tw, 700 - RULE, xr + nub + RAD_OVER, 700)
    B.add("radical.bot", bot_piece, adv)
    B.add("radical.ext", ext_piece, adv)
    B.add("radical.top", top_piece, adv)
    B.vasm["radical"] = ([("radical.bot", False, 0, CONN), ("radical.ext", True, CONN, CONN), ("radical.top", False, CONN, 0)], 0)
    B.map(0x23B7, "radical.bot")
    # cube / fourth root
    med = B.src("sb")
    rad = B.glyph("radical")
    for cp, digit in ((0x221B, "three"), (0x221C, "four")):
        dsh = med.shape(digit).scale(0.42)
        db = dsh.bounds
        B.add(B.uname(cp), rad.shape | dsh.t(110 - db[0], 1000 - db[1]), rad.width, cp)
