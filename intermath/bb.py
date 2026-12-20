"""Double-struck (blackboard bold) alphabet built from Inter Regular's own outlines.

Every glyph is Inter's letter with one main stroke doubled.  Where that stroke is straight
(stems and diagonals) it becomes two thin lines with an open gap between them, joined by
short thin bars at the ends; every other stroke keeps Inter Regular's weight.  Where the
doubled stroke is a curve (bowls, hooks) Inter's stroke is kept and one thin straight line
is added inside it, its ends buried in the arcs it joins.  The second line always sits
inside the letter, so the double-struck letters keep Inter's proportions and advance
widths; only letters that are little more than a stem (I, i, j, l, f, t, r) grow.

Constructions:

* ``stem_in``    - a straight stem becomes two thin lines; whatever joined the stem now
                   starts at the inner line (B D E F H K L P R, b d h k n p q ...);
* ``inner_diag`` - the same for a diagonal first stroke (A V W, v w y);
* ``bar``        - one thin line inside a bowl (C G O Q, c e o, 0 3 6 9 ...);
* N, Z, X, Y, M, 7 and the summation are redrawn with a doubled diagonal inside Inter's width.
"""
import math

from .alphabets import tgt
from .core import CAP, SLANT, XH
from .geom import BIG, poly, rect

THIN = 125         # each line of a doubled straight stroke
GAPT = 190         # white between two thin lines
BAR = 120          # thin line added inside a bowl
GAPB = 180         # white between that line and Inter's stroke
HT = 125           # bars that close the ends of a pair
GAP = GAPT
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


def solve_slope(run, perp, height):
    """dx/dy of parallel lines of total perpendicular thickness `perp` that cover the
    horizontal distance `run` while crossing `height`."""
    m = run / height
    for _ in range(60):
        m = (run - perp * math.sqrt(1 + m * m)) / height
    return m



def stem_in(G, xl, s, bot, top, grow=0.0, hb=HT, ht=HT, t=THIN, gap=GAPT):
    """Turn the straight stem xl..xl+s (bot..top) into two thin lines.

    The outer line keeps the stem's outer edge, the second one stands inside the letter.
    Everything that was right of the stem moves by `grow` and is removed from the gap, so
    arms and bowls start at the inner line.  hb / ht are the heights of the bars closing
    the bottom and top (Inter's own bar thickness where the letter has an arm there).
    """
    x2 = xl + t + gap
    x3 = x2 + t
    keep = (G & rect(-BIG, -BIG, xl, BIG)) | rect(xl, bot, xl + t, top)
    rest = (G & rect(xl + s, -BIG, BIG, BIG)).t(grow)
    rest = rest - rect(xl + t, bot + hb, x2, top - ht)
    out = keep | rest | rect(x2, bot, x3, top)
    return out | rect(xl, bot, x3, bot + hb) | rect(xl, top - ht, x3, top)


