"""Double-struck (blackboard bold) alphabet built from Inter Regular's own outlines.

Every glyph is Inter's letter with one main stroke doubled: two regular-weight lines
separated by an open gap and closed only at their ends.  The second line is placed inside
the letter wherever there is room, so the double-struck letters keep Inter's proportions
and advance widths; only letters that are little more than a stem (I, i, j, l, f, t, r, 1)
grow by the width of the extra line.

Constructions:

* ``stem_in``    - second line inside a straight stem; whatever joined the stem now stops
                   at the inner line (B D E F H K L P R, b d h k n p q ...);
* ``inner_diag`` - parallel copy of a diagonal placed inside the letter (A V W v w y);
* ``bar``        - round letters get a straight line inside the bowl whose ends are buried
                   in the arcs it joins (C G O Q, c e o, 0 3 6 9 ...);
* N, Z, X, Y, M, 7 are redrawn with a doubled diagonal inside Inter's width.
"""
import math

from .alphabets import tgt
from .core import CAP, SLANT, XH
from .geom import BIG, Shape, dot, poly, rect, union

GAP = 150          # white space between the two lines (measured across the stroke)
STEM_UC = 190      # Inter Regular capital stem
STEM_LC = 180      # lowercase stem
HBAR = 168         # Inter's horizontal strokes
FAR = 3000


# --------------------------------------------------------------------------- helpers
def vline(x):
    return ((x, 0.0), (x, 1000.0))


def ln(p, q):
    """Line through two points, stored bottom-to-top."""
    return (p, q) if p[1] < q[1] else (q, p)


def x_at(line, y):
    (x0, y0), (x1, y1) = line
    return x0 + (x1 - x0) * (y - y0) / (y1 - y0)


def shifted(line, d):
    (x0, y0), (x1, y1) = line
    return ((x0 + d, y0), (x1 + d, y1))


def left_of(line):
    return poly([(x_at(line, -FAR), -FAR), (x_at(line, FAR), FAR), (-BIG, FAR), (-BIG, -FAR)])


def right_of(line):
    return poly([(x_at(line, -FAR), -FAR), (BIG, -FAR), (BIG, FAR), (x_at(line, FAR), FAR)])


def between(l1, l2):
    return poly([(x_at(l1, -FAR), -FAR), (x_at(l2, -FAR), -FAR), (x_at(l2, FAR), FAR), (x_at(l1, FAR), FAR)])


def slope(line):
    (x0, y0), (x1, y1) = line
    return (x1 - x0) / (y1 - y0)


def hgap(line, gap=GAP):
    """Horizontal offset that leaves a perpendicular gap of `gap` beside a line of this slope."""
    m = slope(line)
    return gap * math.sqrt(1 + m * m)


def yspans(G, x):
    """Vertical extents of the glyph along the line x (bottom to top)."""
    cut = G & rect(x - 0.5, -BIG, x + 0.5, BIG)
    spans = sorted((c.bounds[1], c.bounds[3]) for c in cut.path.contours)
    out = []
    for a, b in spans:
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def xspans(G, y):
    cut = G & rect(-BIG, y - 0.5, BIG, y + 0.5)
    spans = sorted((c.bounds[0], c.bounds[2]) for c in cut.path.contours)
    out = []
    for a, b in spans:
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def double(G, e1, e2, bands=(), gap=GAP, clip=None, d=None, keep=None):
    """Double the straight stroke bounded by lines e1 (left edge) and e2 (right edge).

    Everything to the right of the stroke moves right by d; a second copy of the stroke is
    laid at the new position; `bands` are (y0, y1) ranges where the two lines are joined.
    Returns (shape, d).
    """
    b = G.bounds
    ymid = (b[1] + b[3]) / 2
    hw = x_at(e2, ymid) - x_at(e1, ymid)
    if d is None:
        d = hw + hgap(e1, gap)
    clip = clip or (b[0], b[1], b[2], b[3])
    P = between(e1, e2) & rect(*clip)
    left = G & left_of(e2)
    rpart = G & right_of(e2)
    out = left | P | (P | rpart).t(d)
    for (y0, y1) in bands:
        out = out | (between(e1, shifted(e2, d)) & rect(clip[0], y0, clip[2] + d, y1))
    return out, d


