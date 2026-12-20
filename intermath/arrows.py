"""Arrows: Inter's arrow design (open 45-degree head, filleted neck) re-proportioned for formulas
and centred on the math axis, with extensible assemblies."""
import math

from .core import AXIS, SW
from .geom import BIG, Shape, arc, curve, dot, hbar, line, poly, rect, ring, vbar
from .kit import slash

A = AXIS
WA = 164                 # arm thickness of Inter's arrowheads
D = WA / math.sqrt(2)    # the same, measured along an axis
HH = 480                 # half height of the standard head (Inter's text arrows use 652)
X0, X1, ADV = 256, 1752, 1954        # Inter's own arrow extents
LX1, LADV = 2544, 2746               # ... and its long arrows


def chevron(hh=HH, wa=WA):
    """Open arrowhead pointing right, tip at the origin."""
    D = wa / math.sqrt(2)
    return poly([(0, 0), (-hh, hh), (-hh - D, hh - D), (-2 * D, 0), (-hh - D, -(hh - D)), (-hh, -hh)])


def head(hh=HH, w=SW, wa=WA):
    """Arrowhead with Inter's filleted neck.  Returns (shape, x where the plain shaft begins)."""
    D = wa / math.sqrt(2)
    f = (0.5 * hh) / 325
    e = 0.5 * hh
    sh = w / 2
    hn = sh * 0.66
    p3 = (-2 * D - e, e)
    n = (-2 * D - 8, hn)
    s = (n[0] - 230 * f, sh)
    top = [("m", (0, 0)), ("l", (-hh, hh)), ("l", (-hh - D, hh - D)), ("l", p3),
           ("c", (p3[0] + 88 * f, p3[1] - 88 * f), (n[0] - 100 * f, n[1] + 77 * f), n),
           ("c", (n[0] - 76 * f, n[1] + (sh - hn) * 0.55), (n[0] - 153 * f, sh), s)]
    shp = Shape()
    pen = shp.pen()
    pen.moveTo((0, 0))
    for op in top[1:]:
        if op[0] == "l":
            pen.lineTo(op[1])
        else:
            pen.curveTo(*op[1:])
    pen.lineTo((s[0], -sh))
    # mirrored lower half, reversed
    pen.curveTo((n[0] - 153 * f, -sh), (n[0] - 76 * f, -(n[1] + (sh - hn) * 0.55)), (n[0], -n[1]))
    pen.curveTo((n[0] - 100 * f, -(n[1] + 77 * f)), (p3[0] + 88 * f, -(p3[1] - 88 * f)), (p3[0], -p3[1]))
    pen.lineTo((-hh - D, -(hh - D)))
    pen.lineTo((-hh, -hh))
    pen.closePath()
    return shp, s[0]


def harpoon(hh=HH, w=SW, up=True, wa=WA):
    """Half head (barb above the shaft when up=True)."""
    shp, sx = head(hh, w, wa)
    sh = w / 2
    shp = (shp & rect(-BIG, -sh, BIG, BIG)) | poly([(sx, -sh), (-sh, -sh), (0, 0), (sx, 0)])
    return (shp if up else shp.flipy(0)), sx