def inner_diag(G, e_out, clip, stop, bands=(), t=THIN, gap=GAPT):
    """Turn the diagonal first stroke (outer edge e_out) into two thin parallel lines.

    clip  - the letter's silhouette on the far side (the new line must stay inside it);
    stop  - straight inner edge of the stroke the pair runs into: the gap ends squarely on
            it and everything beyond it is solid (this also drops Inter's curved ink trap,
            which would leave a hooked sliver at the end of the gap);
    bands - (y0, y1) ranges where the two lines are joined.
    """
    k = math.sqrt(1 + slope(e_out) ** 2)
    th, gh = t * k, gap * k
    l2, l3, l4 = shifted(e_out, th), shifted(e_out, th + gh), shifted(e_out, 2 * th + gh)
    out = G - (between(l2, l3) & clip)
    out = out | (between(l3, l4) & clip) | (right_of(stop) & right_of(e_out) & clip)
    for (y0, y1) in bands:
        out = out | (between(e_out, l4) & rect(-BIG, y0, BIG, y1) & clip)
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

    T, PW = THIN, 2 * THIN + GAPT          # line, width of a pair
    S = STEM_UC
    caps = {}

    # ---- capitals with a left stem.  (grow, bottom bar, top bar)
    for ch, grow, hb, ht in (("B", 0, HBAR, HBAR), ("D", 0, HBAR, HBAR), ("E", 0, HBAR, HBAR), ("F", 0, HT, HBAR),
                             ("H", 0, HT, HT), ("K", -90, HT, HT), ("L", 0, HBAR, HT), ("P", 0, HT, HBAR),
                             ("R", 0, HT, HBAR)):
        G, w = src(ch)
        caps[ch] = (stem_in(G, 180, S, 0, CAP, grow=grow, hb=hb, ht=ht), w + grow)

    # ---- I: the pair with short serifs
    serif = 70
    x0 = 110 + serif
    sh = rect(x0, 0, x0 + T, CAP) | rect(x0 + T + GAPT, 0, x0 + PW, CAP)
    for y in (0, CAP - HT):
        sh = sh | rect(x0 - serif, y, x0 + PW + serif, y + HT)
    caps["I"] = (sh, 2 * x0 + PW)

    # ---- T: doubled stem under Inter's bar
    G, w = src("T")
    cx = (G.bounds[0] + G.bounds[2]) / 2
    a = cx - PW / 2
    sh = (G & rect(-BIG, CAP - HBAR, BIG, BIG)) | rect(a, 0, a + T, CAP) | rect(a + T + GAPT, 0, a + PW, CAP)
    caps["T"] = (sh | rect(a, 0, a + PW, HT), w)

    # ---- Y: the stem is split and each thin line bends into one arm
    G, w = src("Y")
    cx = 695
    a = cx - PW / 2
    m = (a - 52) / (CAP - 610)
    hw = S * math.sqrt(1 + m * m)
    yi = CAP - (a + T - (52 + hw)) / m
    left = poly([(a, 0), (a + T, 0), (a + T, yi), (52 + hw, CAP), (52, CAP), (a, 610)])
    caps["Y"] = (left | left.flipx(cx) | rect(a, 0, a + PW, HT), w)

    # ---- N: both stems, doubled diagonal between them
    G, w = src("N")
    m = solve_slope(1363 - 180, PW, CAP)
    l1, l2, hull, gz, fp = pair(180, CAP, 0, m, T, GAPT)
    sh = rect(180, 0, 371, CAP) | rect(1173, 0, 1363, CAP) | l1 | l2
    sh = sh | (hull & rect(-BIG, CAP - HT, BIG, CAP)) | (hull & rect(-BIG, 0, BIG, HT))
    caps["N"] = (sh, w)

    # ---- Z: Inter's bars, doubled diagonal
    def zed(name, top, h, xa, xb, tw, bw):
        G, w = src(name)
        # the pair runs from the end of one bar to the end of the other, measured where it leaves
        # the bars (not at the very top and bottom, which would let the bar ends stick out)
        m = solve_slope(xb - xa, PW, top - 2 * h)
        fp = PW * math.sqrt(1 + m * m)
        l1, l2, hull, gz, fp = pair(xb - fp + m * h, top, 0, -m, T, GAPT)
        diag = (l1 | l2) & rect(xa, 0, xb, top)
        return rect(xb - tw, top - h, xb, top) | rect(xa, 0, xa + bw, h) | diag, w

    caps["Z"] = zed("Z", CAP, HBAR, 130, 1158, 1036, 1036)

    # ---- X: falling stroke doubled, rising stroke stops at the pair
    def ex(name, top, xa, xb, rise):
        G, w = src(name)
        m = solve_slope(xb - xa, PW, top)
        l1, l2, hull, gz, fp = pair(xa, top, 0, m, T, GAPT)
        sh = l1 | l2 | (poly(rise) - gz)
        return sh | (hull & rect(-BIG, top - HT, BIG, top)) | (hull & rect(-BIG, 0, BIG, HT)), w

    caps["X"] = ex("X", CAP, 90, 1340, [(57, 0), (273, 0), (1312, CAP), (1097, CAP)])

    # ---- A, V, W: the first stroke becomes two lines
    G, w = src("A")
    clip = left_of(ln((1361, 0), (813, CAP))) & rect(-BIG, 0, BIG, CAP)
    caps["A"] = (inner_diag(G, ln((52, 0), (593, CAP)), clip, ln((953, 582), (845, 884)), bands=[(0, HT)]), w)
    G, w = src("V")
    clip = left_of(ln((1361, CAP), (819, 0))) & rect(-BIG, 0, BIG, CAP)
    caps["V"] = (inner_diag(G, ln((52, CAP), (600, 0)), clip, ln((1159, CAP), (852, 606)),
                            bands=[(CAP - HT, CAP)]), w)
    G, w = src("W")
    clip = left_of(ln((680, 0), (935, 944))) & rect(-BIG, 0, BIG, CAP)
    caps["W"] = (inner_diag(G, ln((52, CAP), (458, 0)), clip, ln((901, CAP), (660, 576)),
                            bands=[(CAP - HT, CAP)]), w)

    # ---- M: doubled left stem; the diagonals are redrawn between the inner line and the right stem
    G, w = src("M")
    grow = 90
    a, b = 180 + PW, 1483 + grow
    c = (a + b) / 2
    spd, flat, sh0 = 181, 165, 89
    m = solve_slope(c - a - sh0 - flat / 2, -spd, CAP)   # the two edges of a diagonal are spd apart
    yn = CAP - (c - a - sh0) / m
    yl = (c - flat / 2 - a) / m
    vee = poly([(a - 1, CAP), (a + sh0, CAP), (c, yn), (b - sh0, CAP), (b + 1, CAP), (b + 1, yl),
                (c + flat / 2, 0), (c - flat / 2, 0), (a - 1, yl)])
    sh = rect(180, 0, 180 + T, CAP) | rect(a - T, 0, a, CAP) | rect(b, 0, b + 187, CAP) | vee
    sh = sh | rect(180, 0, a, HT) | rect(180, CAP - HT, a, CAP)
    caps["M"] = (sh, w + grow)

    # ---- round capitals: a thin straight line inside the left of the bowl
    def round_left(G, y, s=BAR, gap=GAPB, lo=0, hi=-1):
        x0 = xspans(G, y)[0][1] + gap
        return G | bar(G, x0, s, lo, hi)

    for ch in "CGO":
        G, w = src(ch)
        caps[ch] = (round_left(G, 745), w)
    G, w = src("Q")
    O, _ = src("O")
    tail = (G - O) & rect(-BIG, -BIG, BIG, 430)       # keep the tail clear of the inner line
    caps["Q"] = (round_left(O, 745) | tail, w)

    # ---- U, J: thin line beside the stem, joined at the top
    G, w = src("U")
    x0 = 370 + GAPB
    caps["U"] = (G | bar(G, x0, BAR, lo=0, y_hi=CAP) | rect(180, CAP - HT, x0 + BAR, CAP), w)
    G, w = src("J")
    x1 = 799 - GAPB
    caps["J"] = (G | bar(G, x1 - BAR, BAR, lo=0, y_hi=CAP) | rect(x1 - BAR, CAP - HT, 989, CAP), w)

    # ---- S: one thin line in each bowl
    def ess(name, sx, s, gap, y_up, y_lo):
        G, w = src(name)
        b = G.bounds
        cx = (b[0] + b[2]) / 2
        G = G.scale(sx, 1, origin=(cx, 0))
        xu = xspans(G, y_up)[0][1] + gap
        xl = xspans(G, y_lo)[-1][0] - gap - s
        sh = G | bar(G, xu, s, lo=-2, hi=-1) | bar(G, xl, s, lo=0, hi=1)
        return sh, w + (sx - 1) * (b[2] - b[0])

    caps["S"] = ess("S", 1.05, BAR, 120, 1100, 400)

    for i, ch in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
        put(tgt(0x1D538 + i), *caps[ch])

    # ======================================================================= digits
    dig = {}
    G, w = src("zero")
    dig[0] = (round_left(G, 745), w)

    # 1: the stem becomes two lines, the second one stands under the flag
    G, w = src("one")
    xs = 653 - T                                   # left edge of the thinned stem
    cut = rect(466, HT, xs, 1500) & right_of(ln((96, 1047), (456, 1314)))
    x1 = xs - GAPT
    dig[1] = ((G - cut) | bar(G, x1 - T, T, y_lo=0, hi=-1) | rect(x1 - T, 0, 653, HT), w)

    # 2: the bowl's right stroke runs straight down into a second, thin diagonal beside the neck
    G, w = src("two")
    eR = ln((416, 179), (742, 526))
    k = math.sqrt(1 + slope(eR) ** 2)
    xr, xi, ytop = 1078, 898, 1094
    eL2, eR2 = shifted(eR, 150 * k), shifted(eR, 150 * k + xr - xi)   # as wide as the stroke it leaves
    ybend = 179 + (xi - x_at(eL2, 179)) / slope(eR)
    dig[2] = (G | (between(eL2, eR2) & rect(-BIG, 0, xr, ytop)) | rect(xi, ybend, xr, ytop), w)

    # 3: thin line inside both bowls; the middle arm stops at it
    G, w = src("three")
    x0 = xspans(G, 900)[-1][0] - 160 - BAR
    dig[3] = ((G - rect(400, 675, x0, 852)) | bar(G, x0, BAR, lo=0, hi=-1), w)

    # 4: the stem becomes two lines, the crossbar stops at the inner one
    G, w = src("four")
    xs = 1003 - T
    x1 = xs - GAPT
    under = right_of(ln((323, 482), (810, 1252)))           # below the diagonal's inner edge
    cut = ((rect(821, HT, xs, 1500) | rect(800, 1240, 823, 1500)) & under) | rect(x1, 302, xs, 471)
    dig[4] = ((G - cut) | bar(G, x1 - T, T, y_lo=0, hi=-1) | rect(x1 - T, 0, 1003, HT), w)

    # 5: the short upright stroke becomes two lines
    G, w = src("five")
    e_out, e_in = ln((151, 752), (239, CAP)), ln((348, 888), (399, 1323))
    cut = between(shifted(e_out, T), shifted(e_in, 1)) & rect(-BIG, 800, BIG, 1323)
    cut = cut & left_of(ln((356, 888), (417, 939)))         # ends on the bowl's upper edge
    inner = between(shifted(e_out, T + GAPT), shifted(e_out, PW)) & rect(-BIG, 890, BIG, 1400)
    dig[5] = ((G - cut) | inner, w)

    G, w = src("six")
    x0 = xspans(G, 560)[0][1] + GAPB
    dig[6] = (G | bar(G, x0, BAR, lo=0, hi=1), w)

    # 7: Inter's bar, doubled diagonal
    G, w = src("seven")
    xa, xb, yb = 130, 1061, 1323
    m = solve_slope(xb - xa, PW, yb)
    fp = PW * math.sqrt(1 + m * m)
    l1, l2, hull, gz, fp = pair(xb - fp, yb, 0, -m, T, GAPT)
    dig[7] = ((G & rect(-BIG, yb, BIG, BIG)) | l1 | l2 | (hull & rect(-BIG, 0, BIG, HT)), w)

    # 8: one thin line through both bowls
    G, w = src("eight")
    b = G.bounds
    cx = (b[0] + b[2]) / 2
    sx = 1.04
    G = G.scale(sx, 1, origin=(cx, 0))
    dig[8] = (G | bar(G, cx - BAR / 2, BAR, lo=0, hi=-1), w + (sx - 1) * (b[2] - b[0]))

    G, w = src("nine")
    x1 = xspans(G, 930)[-1][0] - GAPB
    dig[9] = (G | bar(G, x1 - BAR, BAR, lo=-2, hi=-1), w)

    for i in range(10):
        put(0x1D7D8 + i, *dig[i])

    # ======================================================================= lowercase
    s = STEM_LC
    low = {}

    for ch, grow, top in (("b", 0, CAP), ("h", 40, CAP), ("k", 8, CAP), ("n", 40, XH), ("m", 120, XH),
                          ("r", 160, XH), ("p", 0, XH)):
        G, w = src(ch)
        bot = min(0, G.bounds[1]) if ch == "p" else 0
        low[ch] = (stem_in(G, 158, s, bot, top, grow=grow), w + grow)
    for ch, top in (("d", CAP), ("q", XH)):
        G, w = src(ch)
        Gf = G.flipx(w / 2)
        bot = min(0, G.bounds[1]) if ch == "q" else 0
        low[ch] = (stem_in(Gf, Gf.bounds[0], s, bot, top).flipx(w / 2), w)

    # l, i: the bare pair
    dw = PW - s
    low["l"] = (stem_in(rect(158, 0, 158 + s, CAP), 158, s, 0, CAP), 496 + dw)
    G, w = src("i")
    dotg = G & rect(-BIG, 1200, BIG, BIG)
    low["i"] = (stem_in(rect(158, 0, 158 + s, XH), 158, s, 0, XH) | dotg.t(dw / 2), w + dw)

    # j: thin second line on the hook side
    G, w = src("j")
    body = G & rect(-BIG, -BIG, BIG, 1200)
    dotg = G & rect(-BIG, 1200, BIG, BIG)
    d = GAPB + BAR
    xo = 157 - d
    sh = body | rect(xo - 60, -418, 10, -252) | rect(xo, -418, xo + BAR, XH) | rect(xo, XH - HT, 338, XH)
    sh = sh | dotg.t(-d / 2)
    low["j"] = (sh.t(d), w + d)

    # f, t: thin second line under / on the (slightly lengthened) hook
    G, w = src("f")
    G2 = (G & rect(-BIG, -BIG, BIG, 1200)) | widen(G & rect(-BIG, 1200, BIG, BIG), 558, 30)
    xi = 420 + GAPB
    sh = (G2 - rect(420, 963, BIG, 1119)) | bar(G2, xi, BAR, y_lo=0, hi=-1) | rect(240, 0, xi + BAR, HT)
    sh = sh | rect(xi + BAR - 1, 964, xi + BAR + 180, 1118)
    low["f"] = (sh, w + d)
    G, w = src("t")
    G2 = (G & rect(-BIG, 400, BIG, BIG)) | widen(G & rect(-BIG, -BIG, BIG, 400), 495, 60)
    xi = 368 + GAPB
    sh = (G2 - rect(368, 963, BIG, 1119)) | bar(G2, xi, BAR, lo=0, y_hi=1384) | rect(188, 1384 - HT, xi + BAR, 1384)
    sh = sh | rect(xi + BAR - 1, 964, xi + BAR + 180, 1118)
    low["t"] = (sh, w + d)

    # u: thin line beside the left stem
    G, w = src("u")
    grow = 50
    G2 = widen(G, extreme_x(G, top=False), grow)
    x0 = 338 + GAPB
    low["u"] = (G2 | bar(G2, x0, BAR, lo=0, y_hi=XH) | rect(158, XH - HT, x0 + BAR, XH), w + grow)

    # a, g: thin line inside the bowl beside the right stem; the bowl stops at it
    G, w = src("a")
    grow = 110
    G = widen(G & rect(-BIG, 700, BIG, BIG), 573, grow) | widen(G & rect(-BIG, -BIG, BIG, 700), 471, grow)
    xs = 812 + grow
    x1 = xs - GAPB
    sh = (G - rect(x1, HT, xs, 760)) | bar(G, x1 - BAR, BAR, y_lo=0, hi=-1) | rect(x1 - BAR, 0, xs + s, HT)
    low["a"] = (sh, w + grow)
    G, w = src("g")
    x1 = 918 - GAPB
    sh = (G - rect(x1, -19, 923, XH - HT)) - rect(x1, XH, BIG, BIG)
    sh = sh | rect(918, -19, 1098, XH) | bar(G, x1 - BAR, BAR, lo=0, y_hi=XH) | rect(x1 - BAR, XH - HT, 1098, XH)
    low["g"] = (sh, w)

    # c, e, o
    for ch in "co":
        G, w = src(ch)
        low[ch] = (round_left(G, 560), w)
    G, w = src("e")
    x0 = 286 + GAPB
    clear = poly([(286, 498), (x0 + 1, 498), (x0 + 1, 650), (287, 650)])    # crossbar inside the gap
    low["e"] = ((G - clear) | bar(G, x0, BAR, lo=0, hi=-1), w)

    low["s"] = ess("s", 1.10, 110, 95, 830, 290)

    # v, w, y: the first stroke becomes two lines
    G, w = src("v")
    clip = left_of(ln((1097, XH), (670, 0))) & rect(-BIG, 0, BIG, XH)
    low["v"] = (inner_diag(G, ln((54, XH), (481, 0)), clip, ln((900, XH), (662, 455)), bands=[(XH - HT, XH)]), w)
    G, w = src("w")
    clip = left_of(ln((588, 0), (733, 506))) & rect(-BIG, 0, BIG, XH)
    low["w"] = (inner_diag(G, ln((70, XH), (409, 0)), clip, ln((744, XH), (610, 630)), bands=[(XH - HT, XH)]), w)
    G, w = src("y")
    clip = left_of(ln((1097, XH), (606, -167))) & rect(-BIG, 0, BIG, XH)
    low["y"] = (inner_diag(G, ln((54, XH), (481, -6)), clip, ln((901, XH), (661, 455)), bands=[(XH - HT, XH)]), w)

    low["x"] = ex("x", XH, 88, 1053, [(65, 0), (273, 0), (1035, XH), (829, XH)])
    low["z"] = zed("z", XH, 167, 126, 985, 839, 879)

    for i, ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
        put(0x1D552 + i, *low[ch])

    # ======================================================================= Greek and summation
    G, w = src("pi")
    put(0x213C, stem_in(G, 222, s, 0, XH, grow=100, ht=153), w + 100)
    G, w = src("gamma")
    clip = left_of(ln((1097, XH), (665, -12))) & rect(-BIG, 0, BIG, XH)
    put(0x213D, inner_diag(G, ln((54, XH), (485, -12)), clip, ln((900, XH), (662, 455)), bands=[(XH - HT, XH)]), w)
    G, w = src("Gamma")
    put(0x213E, stem_in(G, 180, S, 0, CAP, ht=167), w)
    G, w = src("Pi")
    put(0x213F, stem_in(G, 180, S, 0, CAP, ht=167), w)

    # summation: the upper diagonal is doubled, both lines land on the lower diagonal
    G, w = src("Sigma")
    sp, xt, yt0, yt1, ya = 172, 990, 734, 801, 1343
    m2 = 1.0
    for _ in range(60):
        m2 = (xt - 134 - sp * math.sqrt(1 + m2 * m2)) / (yt0 - 147)
    l1 = ln((134, 147), (134 + m2 * 1000, 1147))
    l2 = ln((xt - m2 * (yt0 - 147), 147), (xt, yt0))
    mu = solve_slope(xt - 168, PW, ya - yt1)
    lower = between(l1, l2) & rect(134, 0, xt, CAP) & left_of(ln((xt, yt1), (xt - mu * 500, yt1 + 500)))
    fp = PW * math.sqrt(1 + mu * mu)
    la, lb, hull, gz, fp = pair(xt - fp - mu * (1400 - yt1), 1400, 0, mu, T, GAPT)
    sh = rect(168, 1323, 1267, CAP) | rect(134, 0, 1277, 167) | lower
    put(0x2140, sh | ((la | lb) & left_of(l2) & rect(168, 0, xt, 1400)), w)

    # ======================================================================= slanted (differential) forms
    slanted = getattr(B, "slanted", None)
    for cp, (sh, w) in ((0x2145, caps["D"]), (0x2146, low["d"]), (0x2147, low["e"]), (0x2148, low["i"]),
                        (0x2149, low["j"])):
        put(cp, sh.skew(SLANT), w)
        if slanted is not None:
            slanted.add(B.uname(cp))