def widen(G, xs, d):
    """Open the glyph at the vertical line xs (chosen at top/bottom extremes) by d."""
    left = G & rect(-BIG, -BIG, xs, BIG)
    right = (G & rect(xs, -BIG, BIG, BIG)).t(d)
    out = left | right
    for (y0, y1) in yspans(G, xs):
        out = out | rect(xs - 1, y0, xs + d + 1, y1)
    return out


def bar(G, x0, w, lo=0, hi=-1, y_lo=None, y_hi=None):
    """Vertical line x0..x0+w whose ends are buried in the strokes it meets.

    lo / hi pick which of the glyph's strokes (counted bottom-to-top along the line) the bar
    joins; y_lo / y_hi give an explicit end instead.
    """
    pts = {}
    for x in (x0, x0 + w):
        sp = yspans(G, x)
        a = y_lo if y_lo is not None else (sp[lo][0] + sp[lo][1]) / 2
        c = y_hi if y_hi is not None else (sp[hi][0] + sp[hi][1]) / 2
        pts[x] = (a, c)
    return poly([(x0, pts[x0][0]), (x0 + w, pts[x0 + w][0]), (x0 + w, pts[x0 + w][1]), (x0, pts[x0][1])])


def extreme_x(G, top=True, frac=None):
    """x of the highest (or lowest) point of the outline."""
    b = G.bounds
    y = b[3] if top else b[1]
    band = G & (rect(-BIG, y - 3, BIG, y + 1) if top else rect(-BIG, y - 1, BIG, y + 3))
    bb = band.bounds
    return (bb[0] + bb[2]) / 2


def left_stroke(G, y, limit=600):
    """(x0, x1) of the left-most stroke at height y."""
    return xspans(G, y)[0]




def solve_slope(run, perp, height):
    """dx/dy of parallel lines of total perpendicular thickness `perp` that cover the
    horizontal distance `run` while crossing `height`."""
    m = run / height
    for _ in range(60):
        m = (run - perp * math.sqrt(1 + m * m)) / height
    return m


def stem_in(G, xl, s, bot, top, grow=0.0, h=HBAR, gap=GAP, ht=None):
    """Double the straight stem xl..xl+s (bot..top) with a second line inside the letter.

    Everything right of the stem moves right by `grow`; it is removed from the gap between
    the two lines, so arms and bowls start at the inner line.  Short bars close both ends.
    """
    d = s + gap
    ht = h if ht is None else ht
    keep = (G & rect(-BIG, -BIG, xl, BIG)) | rect(xl, bot, xl + s, top)
    rest = (G & rect(xl + s, -BIG, BIG, BIG)).t(grow)
    rest = rest - rect(xl + s, bot + h, xl + d, top - ht)
    out = keep | rest | rect(xl + d, bot, xl + d + s, top)
    return out | rect(xl, bot, xl + d + s, bot + h) | rect(xl, top - ht, xl + d + s, top)


def y_cross(l1, l2):
    """Height at which two lines meet."""
    m1, m2 = slope(l1), slope(l2)
    return (l2[0][0] - m2 * l2[0][1] - l1[0][0] + m1 * l1[0][1]) / (m1 - m2)


def inner_diag(G, e_out, e_in, clip, gap=GAP, bands=(), clear=(), stop=None, down=True):
    """Lay a copy of the diagonal stroke between e_out and e_in beside it, inside the letter.

    clip   - region the new line must stay in (the letter's own silhouette);
    bands  - (y0, y1) ranges where the two lines are joined;
    clear  - (y0, y1) ranges where anything crossing the gap (a crossbar) is removed;
    stop   - straight inner edge of the stroke the pair runs into: the gap ends squarely on it
             (Inter's curved ink trap would leave a hooked sliver), `down` tells which way.
    """
    b = G.bounds
    ymid = (b[1] + b[3]) / 2
    hw = x_at(e_in, ymid) - x_at(e_out, ymid)
    d = hw + hgap(e_out, gap)
    out = G
    for (y0, y1) in clear:
        out = out - (between(e_in, shifted(e_out, d)) & rect(-BIG, y0, BIG, y1))
    out = out | (between(e_out, e_in).t(d) & clip)
    for (y0, y1) in bands:
        out = out | (between(e_out, shifted(e_in, d)) & rect(-BIG, y0, BIG, y1) & clip)
    if stop is not None:
        out = out | (between(e_in, shifted(e_out, d)) & right_of(stop) & clip) | (between(e_out, e_in) & clip)
        yi = y_cross(e_in, stop)
        half = rect(-BIG, -BIG, BIG, yi) if down else rect(-BIG, yi, BIG, BIG)
        out = out | (right_of(e_out) & clip & half)
    return out


