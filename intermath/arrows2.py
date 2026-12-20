"""The rarer arrows: the rest of the Arrows block, Supplemental Arrows-A and -B, and the arrows of
Miscellaneous Symbols and Arrows.  Everything is put together from the parts of arrows.py, so
heads, shafts and proportions are those of the basic arrows."""
import math

from .arrows import A, ADV, D, HH, LADV, LX1, X0, X1, chevron, harpoon, head, multi, single
from .core import SW
from .geom import BIG, arc, curve, hbar, poly, polyline, rect, ring, union, vbar
from .kit import diamond, less, subset, triangle

CXH = (X0 + X1) / 2
SM = 300            # head of the small arrows used in stacked pairs (as in arrows.py)
TAIL = HH * 0.8     # size of the feathered tail's chevron


# --- small parts ----------------------------------------------------------------------------------
def strokes(cx, n=1, hh=340, w=150, pitch=250):
    """One or two short vertical strokes across a shaft (the 'nv' and 'nV' arrows)."""
    return union([vbar(cx + (i - (n - 1) / 2) * pitch, -hh, hh, w) for i in range(n)])


def gaps(sh, spans, hh=SW / 2 + 2):
    """Cut gaps into a shaft."""
    return sh - union([rect(a, -hh, b, hh) for a, b in spans])


def small_tilde(wd=600, amp=68, w=135):
    """A tilde small enough to ride on an arrow, centred at the origin."""
    h, q = wd / 2, wd / 4
    return curve([
        ((-h, -amp * 0.62), (-h + 0.09 * wd, amp * 0.45), (-q - 0.10 * wd, amp), (-q, amp)),
        ((-q, amp), (-q + 0.14 * wd, amp), (q - 0.14 * wd, -amp), (q, -amp)),
        ((q, -amp), (q + 0.10 * wd, -amp), (h - 0.09 * wd, -amp * 0.45), (h, amp * 0.62)),
    ], w)


def small_equals(wd=560, w=130, off=118):
    return hbar(-wd / 2, wd / 2, off, w) | hbar(-wd / 2, wd / 2, -off, w)


def small_plus(arm=150, w=125):
    return hbar(-arm, arm, 0, w) | vbar(0, -arm, arm, w)


def arc_arrow(r, a_tail, a_tip, hh=350, w=SW):
    """Arc about the origin from the angle a_tail to an arrowhead whose tip is at the angle a_tip."""
    sgn = 1 if a_tip > a_tail else -1
    a_n = a_tip - sgn * math.degrees(2 * D / r)            # where the head's inner corner sits on the arc
    t = math.radians(a_n + sgn * 90)                       # direction of travel there
    nx, ny = r * math.cos(math.radians(a_n)), r * math.sin(math.radians(a_n))
    ch = chevron(hh).rot(a_n + sgn * 90).t(nx + 2 * D * math.cos(t), ny + 2 * D * math.sin(t))
    a_end = a_n + sgn * math.degrees(70 / r)               # the stroke runs on a little, inside the head
    return arc(0, 0, r, r, min(a_tail, a_end), max(a_tail, a_end), w) | ch


def on_circle_head(r, a_tip, ccw, hh=350):
    """Arrowhead riding on a circle about the origin."""
    sgn = 1 if ccw else -1
    a_n = a_tip - sgn * math.degrees(2 * D / r)
    t = math.radians(a_n + sgn * 90)
    nx, ny = r * math.cos(math.radians(a_n)), r * math.sin(math.radians(a_n))
    return chevron(hh).rot(a_n + sgn * 90).t(nx + 2 * D * math.cos(t), ny + 2 * D * math.sin(t))