# --- horizontal arrow construction, pointing right, axis at y = 0 -------------
def single(x0, x1, tail="plain", tip="head", hh=HH, w=SW, wa=WA):
    """One-shaft arrow between x0 and x1."""
    parts = []
    def end(kind, at, direction):
        # returns (shape in place, x where the plain shaft should stop) for the end at `at`
        if kind == "plain":
            return None, at
        if kind == "head":
            s, sx = head(hh, w, wa)
        elif kind in ("harp_up", "harp_dn"):
            s, sx = harpoon(hh, w, kind == "harp_up", wa)
        elif kind == "twohead":
            s, sx = head(hh, w)
            s = s | chevron(hh).t(-330, 0)
        elif kind == "bar":      # maps-to bar at this end
            s, sx = vbar(-w / 2, -0.7 * hh, 0.7 * hh, w), -w / 2
        elif kind == "tailchev":  # feathered tail: an open chevron pointing away from this end
            s, sx = chevron(hh * 0.8).t(hh * 0.8, 0).flipx(hh * 0.4).t(-hh * 0.8, 0), -2 * D - 20
            s = chevron(hh * 0.8).flipx(0).t(-hh * 0.8 - D * 0, 0)
            sx = -hh * 0.8 + 2 * D - 10
            s = s.t(0, 0)
        elif kind == "hook_up" or kind == "hook_dn":
            r = 215
            s = arc(-r - w / 2, r, r, r, -90, 90, w) | rect(-r - w / 2 - 120, 2 * r - w / 2, -r - w / 2 + 1, 2 * r + w / 2)
            if kind == "hook_dn":
                s = s.flipy(0)
            sx = -r - w / 2
        elif kind == "loop":
            r = 190
            s = ring(-r - w / 2, r, r, None, w - 20)
            sx = -r - w / 2
            s = s | rect(-2 * r - w - 150, -w / 2, sx, w / 2)
            return (s.t(at, 0) if direction > 0 else s.flipx(0).t(at + 2 * r + w + 150, 0).flipx(at + (2 * r + w + 150) / 2) if False else s.flipx(0).t(at, 0)), (at + sx if direction > 0 else at - sx)
        elif kind == "headbar":   # arrow running into a bar
            s, sx = head(hh, w)
            s = s.t(-w, 0) | vbar(-w / 2, -hh, hh, w)
            sx -= w
        else:
            raise ValueError(kind)
        if direction > 0:
            return s.t(at, 0), at + sx
        return s.flipx(0).t(at, 0), at - sx
    ts, tx = end(tip, x1, 1)
    ls, lx = end(tail, x0, -1)
    shaft = rect(lx - 1, -w / 2, tx + 1, w / 2)
    out = shaft
    for s in (ts, ls):
        if s is not None:
            out = out | s
    return out


def multi(x0, x1, n=2, tail="plain", tip="head", hh=None, w=SW, sep=350):
    """Double / triple shaft arrow, as in Inter's own double arrows."""
    hh = hh or (520 if n == 2 else 610)
    offs = [-(n - 1) / 2 * sep / (1 if n == 2 else 1.2) + i * sep / (1 if n == 2 else 1.2) for i in range(n)]
    bars = None
    for o in offs:
        b = rect(x0, o - w / 2, x1, o + w / 2)
        bars = b if bars is None else bars | b
    out = bars
    for kind, at, direction in ((tip, x1, 1), (tail, x0, -1)):
        if kind == "plain":
            continue
        c = chevron(hh)
        hull = poly([(0, 0), (-BIG, BIG), (-BIG, -BIG)])      # everything behind the head's outer edges
        if direction < 0:
            c, hull = c.flipx(0), hull.flipx(0)
        c, hull = c.t(at, 0), hull.t(at, 0)
        out = (out & hull) | c
        if kind == "bar":
            pass
    if tail == "bar":
        out = out | vbar(x0 + w / 2, -hh * 0.8, hh * 0.8, w)
    return out


def wave(x0, x1, amp=105, period=330, w=SW):
    """Wavy shaft from x0 to x1 (whole number of half periods), ending level."""
    n = max(2, int(round((x1 - x0) / (period / 2))))
    step = (x1 - x0) / n
    segs = []
    k = 0.36 * step
    for i in range(n):
        xa, xb = x0 + i * step, x0 + (i + 1) * step
        sgn = 1 if i % 2 == 0 else -1
        segs.append(((xa, 0), (xa + k, sgn * amp * 1.33), (xb - k, sgn * amp * 1.33), (xb, 0)))
    # each half period is an arch; successive arches alternate sides, joining with a common slope
    out = None
    pts = []
    for i in range(n + 1):
        pts.append((x0 + i * step, 0))
    sk = []
    for i in range(n):
        sgn = 1 if i % 2 == 0 else -1
        (xa, _), (xb, _) = pts[i], pts[i + 1]
        sk.append(((xa, 0), (xa + step * 0.3642, sgn * amp * 1.2), (xb - step * 0.3642, sgn * amp * 1.2), (xb, 0)))
    return curve(sk, w)


def place(shape, yc=A):
    return shape.t(0, yc)