def pair(x0, top, bot, m, sp, gap):
    """Two parallel diagonal lines; x0 is the left edge at `top`, m = dx per unit of descent.

    Returns (line1, line2, hull, gapzone, footprint) where footprint is the horizontal width
    of the pair."""
    k = math.sqrt(1 + m * m)
    hw, gh = sp * k, gap * k
    run = m * (top - bot)

    def band(a, b):
        return poly([(x0 + a, top), (x0 + b, top), (x0 + b + run, bot), (x0 + a + run, bot)])

    return band(0, hw), band(hw + gh, 2 * hw + gh), band(0, 2 * hw + gh), band(hw, hw + gh), 2 * hw + gh


# --------------------------------------------------------------------------- the alphabet
def build(B):
    R = B.src("r")

    def src(name):
        return R.shape(name), R.width(name)

    def put(cp, shape, width):
        B.add(B.uname(cp), shape, width, cp)

    caps = {}
    S = STEM_UC
    D = S + GAP

    # ---- capitals with a left stem: second line inside
    for ch, grow in (("B", 90), ("D", 0), ("E", 0), ("F", 0), ("H", 0), ("K", 0), ("L", 0), ("P", 90), ("R", 90)):
        G, w = src(ch)
        caps[ch] = (stem_in(G, 180, S, 0, CAP, grow=grow), w + grow)

    # ---- I: the pair with short serifs
    serif = 70
    x0 = 110 + serif
    sh = rect(x0, 0, x0 + S, CAP) | rect(x0 + D, 0, x0 + D + S, CAP)
    for y in (0, CAP - HBAR):
        sh = sh | rect(x0 - serif, y, x0 + D + S + serif, y + HBAR)
    caps["I"] = (sh, 2 * x0 + D + S)

    # ---- T: doubled stem under Inter's bar
    G, w = src("T")
    cx = (G.bounds[0] + G.bounds[2]) / 2
    a = cx - GAP / 2 - S
    sh = (G & rect(-BIG, CAP - HBAR, BIG, BIG)) | rect(a, 0, a + S, CAP) | rect(a + D, 0, a + D + S, CAP)
    caps["T"] = (sh | rect(a, 0, a + D + S, HBAR), w)

    # ---- Y: the stem is split and each line bends into one arm
    G, w = src("Y")
    cx = 695
    a = cx - GAP / 2 - S                      # left line of the stem
    m = (a - 52) / (CAP - 610)
    hw = S * math.sqrt(1 + m * m)
    yi = CAP - (a + S - (52 + hw)) / m
    left = poly([(a, 0), (a + S, 0), (a + S, yi), (52 + hw, CAP), (52, CAP), (a, 610)])
    sh = left | left.flipx(cx) | rect(a, 0, a + D + S, HBAR)
    caps["Y"] = (sh, w)

    # ---- N: both stems, doubled diagonal between them
    G, w = src("N")
    sp = 190
    m = solve_slope(1363 - 180, 2 * sp + GAP, CAP)
    l1, l2, hull, gz, fp = pair(180, CAP, 0, m, sp, GAP)
    sh = rect(180, 0, 371, CAP) | rect(1173, 0, 1363, CAP) | l1 | l2
    sh = sh | (hull & rect(-BIG, CAP - HBAR, BIG, CAP)) | (hull & rect(-BIG, 0, BIG, HBAR))
    caps["N"] = (sh, w)

    # ---- Z: Inter's bars, doubled diagonal (drawn bottom-left to top-right)
    def zed(name, top, h, sp, xa, xb, tw, bw):
        G, w = src(name)
        m = solve_slope(xb - xa, 2 * sp + GAP, top)
        l1, l2, hull, gz, fp = pair(xb - m * top, top, 0, -m, sp, GAP)
        # pair() with negative slope: x0 is the left edge at the top
        l1, l2, hull, gz, fp = pair(xb - fp, top, 0, -m, sp, GAP)
        bars = rect(xb - tw, top - h, xb, top) | rect(xa, 0, xa + bw, h)
        return bars | l1 | l2, w

    caps["Z"] = zed("Z", CAP, HBAR, 176, 130, 1158, 1036, 1036)

    # ---- X: falling stroke doubled, rising stroke stops at the pair
    def ex(name, top, h, sp, xa, xb, rise):
        G, w = src(name)
        m = solve_slope(xb - xa, 2 * sp + GAP, top)
        l1, l2, hull, gz, fp = pair(xa, top, 0, m, sp, GAP)
        r = poly(rise) - gz
        sh = l1 | l2 | r | (hull & rect(-BIG, top - h, BIG, top)) | (hull & rect(-BIG, 0, BIG, h))
        return sh, w

    caps["X"] = ex("X", CAP, HBAR, 182, 90, 1340, [(57, 0), (273, 0), (1312, CAP), (1097, CAP)])

    # ---- A, V, W: second line inside, beside the first stroke
    G, w = src("A")
    clip = left_of(ln((1361, 0), (813, CAP))) & rect(-BIG, 0, BIG, CAP)
    caps["A"] = (inner_diag(G, ln((52, 0), (593, CAP)), ln((254, 0), (398, 416)), clip,
                            bands=[(0, HBAR)], clear=[(416, 582)],
                            stop=ln((953, 582), (845, 884)), down=False), w)
    G, w = src("V")
    clip = left_of(ln((1361, CAP), (819, 0))) & rect(-BIG, 0, BIG, CAP)
    caps["V"] = (inner_diag(G, ln((52, CAP), (600, 0)), ln((252, CAP), (567, 606)), clip,
                            bands=[(CAP - HBAR, CAP)], stop=ln((1159, CAP), (852, 606))), w)
    G, w = src("W")
    clip = left_of(ln((680, 0), (935, 944))) & rect(-BIG, 0, BIG, CAP)
    caps["W"] = (inner_diag(G, ln((52, CAP), (458, 0)), ln((246, CAP), (482, 576)), clip,
                            bands=[(CAP - HBAR, CAP)], stop=ln((901, CAP), (660, 576))), w)

    # ---- M: doubled left stem; the diagonals are redrawn between the inner line and the right stem
    G, w = src("M")
    grow = 150
    a, b = 180 + D + S, 1483 + grow
    c = (a + b) / 2
    spd, flat, sh0 = 181, 165, 89
    m = solve_slope(c - a - sh0 - flat / 2, -spd, CAP)   # edges 181 apart, see below
    yn = CAP - (c - a - sh0) / m
    yl = (c - flat / 2 - a) / m
    vee = poly([(a - 1, CAP), (a + sh0, CAP), (c, yn), (b - sh0, CAP), (b + 1, CAP), (b + 1, yl),
                (c + flat / 2, 0), (c - flat / 2, 0), (a - 1, yl)])
    sh = rect(180, 0, 180 + S, CAP) | rect(180 + D, 0, a, CAP) | rect(b, 0, b + 187, CAP) | vee
    sh = sh | rect(180, 0, a, HBAR) | rect(180, CAP - HBAR, a, CAP)
    caps["M"] = (sh, w + grow)

    # ---- round capitals: a straight line inside the left of the bowl
    def round_left(G, y, s=S, gap=GAP, lo=0, hi=-1):
        x0 = xspans(G, y)[0][1] + gap
        return G | bar(G, x0, s, lo, hi)

    for ch in "CGO":
        G, w = src(ch)
        caps[ch] = (round_left(G, 745), w)
    G, w = src("Q")
    O, _ = src("O")
    tail = (G - O) & rect(-BIG, -BIG, BIG, 380)       # keep the tail clear of the inner line
    caps["Q"] = (round_left(O, 745) | tail, w)

    # ---- U, J: line beside the stem, joined at the top
    G, w = src("U")
    caps["U"] = (G | bar(G, 180 + D, S, lo=0, y_hi=CAP) | rect(180, CAP - HBAR, 180 + D + S, CAP), w)
    G, w = src("J")
    x1 = 799 - GAP
    caps["J"] = (G | bar(G, x1 - S, S, lo=0, y_hi=CAP) | rect(x1 - S, CAP - HBAR, 989, CAP), w)

    # ---- S: one line in each bowl
    def ess(name, sx, s, gap, y_up, y_lo):
        G, w = src(name)
        b = G.bounds
        cx = (b[0] + b[2]) / 2
        G = G.scale(sx, 1, origin=(cx, 0))
        xu = xspans(G, y_up)[0][1] + gap
        xl = xspans(G, y_lo)[-1][0] - gap - s
        sh = G | bar(G, xu, s, lo=-2, hi=-1) | bar(G, xl, s, lo=0, hi=1)
        return sh, w + (sx - 1) * (b[2] - b[0])

    caps["S"] = ess("S", 1.10, 165, 95, 1100, 400)

    for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        if ch in caps:
            put(tgt(0x1D538 + i), *caps[ch])

    # ======================================================================= digits
    SD = 186
    GAP2 = 130
    dig = {}
    G, w = src("zero")
    dig[0] = (round_left(G, 745, s=SD), w)

    # 1: second line under the flag
    G, w = src("one")
    x1 = 466 - GAP
    dig[1] = (G | bar(G, x1 - SD, SD, y_lo=0, hi=-1) | rect(x1 - SD, 0, 653, HBAR), w)

    # 2: the bowl's right stroke runs straight down into a second diagonal beside the neck
    G, w = src("two")
    eR = ln((416, 179), (742, 526))
    k = math.sqrt(1 + slope(eR) ** 2)
    gh, hw = GAP2 * k, 172 * k
    xr, xi, ytop = 1078, 898, 1094
    eL2, eR2 = shifted(eR, gh), shifted(eR, gh + hw)
    ybend = 179 + (xi - x_at(eL2, 179)) / slope(eR)
    outer = (between(eL2, eR2) & rect(-BIG, 0, xr, ytop)) | rect(xi, ybend, xr, ytop)
    dig[2] = (G | outer, w)

    G, w = src("three")
    x1 = xspans(G, 900)[-1][0] - GAP
    dig[3] = (G | bar(G, x1 - SD, SD, lo=0, hi=-1), w)

    # 4: second line left of the stem, the crossbar stops at it
    G, w = src("four")
    x1 = 821 - GAP
    sh = (G - rect(x1, 302, 821, 471)) | bar(G, x1 - 182, 182, y_lo=0, hi=-1) | rect(x1 - 182, 0, 1003, HBAR)
    dig[4] = (sh, w)

    # 5: the short upright stroke is doubled
    G, w = src("five")
    e_out, e_in = ln((151, 752), (239, CAP)), ln((348, 888), (399, 1323))
    sh = G | (between(e_out, e_in).t(180 + GAP) & rect(-BIG, 890, BIG, 1400))
    dig[5] = (sh, w)

    G, w = src("six")
    x0 = xspans(G, 560)[0][1] + GAP
    dig[6] = (G | bar(G, x0, SD, lo=0, hi=1), w)

    # 7: Inter's bar, doubled diagonal
    G, w = src("seven")
    xa, xb, yb = 130, 1061, 1323
    m = solve_slope(xb - xa, 2 * 178 + GAP, yb)
    fp = (2 * 178 + GAP) * math.sqrt(1 + m * m)
    l1, l2, hull, gz, fp = pair(xb - fp, yb, 0, -m, 178, GAP)
    dig[7] = ((G & rect(-BIG, yb, BIG, BIG)) | l1 | l2 | (hull & rect(-BIG, 0, BIG, HBAR)), w)

    # 8: one line through both bowls
    G, w = src("eight")
    b = G.bounds
    cx = (b[0] + b[2]) / 2
    sx, s8 = 1.08, 172
    G = G.scale(sx, 1, origin=(cx, 0))
    dig[8] = (G | bar(G, cx - s8 / 2, s8, lo=0, hi=-1), w + (sx - 1) * (b[2] - b[0]))

    G, w = src("nine")
    x1 = xspans(G, 930)[-1][0] - GAP
    dig[9] = (G | bar(G, x1 - SD, SD, lo=-2, hi=-1), w)

    for i in range(10):
        put(0x1D7D8 + i, *dig[i])

    # ======================================================================= lowercase
    s = STEM_LC
    d = s + GAP
    HL = 160
    low = {}

    for ch, grow, top in (("b", 60, CAP), ("h", 100, CAP), ("k", 72, CAP), ("n", 100, XH), ("m", 180, XH),
                          ("r", 250, XH), ("p", 60, XH)):
        G, w = src(ch)
        bot = min(0, G.bounds[1]) if ch == "p" else 0
        low[ch] = (stem_in(G, 158, s, bot, top, grow=grow, h=HL), w + grow)
    for ch, grow, top in (("d", 60, CAP), ("q", 60, XH)):
        G, w = src(ch)
        Gf = G.flipx(w / 2)
        bot = min(0, G.bounds[1]) if ch == "q" else 0
        low[ch] = (stem_in(Gf, Gf.bounds[0], s, bot, top, grow=grow, h=HL).flipx((w + grow) / 2), w + grow)

    # l, i: the bare pair
    low["l"] = (stem_in(rect(158, 0, 158 + s, CAP), 158, s, 0, CAP, h=HL), 496 + d)
    G, w = src("i")
    dotg = G & rect(-BIG, 1200, BIG, BIG)
    low["i"] = (stem_in(rect(158, 0, 158 + s, XH), 158, s, 0, XH, h=HL) | dotg.t(d / 2), w + d)

    # j: second line on the hook side
    G, w = src("j")
    body = G & rect(-BIG, -BIG, BIG, 1200)
    dotg = G & rect(-BIG, 1200, BIG, BIG)
    xo = 157 - d
    sh = body | rect(xo - 70, -418, 10, -252) | rect(xo, -418, xo + s, XH) | rect(xo, XH - HL, 338, XH)
    sh = sh | dotg.t(-d / 2)
    low["j"] = (sh.t(d), w + d)

    # f, t: the second line stands under / on the lengthened hook
    G, w = src("f")
    hook = widen(G & rect(-BIG, 1200, BIG, BIG), 558, 130)
    G2 = (G & rect(-BIG, -BIG, BIG, 1200)) | hook
    xi = 420 + GAP
    sh = (G2 - rect(420, 963, BIG, 1119)) | bar(G2, xi, s, y_lo=0, hi=-1) | rect(240, 0, xi + s, HL)
    sh = sh | rect(xi + s - 1, 964, xi + s + 200, 1118)
    low["f"] = (sh, w + d)
    G, w = src("t")
    hook = widen(G & rect(-BIG, -BIG, BIG, 400), 495, 130)
    G2 = (G & rect(-BIG, 400, BIG, BIG)) | hook
    xi = 368 + GAP
    sh = (G2 - rect(368, 963, BIG, 1119)) | bar(G2, xi, s, lo=0, y_hi=1384) | rect(188, 1384 - HL, xi + s, 1384)
    sh = sh | rect(xi + s - 1, 964, xi + s + 200, 1118)
    low["t"] = (sh, w + d)

    # u: line beside the left stem
    G, w = src("u")
    grow = 100
    G2 = widen(G, extreme_x(G, top=False), grow)
    low["u"] = (G2 | bar(G2, 158 + d, s, lo=0, y_hi=XH) | rect(158, XH - HL, 158 + d + s, XH), w + grow)

    # a, g: line inside the bowl beside the right stem
    G, w = src("a")
    grow = 140
    G = widen(G, 490, grow)
    xs = 812 + grow
    x1 = xs - GAP
    sh = (G - rect(x1, HL, xs, 760)) | bar(G, x1 - s, s, y_lo=0, hi=-1) | rect(x1 - s, 0, xs + s, HL)
    low["a"] = (sh, w + grow)
    G, w = src("g")
    x1 = 918 - GAP
    sp = yspans(G, (x1 + 918) / 2)
    yc = (sp[0][1] + sp[1][0]) / 2
    sh = (G - rect(x1, yc, 923, XH - HL)) - rect(x1, XH, BIG, BIG)
    sh = sh | bar(G, x1 - s, s, lo=0, y_hi=XH) | rect(x1 - s, XH - HL, 1098, XH)
    low["g"] = (sh, w)

    # c, e, o
    for ch in "co":
        G, w = src(ch)
        low[ch] = (round_left(G, 560, s=s), w)
    G, w = src("e")
    xa, xb = xspans(G, 484)[0][1], xspans(G, 664)[0][1]
    x0 = min(xa, xb) - 2 + GAP
    clear = poly([(xa, 484), (x0 + 1, 484), (x0 + 1, 664), (xb, 664)])
    low["e"] = ((G - clear) | bar(G, x0, s, lo=0, hi=-1), w)

    low["s"] = ess("s", 1.10, 150, 85, 830, 290)

    # v, w, y: second line inside, beside the first stroke
    G, w = src("v")
    clip = left_of(ln((1097, XH), (670, 0))) & rect(-BIG, 0, BIG, XH)
    low["v"] = (inner_diag(G, ln((54, XH), (481, 0)), ln((251, XH), (489, 455)), clip, bands=[(XH - HL, XH)],
                            stop=ln((900, XH), (662, 455))), w)
    G, w = src("w")
    clip = left_of(ln((588, 0), (733, 506))) & rect(-BIG, 0, BIG, XH)
    low["w"] = (inner_diag(G, ln((70, XH), (409, 0)), ln((261, XH), (397, 630)), clip, bands=[(XH - HL, XH)],
                            stop=ln((744, XH), (610, 630))), w)
    G, w = src("y")
    clip = left_of(ln((1097, XH), (606, -167))) & rect(-BIG, 0, BIG, XH)
    low["y"] = (inner_diag(G, ln((54, XH), (481, -6)), ln((251, XH), (489, 455)), clip, bands=[(XH - HL, XH)],
                            stop=ln((901, XH), (661, 455))), w)

    low["x"] = ex("x", XH, HL, 174, 88, 1053, [(65, 0), (273, 0), (1035, XH), (829, XH)])
    low["z"] = zed("z", XH, 167, 170, 126, 985, 839, 879)

    for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
        if ch in low:
            put(0x1D552 + i, *low[ch])

    # ======================================================================= Greek and operators
    G, w = src("pi")
    put(0x213C, stem_in(G, 222, s, 0, XH, grow=150, h=HL, ht=153), w + 150)
    G, w = src("gamma")
    clip = left_of(ln((1097, XH), (665, -12))) & rect(-BIG, 0, BIG, XH)
    put(0x213D, inner_diag(G, ln((54, XH), (485, -12)), ln((251, XH), (489, 455)), clip, bands=[(XH - HL, XH)],
                         stop=ln((900, XH), (662, 455))), w)
    G, w = src("Gamma")
    put(0x213E, stem_in(G, 180, S, 0, CAP), w)
    G, w = src("Pi")
    put(0x213F, stem_in(G, 180, S, 0, CAP), w)

    # summation: the upper diagonal is doubled, both lines land on the lower diagonal
    G, w = src("Sigma")
    sp, xt, yt0, yt1, ya = 172, 990, 734, 801, 1343
    m2 = 1.0
    for _ in range(60):
        m2 = (xt - 134 - sp * math.sqrt(1 + m2 * m2)) / (yt0 - 147)
    l1 = ln((134, 147), (134 + m2 * 1000, 1147))
    l2 = ln((xt - m2 * (yt0 - 147), 147), (xt, yt0))
    lower = between(l1, l2) & rect(134, 0, xt, yt1)
    mu = solve_slope(xt - 168, 2 * sp + GAP, ya - yt1)
    k = math.sqrt(1 + mu * mu)
    fp = (2 * sp + GAP) * k
    la, lb, hull, gz, fp = pair(xt - fp - mu * (1400 - yt1), 1400, 0, mu, sp, GAP)
    sh = rect(168, 1323, 1267, CAP) | rect(134, 0, 1277, 167) | lower
    sh = sh | ((la | lb) & left_of(l2) & rect(168, 0, xt, 1400))
    put(0x2140, sh, w)

    # ======================================================================= slanted (differential) forms
    slanted = getattr(B, "slanted", None)
    for cp, (sh, w) in ((0x2145, caps["D"]), (0x2146, low["d"]), (0x2147, low["e"]), (0x2148, low["i"]),
                        (0x2149, low["j"])):
        put(cp, sh.skew(SLANT), w)
        if slanted is not None:
            slanted.add(B.uname(cp))