def build(B):
    def add(cp, shape, width):
        return B.add(B.uname(cp), shape, width, cp)

    def H(cp, sh, adv=ADV):
        """A horizontal arrow drawn about y = 0."""
        add(cp, sh.t(0, A), adv)

    def LR(cp_right, cp_left, sh, adv=ADV):
        H(cp_right, sh, adv)
        H(cp_left, sh.flipx(adv / 2), adv)

    def UD(cp_up, cp_down, sh):
        """The upward (and downward) form of a rightward drawing, as arrows.py makes them."""
        b = sh.bounds
        vadv = round(2 * max(abs(b[1]), abs(b[3])) + 260)
        up = sh.t(-(b[0] + b[2]) / 2, 0).rot(90).t(vadv / 2, A)
        if cp_up:
            add(cp_up, up, vadv)
        if cp_down:
            add(cp_down, up.flipy(A), vadv)

    def centred(cp, sh, adv=None, pad=190, vertical=True):
        """Centre the ink in its advance (and on the axis)."""
        b = sh.bounds
        adv = round(b[2] - b[0] + 2 * pad) if adv is None else adv
        dy = A - (b[1] + b[3]) / 2 if vertical else A
        add(cp, sh.t(adv / 2 - (b[0] + b[2]) / 2, dy), adv)
        return adv

    def vcentre(sh):
        """Shift a horizontal composite so that its ink is centred on y = 0."""
        b = sh.bounds
        return sh.t(0, -(b[1] + b[3]) / 2)

    right = single(X0, X1)
    left = right.flipx(ADV / 2)
    both = single(X0, LX1, tail="head")
    cboth = (X0 + LX1) / 2

    # --- arrows with a base, a bar, a corner ---------------------------------------------------------
    UD(0x21A8, None, single(X0 + SW, X1, tail="head") | vbar(X0 + SW / 2, -HH, HH, SW))
    # zigzag ("lightning") arrow
    p0, p1, p2, tip = (250, 760), (-270, 40), (270, 150), (-120, -750)
    ang = math.atan2(tip[1] - p2[1], tip[0] - p2[0])
    hd, sx = head(340, SW)
    q = (tip[0] + (sx + 2) * math.cos(ang), tip[1] + (sx + 2) * math.sin(ang))
    zig = polyline([p0, p1, p2, q], SW, miter_limit=4) | hd.rot(math.degrees(ang)).t(*tip)
    centred(0x21AF, zig, pad=170)
    # Inter's own angled arrows (solid heads): the missing fourth is a mirror image
    g = B.glyph("uni21B3")
    add(0x21B2, g.shape.flipx(g.width / 2), g.width)
    # north west arrow to long bar
    nw = single(-610, 610).rot(135)
    tx = -610 / math.sqrt(2)
    add(0x21B8, (nw | rect(tx - 40, -tx + 95, tx + 900, -tx + 95 + SW)).t(760, A - (95 + SW) / 2), 1520)
    # arrows to bar, stacked
    to_bar = single(X0, X1, tip="headbar", hh=SM)
    H(0x21B9, to_bar.flipx(ADV / 2).t(0, 290) | to_bar.t(0, -290))
    # white arrows: Inter's upward one turned
    g = B.glyph("uni21E7")
    b = g.bounds
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    add(0x21E9, g.shape.flipy(cy), g.width)
    wadv = round((b[3] - b[1]) + 2 * b[0])
    wr = g.shape.rot(-90, (cx, cy)).t(wadv / 2 - cx, 0)
    add(0x21E8, wr, wadv)
    add(0x21E6, wr.flipx(wadv / 2), wadv)
    # upwards arrow to bar: Inter's downward one turned over
    g = B.glyph("uni2913")
    b = g.bounds
    add(0x2912, g.shape.flipy((b[1] + b[3]) / 2), g.width)

    # --- circles, crosses, strokes on the shaft ------------------------------------------------------
    small_ring = lambda x: ring(x, 0, 225, None, 150)
    LR(0x21F4, 0x2B30, right | small_ring(X0 + 480))
    oplus = ring(X0 + 405, 0, 330, None, 150) | vbar(X0 + 405, -330, 330, 150)
    LR(0x27F4, 0x2B32, right | oplus)
    H(0x2948, both | small_ring(cboth), LADV)
    ex = polyline([(-215, -215), (215, 215)], 135) | polyline([(-215, 215), (215, -215)], 135)
    LR(0x2947, 0x2B3E, right | ex.t(X0 + 500, 0))
    UD(0x2949, None, single(X0 + 590, X1, tip="twohead") | small_ring(X0 + 300))

    NV = 885                 # where the stroke crosses a plain arrow
    LR(0x21F8, 0x21F7, right | strokes(NV))
    LR(0x21FB, 0x21FA, right | strokes(NV, 2))
    H(0x21F9, both | strokes(cboth), LADV)
    H(0x21FC, both | strokes(cboth, 2), LADV)
    UD(0x2909, 0x2908, right | strokes(NV))
    two = single(X0, X1, tip="twohead")
    LR(0x2900, 0x2B34, two | strokes(580))
    LR(0x2901, 0x2B35, two | strokes(580, 2))
    LR(0x2903, 0x2902, multi(X0, X1) | strokes(820, 1, 470))
    H(0x2904, multi(X0, LX1, tail="head") | strokes(cboth, 1, 470), LADV)
    LR(0x2905, 0x2B36, single(X0, X1, tail="bar", tip="twohead"))
    # arrows with a tail are lengthened to make room for the stroke
    tail_tip = X0 + 2 * TAIL                      # where the tail's chevron comes to a point
    for cp_r, cp_l, kind, n, extra, back in ((0x2914, 0x2B39, "head", 1, 300, 572), (0x2915, 0x2B3A, "head", 2, 540, 572),
                                             (0x2917, 0x2B3C, "twohead", 1, 560, 902), (0x2918, 0x2B3D, "twohead", 2, 800, 902)):
        x1 = X1 + extra
        LR(cp_r, cp_l, single(X0 + TAIL, x1, tail="tailchev", tip=kind) | strokes((tail_tip + x1 - back) / 2, n), ADV + extra)
    g = B.glyph("uni2916")
    add(0x2B3B, g.shape.flipx(g.width / 2), g.width)

    # --- open-headed arrows ----------------------------------------------------------------------------
    th, tl, tw = 400, 620, 125
    def open_head(x1):
        return triangle(x1 - tl, x1, -th, th, tw, "right")
    LR(0x21FE, 0x21FD, rect(X0, -SW / 2, X1 - tl + tw / 2, SW / 2) | open_head(X1))
    H(0x21FF, rect(X0 + tl - tw / 2, -SW / 2, LX1 - tl + tw / 2, SW / 2) | open_head(LX1) | open_head(LX1).flipx(cboth), LADV)

    # --- several shafts ------------------------------------------------------------------------------------
    three = union([single(X0, X1, hh=270).t(0, dy) for dy in (580, 0, -580)])
    LR(0x21F6, 0x2B31, three)
    UD(0x290A, 0x290B, multi(X0, X1, 3))
    quad = multi(X0, X1, 4, hh=730, sep=350)
    LR(0x2B46, 0x2B45, quad)
    UD(0x27F0, 0x27F1, quad)
    # rounded implication
    ri = 235
    xr = X1 - 250 - ri - SW / 2
    H(0x2970, hbar(X0, xr + 1, ri, SW) | hbar(X0, xr + 1, -ri, SW) | arc(xr, 0, ri, ri, -90, 90, SW), ADV - 250)

    # --- dashed and dotted ------------------------------------------------------------------------------------
    span = X1 - 420 - X0
    d2 = (span - 160) / 2
    LR(0x290D, 0x290C, gaps(right, [(X0 + d2, X0 + d2 + 160)]))
    d3 = span / (3 + 2 * 0.55)
    LR(0x290F, 0x290E, gaps(right, [(X0 + d3, X0 + 1.55 * d3), (X0 + 2.55 * d3, X0 + 3.1 * d3)]))
    LR(0x2911, 0x2B38, gaps(right, [(X0 + 150 + i * 270, X0 + 270 + i * 270) for i in range(4)]))
    x1 = X1 + 560
    free0, free1 = tail_tip, x1 - 562             # between the tail's point and the inner head's corner
    u = (free1 - free0 - 220) / 4
    LR(0x2910, 0x2B37, gaps(single(X0 + TAIL, x1, tail="tailchev", tip="twohead"),
                            [(free0 + 0.8 * u, free0 + 1.9 * u), (free0 + 1.9 * u + 220, free0 + 3 * u + 220)]), ADV + 560)

    # --- tails, diamonds ------------------------------------------------------------------------------------------
    t0 = single(X0 + TAIL, X1, tail="tailchev", tip="plain")
    shift = t0.bounds[0] - X0
    rt = single(X0 + TAIL - shift, X1, tail="tailchev", tip="plain")
    LR(0x291A, 0x2919, rt)
    feather = chevron(TAIL).t(tail_tip - shift, 0)
    LR(0x291C, 0x291B, rt | feather.t(330, 0))
    dr = 330
    dia = diamond(X1, 0, dr)
    LR(0x291E, 0x291D, single(X0, X1 - dr) | dia, ADV + dr)
    LR(0x2920, 0x291F, single(X0, X1 - dr, tail="bar") | dia, ADV + dr)

    # --- diagonals ----------------------------------------------------------------------------------------------------
    dd = single(-720, 720, tail="head", hh=400)
    add(0x2921, dd.rot(135).t(810, A), 1620)
    add(0x2922, dd.rot(45).t(810, A), 1620)
    for cp, hook, ang in ((0x2923, "hook_dn", 135), (0x2924, "hook_up", 45), (0x2925, "hook_up", -45), (0x2926, "hook_dn", 225)):
        centred(cp, single(-730, 730, tail=hook).rot(ang), 1640)
    # crossings: the stroke named first lies on top, the other is broken where they meet
    xa = lambda ang: single(-780, 780, hh=310).rot(ang)
    xl = lambda ang: single(-780, 780, tip="plain").rot(ang)
    def cross(over, under=None, gap=95):
        if under is None:
            return over
        ang = over[1]
        cut = single(-330, 330, tip="plain", w=SW + 2 * gap).rot(ang)
        return over[0] | (under[0] - cut)
    NE, NW_, SE, SW_ = 45, 135, -45, 225
    arrow = lambda ang: (xa(ang), ang)
    plain = lambda ang: (xl(ang), ang)
    def X(cp, sh):
        add(cp, sh.t(800, A), 1600)
    X(0x2927, xa(NW_) | xa(NE))
    X(0x2928, xa(NE) | xa(SE))
    X(0x2929, xa(SE) | xa(SW_))
    X(0x292A, xa(SW_) | xa(NW_))
    X(0x292B, cross(plain(NE), plain(SE)))
    X(0x292C, cross(plain(SE), plain(NE)))
    X(0x292D, cross(arrow(SE), arrow(NE)))
    X(0x292E, cross(arrow(NE), arrow(SE)))
    X(0x292F, cross(plain(SE), arrow(NE)))
    X(0x2930, cross(plain(NE), arrow(SE)))
    X(0x2931, cross(arrow(NE), arrow(NW_)))
    X(0x2932, cross(arrow(NW_), arrow(NE)))

    # --- curved --------------------------------------------------------------------------------------------------------
    wv = curve([
        ((X0, -60), (X0 + 90, 60), (X0 + 170, 150), (X0 + 300, 150)),
        ((X0 + 300, 150), (X0 + 500, 150), (X0 + 540, -150), (X0 + 740, -150)),
        ((X0 + 740, -150), (X0 + 900, -150), (X0 + 950, 0), (X0 + 1090, 0)),
    ], SW)
    LR(0x2933, 0x2B3F, wv | single(X0 + 1080, X1))
    # round-cornered turns
    bh = 400
    hd, sx = head(bh, SW)
    xl_, xs, yb, yt, rr = -560, 330, -430, 560, 240
    k = 0.5523 * rr
    bent = curve([((xl_, yb), (xs - rr, yb)),
                  ((xs - rr, yb), (xs - rr + k, yb), (xs, yb + rr - k), (xs, yb + rr)),
                  ((xs, yb + rr), (xs, yt + sx + 2))], SW) | hd.rot(90).t(xs, yt)
    centred(0x2934, bent, pad=200)
    centred(0x2935, bent.flipy(0), pad=200)
    centred(0x2936, bent.rot(90).flipy(0), pad=200)
    centred(0x2937, bent.rot(90).flipy(0).flipx(0), pad=200)
    # arcs
    side = arc_arrow(600, 82, -72)
    centred(0x2938, side)
    centred(0x2939, side.flipx(0))
    centred(0x293A, arc_arrow(560, 15, 165))
    centred(0x293B, arc_arrow(560, 195, 345))
    top_cw = arc_arrow(560, 165, 15)
    centred(0x293C, top_cw | hbar(-300, 40, 55, 135))
    centred(0x293D, top_cw.flipx(0) | small_plus(170, 135).t(140, 130))
    under = arc_arrow(520, 50, -150)
    centred(0x293E, under)
    centred(0x293F, under.flipx(0))
    # circles
    cr = 520
    closed = ring(0, 0, cr, None, SW) | on_circle_head(cr, 103, True)
    cadv = round(2 * (cr + SW / 2) + 2 * 190)
    add(0x2940, closed.t(cadv / 2, A), cadv)
    add(0x2941, closed.flipx(0).t(cadv / 2, A), cadv)
    gapped = arc_arrow(560, 318, 3, hh=320)
    gadv = centred(0x27F3, gapped, vertical=False)
    b = gapped.bounds
    add(0x27F2, gapped.flipx((b[0] + b[2]) / 2).t(gadv / 2 - (b[0] + b[2]) / 2, A), gadv)

    # --- stacked pairs ------------------------------------------------------------------------------------------------------
    r_small = single(X0, X1, hh=SM)
    l_small = r_small.flipx(ADV / 2)
    short = 820
    short_r = single(X1 - short, X1, hh=SM)                  # by the right-hand end
    short_l = short_r.flipx(ADV / 2)                          # by the left-hand end
    H(0x2942, r_small.t(0, 290) | short_l.t(0, -290))
    H(0x2943, l_small.t(0, 290) | short_r.t(0, -290))
    H(0x2944, short_r.t(0, 290) | l_small.t(0, -290))
    LR(0x2945, 0x2946, right | small_plus(190, 135).t(X0 + 230, -370))

    # --- harpoons ----------------------------------------------------------------------------------------------------------------
    def harp(tip, tail="plain", hh=HH):
        return single(X0, X1, tail=tail, tip=tip, hh=hh)
    H(0x294A, harp("harp_dn", "harp_up"))
    H(0x294B, harp("harp_up", "harp_dn"))
    H(0x294E, harp("harp_up", "harp_up"))
    H(0x2950, harp("harp_dn", "harp_dn"))
    UD(0x294C, None, harp("harp_dn", "harp_up"))
    UD(0x294D, None, harp("harp_up", "harp_dn"))
    UD(0x294F, None, harp("harp_dn", "harp_dn"))
    UD(0x2951, None, harp("harp_up", "harp_up"))
    to_bar = lambda kind: single(X0, X1 - SW, tip=kind) | vbar(X1 - SW / 2, -HH, HH, SW)
    from_bar = lambda kind: single(X0, X1, tail="bar", tip=kind)
    LR(0x2953, 0x2952, to_bar("harp_up"))
    LR(0x2957, 0x2956, to_bar("harp_dn"))
    UD(0x2954, 0x2955, to_bar("harp_dn"))
    UD(0x2958, 0x2959, to_bar("harp_up"))
    LR(0x295B, 0x295A, from_bar("harp_up"))
    LR(0x295F, 0x295E, from_bar("harp_dn"))
    UD(0x295C, 0x295D, from_bar("harp_dn"))
    UD(0x2960, 0x2961, from_bar("harp_up"))
    # pairs with the barbs outside, spaced like the equilibrium arrows
    EH, EO = 400, 150
    r_up, r_dn = harp("harp_up", hh=EH), harp("harp_dn", hh=EH)
    l_up, l_dn = r_up.flipx(ADV / 2), r_dn.flipx(ADV / 2)
    out_r = r_up.t(0, EO) | r_dn.t(0, -EO)
    LR(0x2964, 0x2962, out_r)
    UD(0x2963, 0x2965, out_r)
    UD(0x296E, None, r_up.t(0, EO) | l_dn.t(0, -EO))
    UD(0x296F, None, l_up.t(0, EO) | r_dn.t(0, -EO))
    dash = hbar(X0, X1, 0, SW)
    H(0x296A, l_up.t(0, EO) | dash.t(0, -EO))
    H(0x296B, dash.t(0, EO) | l_dn.t(0, -EO))
    H(0x296C, r_up.t(0, EO) | dash.t(0, -EO))
    H(0x296D, dash.t(0, EO) | r_dn.t(0, -EO))
    # pairs with one barb between the shafts
    IH, IO = 340, 255
    ru, rd = harp("harp_up", hh=IH), harp("harp_dn", hh=IH)
    lu, ld = ru.flipx(ADV / 2), rd.flipx(ADV / 2)
    H(0x2966, vcentre(lu.t(0, IO) | ru.t(0, -IO)))
    H(0x2967, vcentre(ld.t(0, IO) | rd.t(0, -IO)))
    H(0x2968, vcentre(ru.t(0, IO) | lu.t(0, -IO)))
    H(0x2969, vcentre(rd.t(0, IO) | ld.t(0, -IO)))

    # --- arrows with relations ----------------------------------------------------------------------------------------------------
    RX, LX = 700, ADV - 700                    # centre of the shaft clear of the head
    Y1, Y2 = 310, 545
    til = small_tilde()
    rtil = til.flipx(0)
    eq = small_equals()
    above = lambda arrow, mark, x: vcentre(arrow | mark.t(x, Y1 if mark is not eq else 83 + 95 + 183))
    below = lambda arrow, mark, x: vcentre(arrow | mark.t(x, -Y1))
    below2 = lambda arrow, mark, x: vcentre(arrow | mark.t(x, -Y1) | mark.t(x, -Y2))
    H(0x2971, above(right, eq, RX))
    H(0x2B40, above(left, eq, LX))
    H(0x2972, above(right, til, RX))
    H(0x2B49, above(left, til, LX))
    H(0x2B47, above(right, rtil, RX))
    H(0x2B41, above(left, rtil, LX))
    H(0x2974, below(right, til, RX))
    H(0x2973, below(left, til, LX))
    H(0x2B4C, below(right, rtil, RX))
    H(0x2B4B, below(left, rtil, LX))
    H(0x2975, below2(right, til, RX))
    H(0x2B4A, below2(left, til, LX))
    H(0x2B48, below2(right, rtil, RX))
    H(0x2B42, below2(left, rtil, LX))
    # an arrow through a relation sign
    LR(0x2B43, 0x2977, right | less(X0, X0 + 640, 0, 430, 160, 60).flipx(X0 + 320))
    LR(0x2B44, 0x297A, right | subset(X0, X0 + 660, 0, 410, SW).flipx(X0 + 330))
    # a relation sign over a small arrow, laid out like Inter's less-or-equal
    OL, OR_, OADV = 206, 1150, 1355
    sa = single(OL, OR_, hh=270, w=150, wa=150)
    def over(sign, half, arrow):
        total = 2 * half + 95 + 540
        bottom = -total / 2
        return (sign(bottom + 540 + 95 + half) | arrow.t(0, bottom + 270)).t(0, A)
    lt = over(lambda yc: less(OL, OR_, yc, 395, 170, 63), 395, sa.flipx(OADV / 2))
    add(0x2976, lt, OADV)
    add(0x2978, lt.flipx(OADV / 2), OADV)
    sb = over(lambda yc: subset(OL, OR_, yc, 390, SW), 390, sa)
    add(0x2979, sb, OADV)
    add(0x297B, sb.flipx(OADV / 2), OADV)

    # --- fish tails --------------------------------------------------------------------------------------------------------------------
    fr = 215
    fx = X1 - 300 - fr - SW / 2
    bowl = arc(fx, fr, fr, fr, -90, 90, SW) | rect(fx - 210, 2 * fr - SW / 2, fx + 1, 2 * fr + SW / 2)
    fish = hbar(X0, fx + 1, 0, SW) | bowl | bowl.flipy(0)
    LR(0x297D, 0x297C, fish, ADV - 300)
    UD(0x297E, 0x297F, fish)

    # --- long squiggle, mirrored ---------------------------------------------------------------------------------------------------------
    g = B.glyph("uni27FF")
    add(0x2B33, g.shape.flipx(g.width / 2), g.width)