def build(B):
    def add(cp, shape, width, name=None):
        return B.add(name or B.uname(cp), shape, width, cp)

    cxh = (X0 + X1) / 2
    R = lambda sh, adv=ADV: sh.flipx(adv / 2)

    def hv(cp_right, cp_left, sh, adv=ADV, cp_up=None, cp_down=None):
        """Register a right-pointing arrow (drawn about y=0) and its left / up / down forms."""
        s = sh.t(0, A)
        if cp_right:
            add(cp_right, s, adv)
        if cp_left:
            add(cp_left, s.flipx(adv / 2), adv)
        if cp_up or cp_down:
            b = sh.bounds
            half_w = max(abs(b[1]), abs(b[3]))
            vadv = round(2 * half_w + 2 * 130)
            cx_ink = (b[0] + b[2]) / 2
            up = sh.t(-cx_ink, 0).rot(90).t(vadv / 2, A)
            if cp_up:
                add(cp_up, up, vadv)
            if cp_down:
                add(cp_down, up.flipy(A), vadv)

    # --- basic set ---------------------------------------------------------
    hv(0x2192, 0x2190, single(X0, X1), cp_up=0x2191, cp_down=0x2193)
    both = single(X0, LX1, tail="head")
    hv(0x2194, None, both, LADV)
    bs = single(X0, X1, tail="head")
    cxi = (X0 + X1) / 2
    add(0x2195, bs.t(-cxi, 0).rot(90).t(610, A), 1220)
    # diagonals
    diag = single(-610, 610).rot(45)
    for cp, ang in ((0x2197, 0), (0x2196, 90), (0x2199, 180), (0x2198, 270)):
        add(cp, diag.rot(ang).t(760, A), 1520)
    # long
    hv(0x27F6, 0x27F5, single(X0, LX1), LADV)
    add(0x27F7, single(X0, LX1 + 500, tail="head").t(0, A), LADV + 500)
    # maps to
    hv(0x21A6, 0x21A4, single(X0, X1, tail="bar"), cp_up=0x21A5, cp_down=0x21A7)
    hv(0x27FC, 0x27FB, single(X0, LX1, tail="bar"), LADV)
    # hooks
    hv(0x21AA, 0x21A9, single(X0 + 300, X1, tail="hook_up"))
    # two heads, tails
    hv(0x21A0, 0x219E, single(X0, X1, tip="twohead"), cp_up=0x219F, cp_down=0x21A1)
    hv(0x21A3, 0x21A2, single(X0 + 384, X1, tail="tailchev"))
    hv(0x2916, None, single(X0 + 384, X1, tail="tailchev", tip="twohead"))
    # to bar
    hv(0x21E5, 0x21E4, single(X0, X1, tip="headbar"))
    # loops
    lr_ = 200
    hv(0x21AC, 0x21AB, single(X0 + 40, X1) | ring(X0 + 40 + lr_ + 75, lr_, lr_, None, 150))
    # harpoons
    hv(0x21C0, 0x21BC, single(X0, X1, tip="harp_up"), cp_up=0x21BF, cp_down=0x21C3)
    hv(0x21C1, 0x21BD, single(X0, X1, tip="harp_dn"), cp_up=0x21BE, cp_down=0x21C2)
    # negated singles
    neg = slash(-430, 430, cxh, 0, w=150)
    hv(0x219B, 0x219A, single(X0, X1) | neg)
    add(0x21AE, (single(X0, LX1, tail="head") | slash(-430, 430, (X0 + LX1) / 2, 0, w=150)).t(0, A), LADV)
    # wavy
    wv = wave(X0, X1 - 560) | single(X1 - 570, X1)
    hv(0x21DD, 0x21DC, wv)
    hv(0x219D, 0x219C, wv)
    lrw = wave(X0 + 500, LX1 - 500) | single(LX1 - 510, LX1) | single(X0 + 510, X0 + 1200, tail="plain").flipx(X0 + 855) & rect(-BIG, -BIG, X0 + 511, BIG) | single(X0, X0 + 510, tail="head", tip="plain")
    add(0x21AD, lrw.t(0, A), LADV)
    hv(0x27FF, None, wave(X0, LX1 - 560, period=340) | single(LX1 - 570, LX1), LADV)
    # dashed
    def dashed(x0, x1):
        s = single(x0, x1)
        gaps = None
        span = (x1 - 420) - x0
        n = 3
        dash = span / (n + (n - 1) * 0.55)
        x = x0 + dash
        for i in range(n - 1):
            g = rect(x, -200, x + dash * 0.55, 200)
            gaps = g if gaps is None else gaps | g
            x += dash * 1.55
        return s - gaps
    hv(0x21E2, 0x21E0, dashed(X0, X1), cp_up=0x21E1, cp_down=0x21E3)

    # --- double / triple ---------------------------------------------------------
    hv(0x21D2, 0x21D0, multi(X0, X1), cp_up=0x21D1, cp_down=0x21D3)
    add(0x21D4, multi(X0, LX1, tail="head").t(0, A), LADV)
    dbs = multi(X0, X1, tail="head")
    add(0x21D5, dbs.t(-cxi, 0).rot(90).t(650, A), 1300)
    hv(0x27F9, 0x27F8, multi(X0, LX1), LADV)
    add(0x27FA, multi(X0, LX1 + 500, tail="head").t(0, A), LADV + 500)
    hv(0x21DB, 0x21DA, multi(X0, X1, 3))
    hv(0x2907, 0x2906, multi(X0, X1, tail="bar"))
    hv(0x27FE, 0x27FD, multi(X0, LX1, tail="bar"), LADV)
    dneg = slash(-520, 520, cxh, 0, w=150)
    hv(0x21CF, 0x21CD, multi(X0, X1) | dneg)
    add(0x21CE, (multi(X0, LX1, tail="head") | slash(-520, 520, (X0 + LX1) / 2, 0, w=150)).t(0, A), LADV)
    ddiag = multi(-610, 610).rot(45)
    for cp, ang in ((0x21D7, 0), (0x21D6, 90), (0x21D9, 180), (0x21D8, 270)):
        add(cp, ddiag.rot(ang).t(780, A), 1560)

    # --- stacked pairs -----------------------------------------------------------
    sm = 300
    up_, dn_ = 290, -290
    r_small = lambda: single(X0, X1, hh=sm)
    l_small = lambda: single(X0, X1, hh=sm).flipx(ADV / 2)
    def stack(cp, top, bottom, cp_v=None, off=290):
        s = top.t(0, off) | bottom.t(0, -off)
        add(cp, s.t(0, A), ADV)
        if cp_v:
            b = s.bounds
            vadv = round((b[3] - b[1]) + 260)
            add(cp_v, s.t(-cxi, 0).rot(90).t(vadv / 2, A), vadv)
    stack(0x21C4, r_small(), l_small())          # right over left
    stack(0x21C6, l_small(), r_small())
    stack(0x21C9, r_small(), r_small(), 0x21C8)
    stack(0x21C7, l_small(), l_small())
    B.add("uni21CA", B.shape("uni21C8").flipy(A), B.width("uni21C8"), 0x21CA)
    ud = (r_small().t(0, 290) | l_small().t(0, -290))
    b = ud.bounds
    vadv = round((b[3] - b[1]) + 260)
    add(0x21C5, ud.t(-cxi, 0).rot(90).t(vadv / 2, A), vadv)
    add(0x21F5, ud.t(-cxi, 0).rot(90).flipx(0).t(vadv / 2, A), vadv)
    hu = lambda: single(X0, X1, tip="harp_up", hh=400)
    hd_l = lambda: single(X0, X1, tip="harp_up", hh=400).flipx(ADV / 2).flipy(0)
    # equilibrium: right harpoon (barb up) over left harpoon (barb down)
    add(0x21CC, (hu().t(0, 150) | hd_l().t(0, -150)).t(0, A), ADV)
    add(0x21CB, (hu().t(0, 150) | hd_l().t(0, -150)).flipx(ADV / 2).t(0, A), ADV)

    # --- curved --------------------------------------------------------------------
    r = 470
    arcsh = arc(0, 0, r, r, 12, 168, SW)
    hd, sx = head(300, SW)
    ex, ey = r * math.cos(math.radians(12)), r * math.sin(math.radians(12))
    curved = arcsh | hd.rot(-90 - 12).t(ex + 6, ey - 150)
    cb = curved.bounds
    curved = curved.t(180 - cb[0], -(cb[1] + cb[3]) / 2)
    cw_adv = round(cb[2] - cb[0] + 360)
    add(0x21B7, curved.t(0, A), cw_adv)
    add(0x21B6, curved.flipx(cw_adv / 2).t(0, A), cw_adv)

    # --- extensible assemblies ---------------------------------------------------------
    PART, EXT, CONN = 800, 500, 250
    LONG = 5000

    def assemble(base_cp, maker, vertical=None):
        """maker(x0, x1) draws the arrow about y=0.  Cut a very long instance into end pieces + extender."""
        long = maker(0, LONG)
        name = B.cmap[base_cp]
        lp = long & rect(-BIG, -BIG, PART, BIG)
        rp = (long & rect(LONG - PART, -BIG, BIG, BIG)).t(-(LONG - PART), 0)
        ex = (long & rect(LONG / 2, -BIG, LONG / 2 + EXT, BIG)).t(-LONG / 2, 0)
        lb = lp.bounds
        lp = lp.t(-lb[0], 0)
        wl = PART - lb[0]
        B.add(name + ".l", lp.t(0, A), wl)
        B.add(name + ".x", ex.t(0, A), EXT)
        B.add(name + ".r", rp.t(0, A), rp.bounds[2])
        B.hasm[name] = ([(name + ".l", False, 0, CONN), (name + ".x", True, CONN, CONN), (name + ".r", False, CONN, 0)], 0)
        return lp, ex, rp

    def vassemble(base_cp, maker, up=True):
        long = maker(0, LONG)
        name = B.cmap[base_cp]
        g = B.glyph(name)
        cxv = g.width / 2
        def rot(s):
            s = s.rot(90) if up else s.rot(-90)
            b = s.bounds
            return s.t(cxv, -b[1])
        tailp = rot(long & rect(-BIG, -BIG, PART, BIG))
        headp = rot((long & rect(LONG - PART, -BIG, BIG, BIG)))
        ex = rot(long & rect(LONG / 2, -BIG, LONG / 2 + EXT, BIG))
        bot, top = (tailp, headp) if up else (headp, tailp)
        B.add(name + ".b", bot, g.width)
        B.add(name + ".x", ex, g.width)
        B.add(name + ".t", top, g.width)
        B.vasm[name] = ([(name + ".b", False, 0, CONN), (name + ".x", True, CONN, CONN), (name + ".t", False, CONN, 0)], 0)

    mk = lambda **kw: (lambda a, b: single(a, b, **kw))
    mkl = lambda **kw: (lambda a, b: single(a, b, **kw).flipx((a + b) / 2))
    mm = lambda **kw: (lambda a, b: multi(a, b, **kw))
    mml = lambda **kw: (lambda a, b: multi(a, b, **kw).flipx((a + b) / 2))
    assemble(0x2192, mk())
    assemble(0x2190, mkl())
    assemble(0x2194, mk(tail="head"))
    assemble(0x21A6, mk(tail="bar"))
    assemble(0x21A4, mkl(tail="bar"))
    assemble(0x21AA, lambda a, b: single(a + 300, b, tail="hook_up"))
    assemble(0x21A9, lambda a, b: single(a + 300, b, tail="hook_up").flipx((a + b) / 2))
    assemble(0x21A0, mk(tip="twohead"))
    assemble(0x219E, mkl(tip="twohead"))
    assemble(0x21A3, lambda a, b: single(a + 384, b, tail="tailchev"))
    assemble(0x21A2, lambda a, b: single(a + 384, b, tail="tailchev").flipx((a + b) / 2))
    assemble(0x21C0, mk(tip="harp_up"))
    assemble(0x21BC, mkl(tip="harp_up"))
    assemble(0x21C1, mk(tip="harp_dn"))
    assemble(0x21BD, mkl(tip="harp_dn"))
    assemble(0x21D2, mm())
    assemble(0x21D0, mml())
    assemble(0x21D4, mm(tail="head"))
    assemble(0x21DB, mm(n=3))
    assemble(0x21DA, mml(n=3))
    def pairmaker(top, bottom, off):
        return lambda a, b: top(a, b).t(0, off) | bottom(a, b).t(0, -off)
    assemble(0x21C4, pairmaker(mk(hh=sm), mkl(hh=sm), 290))
    assemble(0x21C6, pairmaker(mkl(hh=sm), mk(hh=sm), 290))
    assemble(0x21C9, pairmaker(mk(hh=sm), mk(hh=sm), 290))
    assemble(0x21C7, pairmaker(mkl(hh=sm), mkl(hh=sm), 290))
    eq_r = lambda a, b: single(a, b, tip="harp_up", hh=400)
    eq_l = lambda a, b: single(a, b, tip="harp_up", hh=400).flipx((a + b) / 2).flipy(0)
    assemble(0x21CC, pairmaker(eq_r, eq_l, 150))
    assemble(0x21CB, lambda a, b: pairmaker(eq_r, eq_l, 150)(a, b).flipx((a + b) / 2))
    # the long arrows stretch the same way
    for long_cp, base_cp in ((0x27F6, 0x2192), (0x27F5, 0x2190), (0x27F7, 0x2194), (0x27F9, 0x21D2), (0x27F8, 0x21D0), (0x27FA, 0x21D4), (0x27FC, 0x21A6), (0x27FB, 0x21A4)):
        B.hasm[B.cmap[long_cp]] = B.hasm[B.cmap[base_cp]]
    # vertical
    vassemble(0x2191, mk(), True)
    vassemble(0x2193, mk(), False)
    vassemble(0x2195, mk(tail="head"), True)
    vassemble(0x21D1, mm(), True)
    vassemble(0x21D3, mm(), False)
    vassemble(0x21D5, mm(tail="head"), True)
