"""The rest of Mathematical Operators, Miscellaneous Mathematical Symbols-A and -B: element-of
variants, angles, circled / boxed / triangle compounds, z-notation and other rare fences,
error-bar marks, double and triple plus."""
import math

from fontTools.misc.transform import Transform

from . import delimiters as DL
from .arrows import single
from .core import AXIS, OPL, OPR, OPW, SW
from .geom import BIG, Shape, arc, curve, dot, ellipse, hbar, line, poly, polyline, rect, ring, vbar
from .kit import (CX, DOT_R, EQ_OFF, LAT, LAT_ADV, NEG_SLOPE, STACK_GAP, SUB_ADV, SUB_CX, SUB_H, SUB_X1, TRI_OFF, boxed,
                  centre_on, circled, cup, diamond, equals, less, negate, slash, sqsubset, subset, triangle, understack,
                  vee, wedge_sym)

A = AXIS
CW = 150            # stroke of compound signs (circled, boxed, triangles), as in operators.py
TEXT_H, DISP_H, DISP_W = 1760, 3000, 212     # n-ary operator sizes, as in bigops.py


# --- helpers -----------------------------------------------------------------------------------
from . import geom as GEOM

def inset(pts, w):
    """Vertices of a convex polygon moved inward by w."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        lines.append(((ax - dy / L * sign * w, ay + dx / L * sign * w), (dx, dy)))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        det = d[0] * e[1] - d[1] * e[0]
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / det
        out.append((p[0] + d[0] * t, p[1] + d[1] * t))
    return out


def outline(pts, w):
    """Convex polygon drawn as an outline of thickness w (inside the polygon)."""
    return poly(pts) - poly(inset(pts, w))


def arcsegs(cx, cy, r, a0, a1):
    """Cubic skeleton of a circular arc from angle a0 to a1 (degrees; a1 < a0 runs clockwise)."""
    n = max(1, int(math.ceil(abs(a1 - a0) / 90)))
    segs = []
    for i in range(n):
        ta = math.radians(a0 + (a1 - a0) * i / n)
        tb = math.radians(a0 + (a1 - a0) * (i + 1) / n)
        k = 4 / 3 * math.tan((tb - ta) / 4)
        p0 = (cx + r * math.cos(ta), cy + r * math.sin(ta))
        p3 = (cx + r * math.cos(tb), cy + r * math.sin(tb))
        p1 = (p0[0] - k * r * math.sin(ta), p0[1] + k * r * math.cos(ta))
        p2 = (p3[0] + k * r * math.sin(tb), p3[1] - k * r * math.cos(tb))
        segs.append((p0, p1, p2, p3))
    return segs


def tri_pts(x0, x1, y0, up=True):
    """Equilateral triangle on the base x0..x1 at y0."""
    h = (x1 - x0) * math.sqrt(3) / 2
    return [(x0, y0), (x1, y0), ((x0 + x1) / 2, y0 + h)] if up else [(x0, y0 + h), ((x0 + x1) / 2, y0), (x1, y0 + h)]


def placed(sh, lsb=190, rsb=None, cy=None, y0=None):
    """Shift a shape to the given left bearing (and vertical centre or bottom); returns (shape, advance)."""
    rsb = lsb if rsb is None else rsb
    b = sh.bounds
    dy = 0
    if cy is not None:
        dy = cy - (b[1] + b[3]) / 2
    if y0 is not None:
        dy = y0 - b[1]
    return sh.t(lsb - b[0], dy), round(b[2] - b[0] + lsb + rsb)


def build(B):
    def add(cp, shape, width):
        return B.add(B.uname(cp), shape, width, cp)

    def put(cp, sh, lsb=190, rsb=None, cy=None, y0=None):
        s, adv = placed(sh, lsb, rsb, cy, y0)
        return add(cp, s, adv)

    def pair(cl, cr, shape, width):
        add(cl, shape, width)
        add(cr, shape.flipx(width / 2), width)

    plus, minus, times = B.shape("plus"), B.shape("minus"), B.shape("multiply")
    til0 = centre_on(B.shape("asciitilde"), CX, 0)
    sb = B.src("sb")

    def small_s(k=0.42):
        return sb.shape("s").scale(k)

    # =========================================================================================
    # Mathematical Operators (U+2200-22FF): the remaining signs
    # =========================================================================================
    # inverted lazy s: two lobes joined by a falling diagonal, open at lower left and upper right
    r = 205
    d = 2 * math.sqrt(2) * r
    cl, cr = 226 + SW / 2 + r, 226 + SW / 2 + r + d
    lazy = curve(arcsegs(cl, A, r, -70, -315) + [((cl + r * math.cos(math.radians(45)), A + r * math.sin(math.radians(45))),
                                                  (cr - r * math.cos(math.radians(45)), A - r * math.sin(math.radians(45))))]
                 + arcsegs(cr, A, r, 225, 470), SW)
    add(0x223E, lazy, round(cr + r + SW / 2 + 226))
    # sine wave: one full period
    x0, x1, amp = OPL + 45, OPR - 45, 330
    st = (x1 - x0) / 2
    sine = curve([((x0, A), (x0 + st * 0.3642, A + amp * 1.333), (x0 + st * (1 - 0.3642), A + amp * 1.333), (x0 + st, A)),
                  ((x0 + st, A), (x0 + st * 1.3642, A - amp * 1.333), (x1 - st * 0.3642, A - amp * 1.333), (x1, A))], SW)
    add(0x223F, sine, OPW)
    add(0x226D, negate(B.shape("uni224D"), CX), OPW)
    # multiset: union with a left arrow inside
    lx0, lx1, ly0, ly1 = LAT
    cm = (lx0 + lx1) / 2
    add(0x228C, cup(*LAT) | single(-285, 285, hh=240, w=140, wa=125).flipx(0).t(cm, A + 120), LAT_ADV)
    # precedes / succeeds under relation: the precedes sign with curled ends
    def curl(sgn):
        segs = [((OPL - 30, A), (OPL + 430, A + sgn * 10), (OPL + 760, A + sgn * 90), (OPL + 860, A + sgn * 270))]
        cxr = OPL + 860 - 145
        segs += arcsegs(cxr, A + sgn * 270, 145, 0, sgn * 205)
        return curve(segs, SW, 135)
    pru = (curl(1) | curl(-1) | rect(OPL - 30, A - SW / 2, OPL + 60, A + SW / 2)) & rect(OPL, -BIG, BIG, BIG)
    pair(0x22B0, 0x22B1, pru, round(pru.bounds[2] + OPL))
    # hermitian conjugate: a plus with the centre taken out
    add(0x22B9, plus - rect(CX - 185, A - 185, CX + 185, A + 185), OPW)
    # intercalate: a narrow down tack
    add(0x22BA, vbar(576, A - SUB_H, A + SUB_H, 172) | hbar(226, 926, A + SUB_H - SW / 2, SW), 1152)

    # angles (measurements of the existing angle signs in misc.py)
    ax0, ax1, ay0, ay1 = 190, 1250, 0, 1040
    AADV = ax1 + 190
    V = (ax0 + 120, ay0 + SW / 2)

    def ang(top=ay1):
        """The angle sign of misc.py; a lower top gives a more acute angle of the same width."""
        def draw(dx):
            return polyline([(ax1 - 60, top + 40), (V[0] + dx, V[1]), (ax1 + 400, V[1])], SW, miter_limit=20) & rect(-BIG, ay0, ax1, top)
        return draw(126 - draw(0).bounds[0])          # the point of the vertex stays where the angle sign has it

    angle0 = B.shape("uni2220")
    rangle = rect(190, 0, 190 + SW, 1040) | rect(190, 0, 1230, SW)
    RADV = 1420
    add(0x22BE, rangle | arc(190 + SW / 2, SW / 2, 600, 600, 0, 90, 140), RADV)
    add(0x22BF, outline([(190, 0), (1250, 0), (1250, 1040)], CW), AADV)

    add(0x22C7, B.shape("divide") | times, OPW)
    VH = 620
    add(0x22D5, equals() | vbar(CX - 190, A - VH, A + VH, 160) | vbar(CX + 190, A - VH, A + VH, 160), OPW)
    for cp, base, off in ((0x22EA, "uni22B2", 30), (0x22EB, "uni22B3", -30), (0x22EC, "uni22B4", 30), (0x22ED, "uni22B5", -30)):
        g = B.glyph(base)
        b = g.bounds
        add(cp, negate(g.shape, (b[0] + b[2]) / 2 + off), g.width)

    # element-of variants
    SCX = SUB_CX
    el = subset(mid=True)
    elf = lambda x0, x1, yc, H: subset(x0, x1, yc, H, mid=True)
    sm = subset(180, 820, A, 330, 150, mid=True)
    SMADV = 1000
    ext = 210
    pair(0x22F2, 0x22FA, subset(OPL + ext, SUB_X1 + ext, mid=True) | hbar(OPL, OPL + ext + SW, A, SW), SUB_ADV + ext)
    pair(0x22F3, 0x22FB, el | vbar(SUB_X1 - SW / 2, A - 255, A + 255, SW), SUB_ADV)
    pair(0x22F4, 0x22FC, sm | vbar(820 - 60, A - 125, A + 125, 120), SMADV)
    add(0x22F5, el | dot(SCX, A + SUB_H + 95 + DOT_R, DOT_R), SUB_ADV)
    pair(0x22F6, 0x22FD, understack(elf, "bar", SUB_H, flip=True), SUB_ADV)
    pair(0x22F7, 0x22FE, (sm | hbar(180, 820, A + 330 + 100 + 75, 150)).t(0, -125), SMADV)    # centred as a whole
    add(0x22F8, understack(elf, "bar", SUB_H), SUB_ADV)
    pitch = (2 * SUB_H - SW) / 3
    add(0x22F9, subset() | hbar(OPL + SW / 2, SUB_X1, A + pitch / 2, SW) | hbar(OPL + SW / 2, SUB_X1, A - pitch / 2, SW), SUB_ADV)
    add(0x22FF, sqsubset() | hbar(OPL, SUB_X1, A, SW), SUB_ADV)

    # =========================================================================================
    # Miscellaneous Mathematical Symbols-A (U+27C0-27EF)
    # =========================================================================================
    # three-dimensional angle: a right angle with a diagonal from the corner
    c0 = (190 + SW / 2, SW / 2)
    diag3 = line(c0, (c0[0] + 900, c0[1] + 900), CW) & rect(190, 0, 1130, 960)
    add(0x27C0, rangle | diag3, RADV)
    # triangles
    T0, T1 = 190, 1430
    TADV = T0 + T1
    TCX = (T0 + T1) / 2
    tpts = tri_pts(T0, T1, 0)
    TH_ = tpts[2][1]
    tri = outline(tpts, CW)
    big = tri_pts(T0, T0 + 1460, -60)
    bcx = T0 + 730
    cyc = -60 + 1460 * math.sqrt(3) / 6
    inner = tri_pts(bcx - 300, bcx + 300, cyc - 600 * math.sqrt(3) / 6)
    add(0x27C1, outline(big, CW) | outline(inner, 120), T0 * 2 + 1460)
    # open subset / superset
    pair(0x27C3, 0x27C4, subset() | ring(SCX + 150, A, 165, None, 130), SUB_ADV)
    # or / and with a dot
    add(0x27C7, vee(*LAT) | dot(cm, A + 230, DOT_R), LAT_ADV)
    add(0x27D1, wedge_sym(*LAT) | dot(cm, A - 230, DOT_R), LAT_ADV)
    # reverse solidus preceding subset, superset preceding solidus
    bs = poly([(OPL, A + 680), (OPL + 165, A + 680), (OPL + 165 + 250, A - 680), (OPL + 250, A - 680)])
    shift = 250 + 165 + 60
    pair(0x27C8, 0x27C9, bs | subset(OPL + shift, SUB_X1 + shift), SUB_ADV + shift)
    # rising / falling diagonal
    dg = line((OPL + 117, A - 480), (OPL + 117 + 960, A + 480), SW, "h")
    pair(0x27CB, 0x27CD, dg, round(dg.bounds[2] + OPL))
    # diamond with a dot
    DR = 520
    add(0x27D0, diamond(190 + DR, A, DR, DR, CW) | dot(190 + DR, A, DOT_R), 380 + 2 * DR)
    # element of opening upwards
    add(0x27D2, cup(*LAT) | vbar(cm, ly0 + SW / 2, ly1, SW), LAT_ADV)
    # pullback / pushout: a corner with a dot
    q0, q1, qy0, qy1 = OPL, OPL + 780, A - 390, A + 390
    pull = rect(q1 - SW, qy0, q1, qy1) | rect(q0, qy0, q1, qy0 + SW) | dot((q0 + q1 - SW) / 2, (qy0 + SW + qy1) / 2, DOT_R)
    add(0x27D3, pull, q0 + q1)
    add(0x27D4, pull.rot(180, ((q0 + q1) / 2, A)), q0 + q1)
    # outer joins: the bowtie with short bars at the open corners
    bow = B.shape("uni22C8")
    bb = bow.bounds
    tk = 230
    ticks = hbar(bb[0] - tk, bb[0] + 10, bb[3] - CW / 2, CW) | hbar(bb[0] - tk, bb[0] + 10, bb[1] + CW / 2, CW)
    lj = (bow | ticks).t(tk, 0)
    add(0x27D5, lj, OPW + tk)
    add(0x27D6, lj.flipx((OPW + tk) / 2), OPW + tk)
    add(0x27D7, (bow | ticks | ticks.flipx((bb[0] + bb[2]) / 2)).t(tk, 0), OPW + 2 * tk)
    # large up / down tack, with display sizes
    def nary(cp, draw, wd_text, lsb=170):
        name = B.uname(cp)
        for suffix, h, w, k in (("", TEXT_H, 172, 1.0), (".dp", DISP_H, DISP_W, DISP_H / TEXT_H)):
            wd = wd_text * k
            l = lsb * (1 + (k - 1) * 0.6)
            sh = draw(l, l + wd, A - h / 2, A + h / 2, w)
            adv = round(wd + 2 * l)
            if suffix:
                B.add(name + ".dp", sh, adv)
                B.vvar[name] = [name, name + ".dp"]
                B.extended.add(name + ".dp")
            else:
                B.add(name, sh, adv, cp)
    nary(0x27D8, lambda x0, x1, y0, y1, w: vbar((x0 + x1) / 2, y0, y1, w * 1.04) | rect(x0, y0, x1, y0 + w), 1360)
    nary(0x27D9, lambda x0, x1, y0, y1, w: vbar((x0 + x1) / 2, y0, y1, w * 1.04) | rect(x0, y1 - w, x1, y1), 1360)
    # turnstile family (dimensions of the existing turnstiles in relations.py)
    TT0, TT1, TTH = 226, 1190, SUB_H
    stem = lambda x: vbar(x, A - TTH, A + TTH, 172)
    hb = lambda xa, xb, y=A: hbar(xa, xb, y, SW)
    arm = 560
    s1, s2 = TT0 + arm + 86, TT0 + arm + 86 + 330
    xe = s2 + 86 + arm
    add(0x27DA, stem(s1) | stem(s2) | hb(TT0, s1, A + EQ_OFF) | hb(TT0, s1, A - EQ_OFF) | hb(s2, xe, A + EQ_OFF) | hb(s2, xe, A - EQ_OFF), xe + TT0)
    add(0x27DB, stem(s1) | stem(s2) | hb(TT0, s1) | hb(s2, xe), xe + TT0)
    longt = stem(TT0 + 86) | hb(TT0, TT0 + 1640)
    pair(0x27DD, 0x27DE, longt, TT0 * 2 + 1640)
    # up tack with a circle above
    ccx = 226 + 290
    add(0x27DF, hbar(226, 226 + 580, CW / 2, CW) | vbar(ccx, 0, 960, CW) | ring(ccx, 1150, 190, None, 140), 452 + 580)
    # lozenge divided by a rule
    lrx, lry = 430, 680
    loz = diamond(190 + lrx, A, lrx, lry, CW)
    add(0x27E0, loz | (hbar(190, 190 + 2 * lrx, A, CW) & diamond(190 + lrx, A, lrx, lry)), 380 + 2 * lrx)
    # concave-sided diamond, alone and with ticks; square with ticks
    def concave(R, cx, cy, extra=0.0):
        dd = 2.2 * R
        rho = math.hypot(dd - R, dd) + extra
        s = rect(cx - R, cy - R, cx + R, cy + R)
        for sx in (-1, 1):
            for sy in (-1, 1):
                s = s - dot(cx + sx * dd, cy + sy * dd, rho)
        return s
    CR = 520
    def cdia(cx):
        return concave(CR, cx, A) - concave(CR, cx, A, CW)
    tick = 190
    add(0x27E1, cdia(190 + CR), 380 + 2 * CR)
    ctl = cdia(190 + tick + CR) | hbar(190, 190 + tick + 150, A, CW)
    pair(0x27E2, 0x27E3, ctl, 380 + tick + 2 * CR)
    SQ = 450
    sql = boxed(Shape(), SQ, CW, 190 + tick + SQ, A) | hbar(190, 190 + tick + 5, A, CW)
    pair(0x27E4, 0x27E5, sql, 380 + tick + 2 * SQ)

    # =========================================================================================
    # Miscellaneous Mathematical Symbols-B (U+2980-29FF)
    # =========================================================================================
    add(0x2981, dot(170 + 250, A, 250), 340 + 500)                                   # z notation spot
    add(0x2982, ring(170 + 172, A + 265, 120, None, 105) | ring(170 + 172, A - 265, 120, None, 105), 340 + 344)
    add(0x2999, dot(300, A - 660, 120) | dot(300, A - 220, 120) | dot(300, A + 220, 120) | dot(300, A + 660, 120), 600)
    def zig(x, ya, yb, n, amp, w, first=1):
        pts = [(x + (first if i % 2 == 0 else -first) * amp, ya + (yb - ya) * i / n) for i in range(n + 1)]
        return polyline(pts, w, miter_limit=10)
    add(0x299A, zig(320, A - 780, A + 780, 8, 95, 140), 640)

    # --- angles -----------------------------------------------------------------------------
    add(0x299B, B.shape("uni2221").flipx(AADV / 2), AADV)
    add(0x299C, rangle | (boxed(Shape(), 235, 140, 190 + 235 + 0, 235) & rect(190 + SW / 2, SW / 2, BIG, BIG)), RADV)
    add(0x299D, rangle | arc(190 + SW / 2, SW / 2, 600, 600, 0, 90, 140) | dot(190 + SW / 2 + 285, SW / 2 + 285, 100), RADV)
    ss = small_s(0.34)
    add(0x299E, angle0 | centre_on(ss, 1075, SW + 55 + 0.34 * 1150 / 2), AADV)
    add(0x299F, ang(top=560), AADV)
    sph = B.shape("uni2222")
    add(0x29A0, sph.flipx(AADV / 2), AADV)
    put(0x29A1, sph.rot(90), y0=0)
    acy = (ay0 + ay1) / 2
    add(0x29A2, angle0.rot(180, (AADV / 2, acy)), AADV)
    add(0x29A3, angle0.flipx(AADV / 2), AADV)
    ub_gap = STACK_GAP
    aub = ang().t(0, SW + ub_gap) | hbar(angle0.bounds[0], ax1, SW / 2, SW)
    aub = aub.t(0, -150)
    pair(0x29A4, 0x29A5, aub, AADV)
    wd = polyline([(300, A + 250), (590, A - 120), (1130, A - 120)], SW, miter_limit=20) & rect(OPL, -BIG, 1130, BIG)
    add(0x29A6, wd, OPW)
    add(0x29A7, wd.flipy(A), OPW)
    # measured angles whose open arm ends in an arrow
    th = math.radians(45)
    mid = (V[0] + 200 * math.cos(th), V[1] + 200 * math.sin(th))
    ma = (polyline([mid, V, (ax1 + 400, V[1])], SW, miter_limit=20) & rect(ax0 - 200, ay0, ax1 - 40, BIG)) \
        | single(100, 1190, hh=255, w=SW, wa=140).rot(45).t(*V) | arc(V[0], V[1], 540, 540, -12, 57, 135)
    T_ = Transform
    forms = {0x29A8: ma, 0x29A9: ma.flipx(0), 0x29AA: ma.flipy(0), 0x29AB: ma.rot(180),
             0x29AC: ma.transform(T_(0, 1, 1, 0, 0, 0)), 0x29AD: ma.transform(T_(0, 1, 1, 0, 0, 0)).flipx(0),
             0x29AE: ma.transform(T_(0, 1, 1, 0, 0, 0)).flipy(0), 0x29AF: ma.transform(T_(0, 1, 1, 0, 0, 0)).rot(180)}
    for cp, sh in forms.items():
        put(cp, sh, cy=520)

    # --- empty-set variants --------------------------------------------------------------------
    es = B.shape("emptyset")
    EADV = B.width("emptyset")
    ecx, etop = 703, 1132
    add(0x29B0, es.flipx(ecx).t(EADV / 2 - ecx, 0), EADV)
    add(0x29B1, es | hbar(ecx - 400, ecx + 400, etop + 150 + 75, 150), EADV)
    add(0x29B2, es | ring(ecx, etop + 90 + 165, 110, None, 110), EADV)
    sarr = single(-390, 390, hh=195, w=120, wa=110)
    add(0x29B3, es | sarr.t(ecx, etop + 80 + 195), EADV)
    add(0x29B4, es | sarr.flipx(0).t(ecx, etop + 80 + 195), EADV)

    # --- circled signs (ring of the circled operators in operators.py) -------------------------
    R, cadv = 600, 1500
    c = cadv / 2
    ringo = lambda: circled(Shape(), R, CW, c, A)
    def circ(cp, inner):
        add(cp, circled(inner, R, CW, c, A), cadv)
    over = 200
    add(0x29B5, (ringo() | hbar(c - R - over, c + R + over, A, CW)).t(over, 0), cadv + 2 * over)
    circ(0x29B7, vbar(c - 150, A - 310, A + 310, CW) | vbar(c + 150, A - 310, A + 310, CW))
    circ(0x29B9, vbar(c, A - 270, A + 290, CW) | hbar(c - 300, c + 300, A - 270 + CW / 2, CW))
    circ(0x29BA, hbar(c - R, c + R, A, CW) | vbar(c, A, A + R, CW))
    xx = (hbar(c - R - 210, c + R + 210, A, CW) | vbar(c, A - R - 210, A + R + 210, CW)).rot(45, (c, A))
    add(0x29BB, (ringo() | xx), cadv)
    circ(0x29BC, hbar(c - 360, c + 360, A, 135).rot(45, (c, A)) | dot(c - 190, A + 190, 92) | dot(c + 190, A - 190, 92))
    up = single(-R - 250, R + 370, hh=255, w=CW, wa=135).rot(90).t(c, A)
    add(0x29BD, ringo() | up, cadv)
    circ(0x29BE, ring(c, A, 215, None, 130))
    circ(0x29BF, dot(c, A, 270))
    circ(0x29C0, less(c - 350, c + 270, A, 330, CW, 55))
    circ(0x29C1, less(c - 350, c + 270, A, 330, CW, 55).flipx(c))
    sr = 105
    add(0x29C2, ringo() | ring(c + R + 50 + sr + 50, A, sr, None, 100), round(c + R + 50 + 2 * sr + 100 + 150))
    add(0x29C3, ringo() | hbar(c + R - 20, c + R + 250, A + 105, 110) | hbar(c + R - 20, c + R + 250, A - 105, 110), round(c + R + 250 + 150))

    # --- boxed signs (box of the boxed operators) --------------------------------------------
    H, badv = 530, 1400
    bc = badv / 2
    def box(cp, inner):
        add(cp, boxed(inner, H, CW, bc, A), badv)
    box(0x29C4, line((bc - H, A - H), (bc + H, A + H), CW, "square"))
    box(0x29C5, line((bc - H, A + H), (bc + H, A - H), CW, "square"))
    box(0x29C6, centre_on(B.shape("asterisk"), bc, A).scale(0.82, origin=(bc, A)))
    box(0x29C7, ring(bc, A, 200, None, 125))
    box(0x29C8, boxed(Shape(), 250, 125, bc, A))
    side, offs = 400, 290
    b1 = boxed(Shape(), side, CW, 0, 0)
    put(0x29C9, b1.t(-offs / 2, offs / 2) | b1.t(offs / 2, -offs / 2), lsb=170, cy=A)

    # --- triangle compounds ---------------------------------------------------------------------
    add(0x29CA, tri | dot(TCX, TH_ + 90 + DOT_R, DOT_R), TADV)
    lift = CW + STACK_GAP
    add(0x29CB, tri.t(0, lift - 140) | hbar(T0, T1, CW / 2 - 140, CW), TADV)
    add(0x29CC, tri | centre_on(small_s(0.4), TCX, TH_ * 0.31), TADV)
    serif = 150
    add(0x29CD, (tri | hbar(T0 - serif, T1 + serif, CW / 2, CW)).t(serif, 0), TADV + 2 * serif)
    fl = lambda d: triangle(OPL, 1130, 0, 490, 120, d)
    add(0x29CE, fl("right").t(0, A + 55) | fl("left").t(0, A - 55 - 490), OPW)
    tl = B.shape("uni22B2")
    tb = tl.bounds
    lb = tl | vbar(tb[2] + 140 + SW / 2, tb[1], tb[3], SW)
    lbadv = round(tb[2] + 140 + SW + 226)
    pair(0x29CF, 0x29D0, lb, lbadv)
    # bowties and times with black halves
    bcx_, bcy = (bb[0] + bb[2]) / 2, A
    lhalf = poly([(bb[0], bb[1]), (bb[0], bb[3]), (bcx_, bcy)])
    add(0x29D1, bow | lhalf, OPW)
    add(0x29D2, bow | lhalf.flipx(bcx_), OPW)
    add(0x29D3, bow | lhalf | lhalf.flipx(bcx_), OPW)
    xb = times.bounds
    xcut = xb[0] + 116                      # where the outer edges of the left arms reach the top and bottom
    half = (xb[3] - xb[1]) / 2
    lft = ((times & rect(xcut, -BIG, BIG, BIG)) | poly([(xcut, xb[1]), (xcut, xb[3]), (xcut + half, (xb[1] + xb[3]) / 2)])).t(-116, 0)
    pair(0x29D4, 0x29D5, lft, OPW - 116)
    # hourglasses
    hx0, hx1, hy0, hy1 = 226, 226 + 800, A - 520, A + 520
    hcx = (hx0 + hx1) / 2
    hk = CW / 2 * math.hypot(hcx - hx0, hy1 - A) / (hcx - hx0)        # so that the side strokes cross on the axis
    htop = [(hx0, hy1), (hx1, hy1), (hcx, A - hk)]
    hbot = [(hx0, hy0), (hcx, A + hk), (hx1, hy0)]
    add(0x29D6, outline(htop, CW) | outline(hbot, CW), hx0 + hx1)
    add(0x29D7, poly(htop) | poly(hbot), hx0 + hx1)

    # --- infinity variants ------------------------------------------------------------------------
    inf = B.shape("infinity")
    IADV = B.width("infinity")
    ib = inf.bounds
    icx, icy = (ib[0] + ib[2]) / 2, (ib[1] + ib[3]) / 2
    rcx = 1409
    gapw = poly([(rcx, icy)] + [(rcx + 900 * math.cos(math.radians(a)), icy + 900 * math.sin(math.radians(a))) for a in (-64, -40, -8)])
    add(0x29DC, inf - gapw, IADV)
    tie = curve([((511, ib[3] - 60), (640, ib[3] + 270), (1280, ib[3] + 270), (1409, ib[3] - 60))], 140)
    add(0x29DD, inf | tie, IADV)
    add(0x29DE, inf | vbar(icx, ib[1] - 190, ib[3] + 190, CW), IADV)
    # double-ended multimap
    ro = 215 + CW / 2
    xa = 226 + ro
    xbm = xa + 2 * 215 + 760
    add(0x29DF, ring(xa, A, 215, None, CW) | hbar(xa + 215, xbm - 215, A, SW) | ring(xbm, A, 215, None, CW), round(xbm + ro + 226))
    # square with contoured outline
    lx, ly, ls, th_, sh_ = 300, A - 470, 940, 125, 100
    lap = poly([(lx - sh_, ly + sh_), (lx, ly), (lx + ls, ly), (lx + ls, ly + ls), (lx + ls - sh_, ly + ls + sh_), (lx - sh_, ly + ls + sh_)]) \
        - rect(lx + th_, ly + th_, lx + ls - th_, ly + ls - th_)
    add(0x29E0, lap, lx - sh_ + lx + ls + 0)
    # increases as: right triangle over a bar, centred on the axis
    th3 = 700
    tot = th3 + STACK_GAP + SW
    yb = A - tot / 2
    add(0x29E1, outline([(OPL, yb + SW + STACK_GAP), (OPR, yb + SW + STACK_GAP), (OPR, yb + tot)], 128) | hbar(OPL, OPR, yb + SW / 2, SW), OPW)
    # shuffle product
    sx0, sx1, sy0, sy1 = 228, 1268, A - 450, A + 450
    add(0x29E2, rect(sx0, sy0, sx1, sy0 + SW) | vbar(sx0 + SW / 2, sy0, sy1, SW) | vbar((sx0 + sx1) / 2, sy0, sy1, SW) | vbar(sx1 - SW / 2, sy0, sy1, SW), LAT_ADV)
    # equals / identical with slanted parallel
    par = lambda lo, hi: slash(lo, hi, CX - 165, A, w=150) | slash(lo, hi, CX + 165, A, w=150)
    add(0x29E3, equals() | par(46, 1118), OPW)
    stil = til0.scale(0.62, origin=(CX, 0)).t(110, 1118 + 60 + 0.62 * 190)
    add(0x29E4, equals() | par(46, 1118) | stil, OPW)
    add(0x29E5, B.shape("uni2261") | par(-50, 1216), OPW)
    # gleich stark, thermodynamic
    GH = 520
    add(0x29E6, vbar(OPL + SW / 2, A - GH, A + GH, SW) | vbar(OPR - SW / 2, A - GH, A + GH, SW) | equals(), OPW)
    add(0x29E7, vbar(226 + 290, A - 520, A + 520, SW) | hbar(226, 226 + 580, A + 170, SW) | hbar(226, 226 + 580, A - 170, SW), 452 + 580)
    # down-pointing triangles with a black half
    dpts = tri_pts(T0, T1, 0, up=False)
    dtri = outline(dpts, 130)
    lblk = poly([dpts[0], dpts[1], (TCX, TH_)])
    add(0x29E8, dtri | lblk, TADV)
    add(0x29E9, dtri | lblk.flipx(TCX), TADV)
    # shapes with a down arrow
    darrow = lambda cx, ytop, ybot: single(-ytop, -ybot, hh=250, w=CW, wa=135).rot(-90).t(cx, 0)
    dr = 500
    dcx = 190 + dr
    dcy = 1330 - dr
    add(0x29EA, diamond(dcx, dcy, dr, dr) | darrow(dcx, dcy - dr + 60, -330), 380 + 2 * dr)
    add(0x29EB, diamond(564, 745, 482, 745), 1128)                                   # black lozenge, the size of Inter's white one
    cr_ = 470
    ccx_ = 190 + cr_
    ccy = 1330 - cr_
    add(0x29EC, ring(ccx_, ccy, cr_ - CW / 2, None, CW) | darrow(ccx_, ccy - cr_ + CW / 2, -330), 380 + 2 * cr_)
    add(0x29ED, dot(ccx_, ccy, cr_) | darrow(ccx_, ccy - cr_ + 60, -330), 380 + 2 * cr_)
    # error-barred marks
    er, ew, wh, capw = 340, 140, 300, 250
    ecx_ = 190 + 400
    def errbar(cp, mark, hole):
        bars = vbar(ecx_, A - er - wh, A + er + wh, ew) | hbar(ecx_ - capw, ecx_ + capw, A + er + wh - ew / 2, ew) \
            | hbar(ecx_ - capw, ecx_ + capw, A - er - wh + ew / 2, ew)
        sh = (bars - hole) | mark if hole is not None else bars | mark
        add(cp, sh, 2 * ecx_)
    sqo = rect(ecx_ - er, A - er, ecx_ + er, A + er)
    errbar(0x29EE, sqo - rect(ecx_ - er + ew, A - er + ew, ecx_ + er - ew, A + er - ew), sqo)
    errbar(0x29EF, sqo, None)
    dmr = 400
    errbar(0x29F0, diamond(ecx_, A, dmr, dmr, ew), diamond(ecx_, A, dmr, dmr))
    errbar(0x29F1, diamond(ecx_, A, dmr, dmr), None)
    errbar(0x29F2, ring(ecx_, A, er + 20 - ew / 2, None, ew), dot(ecx_, A, er + 20))
    errbar(0x29F3, dot(ecx_, A, er + 20), None)
    # rule-delayed: a colon before an arrow
    arr = B.shape("uni2192")
    ARW = B.width("uni2192")
    add(0x29F4, dot(300, A + EQ_OFF, 125) | dot(300, A - EQ_OFF, 125) | arr.t(330, 0), ARW + 330)
    # solidi
    def sol(x, ya, yb, dx, w=165):
        return poly([(x, ya), (x + w, ya), (x + w + dx, yb), (x + dx, yb)])
    rs = sol(226, A - 700, A + 700, 430).flipx(226 + (430 + 165) / 2)
    add(0x29F5, rs, 452 + 595)
    fs = sol(226, A - 620, A + 620, 400)
    topc = 226 + 400 + 82
    add(0x29F6, fs | hbar(topc - 290, topc + 290, A + 620 + STACK_GAP + CW / 2, CW), round(topc + 290 + 226))
    rs2 = sol(226 + 90, A - 620, A + 620, 400).flipx(226 + 90 + 565 / 2)
    add(0x29F7, rs2 | hbar(226, 226 + 745, A, SW), 452 + 745)
    def bigsol(x0, x1, y0, y1, w):
        k = math.hypot(x1 - x0 - w, y1 - y0) / (y1 - y0)
        return poly([(x0, y0), (x0 + w * k, y0), (x1, y1), (x1 - w * k, y1)])
    nary(0x29F8, bigsol, 780, lsb=150)
    nary(0x29F9, lambda x0, x1, y0, y1, w: bigsol(x0, x1, y0, y1, w).flipx((x0 + x1) / 2), 780, lsb=150)
    # double and triple plus: Inter's plus with two or three uprights on one bar
    px = [p for _, pts in B.glyph("plus").ops for p in pts]
    pxs, pys = sorted({p[0] for p in px}), sorted({p[1] for p in px})
    pl, pr_, pb, pt = pxs[0], pxs[-1], pys[0], pys[-1]
    vw, hw = pxs[2] - pxs[1], pys[2] - pys[1]
    pyc = (pys[1] + pys[2]) / 2
    def multiplus(n, sep, half):
        cxm = pl + half
        sh = rect(pl, pyc - hw / 2, pl + 2 * half, pyc + hw / 2)
        for i in range(n):
            sh = sh | vbar(cxm + (i - (n - 1) / 2) * sep, pb, pt, vw)
        return sh, round(2 * pl + 2 * half)
    add(0x29FA, *multiplus(2, 340, 625))
    add(0x29FB, *multiplus(3, 330, 780))
    # tiny / miny: plus and minus with flared arms
    def flare(a0, a1):
        return curve([(a0, a1)], 118, 215)
    pcx = (pl + pr_) / 2
    arms = [flare((pcx - 20, pyc), (pr_, pyc)), flare((pcx + 20, pyc), (pl, pyc))]
    add(0x29FF, arms[0] | arms[1], OPW)
    add(0x29FE, arms[0] | arms[1] | flare((pcx, pyc - 20), (pcx, pt)) | flare((pcx, pyc + 20), (pcx, pb)), OPW)

    fences(B)


# =============================================================================================
# fences: every one gets the big / Big / bigg / Bigg size ladder of the ordinary delimiters
# =============================================================================================
def _paren(L, Bu, tm, te):
    """A left parenthesis like delimiters.paren, with free bulge / thickness / end width."""
    Bi = Bu + te - tm
    sh = Shape()
    pen = sh.pen()
    pen.moveTo((0, 0))
    pen.curveTo((0, 0.333 * L), (0.38 * Bu, 0.71 * L), (Bu, L))
    pen.lineTo((Bu + te, L))
    pen.curveTo((tm + 0.345 * Bi, 0.64 * L), (tm, 0.30 * L), (tm, 0))
    pen.closePath()
    return sh | sh.flipy(0)


def fences(B):
    s_ = DL._s

    def fence(cp_l, cp_r, maker):
        """maker(h) draws the left fence about y = 0."""
        nl = B.uname(cp_l)
        nr = B.uname(cp_r) if cp_r else None
        lv, rv = [], []
        for k, h in enumerate([DL.BASE_H] + DL.SIZES):
            sh = maker(h)
            b = sh.bounds
            l, r = 150 + 14 * k, 100 + 10 * k
            adv = round(b[2] - b[0] + l + r)
            sh = sh.t(l - b[0], (DL.BASE_Y0 + DL.BASE_Y1) / 2 if k == 0 else A)
            name = nl if k == 0 else "%s.s%d" % (nl, k)
            B.add(name, sh, adv, cp_l if k == 0 else None)
            lv.append(name)
            if cp_r:
                name = nr if k == 0 else "%s.s%d" % (nr, k)
                B.add(name, sh.flipx(adv / 2), adv, cp_r if k == 0 else None)
                rv.append(name)
        B.vvar[nl] = lv
        B.extended.update(lv[1:])
        if cp_r:
            B.vvar[nr] = rv
            B.extended.update(rv[1:])

    # s-shaped bag delimiters
    def bag(h):
        s = s_(h)
        L = h / 2
        w = 160 * s ** 0.3
        r = 150 * s ** 0.5
        yc = L - w / 2 - r
        segs = [((r, yc - 70 * s ** 0.5), (r, yc))] + arcsegs(0, yc, r, 0, 180)
        segs.append(((-r, yc), (-r, yc - 0.55 * L), (r, -yc + 0.55 * L), (r, -yc)))
        segs += arcsegs(0, -yc, r, 0, -180)
        segs.append(((-r, -yc), (-r, -yc + 70 * s ** 0.5)))
        return curve(segs, w)
    fence(0x27C6, 0x27C5, bag)

    # long division: a right parenthesis with a bar leading off its top
    def longdiv(h):
        s = s_(h)
        L = h / 2
        Bu, tm, te = DL.paren_dims(h)
        p = DL.paren(h).flipx((Bu + te) / 2)
        ta = 150 * s ** 0.3
        return p | rect(te - 1, L - ta, te + 430 * s ** 0.45, L)
    fence(0x27CC, None, longdiv)

    # tortoise shell brackets: white (outlined) and black
    def shell_pts(h, wd):
        L = h / 2
        c = wd * 0.95
        return [(wd, L), (0, L - c), (0, -(L - c)), (wd, -L)]
    def wshell(h):
        s = s_(h)
        return outline(shell_pts(h, 440 * s ** 0.45), 140 * s ** 0.3)
    def bshell(h):
        return poly(shell_pts(h, 250 * s_(h) ** 0.45))
    def lshell(h):
        s = s_(h)
        w = 160 * s ** 0.3
        pts = shell_pts(h, 330 * s ** 0.45)
        ext = [(pts[0][0] + 300, pts[0][1] + 300 / 0.95)] + pts[1:3] + [(pts[3][0] + 300, pts[3][1] - 300 / 0.95)]
        return GEOM.polyline([(x + w / 2, y) for x, y in ext], w, miter_limit=20) & rect(-BIG, -h / 2, pts[0][0] + w / 2, h / 2)
    fence(0x2772, 0x2773, lshell)                     # light tortoise shell brackets
    fence(0x27EC, 0x27ED, wshell)
    fence(0x2997, 0x2998, bshell)

    # flattened parentheses (both sides drawn here so that the pair matches and stretches)
    def group(h):
        s = s_(h)
        L = h / 2
        w = 172 * s ** 0.3
        r = 250 * s ** 0.42
        yc = L - w / 2 - r
        return curve([((r, L - w / 2), (r - 0.56 * r, L - w / 2), (0, yc + 0.56 * r), (0, yc)), ((0, yc), (0, -yc)),
                      ((0, -yc), (0, -yc - 0.56 * r), (r - 0.56 * r, -L + w / 2), (r, -L + w / 2))], w)
    fence(0x27EE, 0x27EF, group)

    # white curly bracket
    def wbrace(h):
        d = DL.brace_dims(h)
        L = h / 2
        w = d["w"]
        ta = w * 151 / 166
        wb = w * 0.88
        gap = 40 * s_(h) ** 0.4
        x = d["dx2"] + gap
        return DL.brace(h) | rect(x, -L, x + wb, L) | rect(d["dx2"] - 1, L - ta, x + wb, L) | rect(d["dx2"] - 1, -L, x + wb, -L + ta)
    fence(0x2983, 0x2984, wbrace)

    # white parenthesis: a crescent
    def wparen(h):
        Bu, tm, te = DL.paren_dims(h)
        L = h / 2
        gap = 118 * s_(h) ** 0.4
        t2 = tm * 0.8
        shift = tm + gap
        Bo = Bu + 0.8 * shift
        return _paren(L, Bo, tm, te) | _paren(L, Bo - shift, t2, te).t(shift, 0)
    fence(0x2985, 0x2986, wparen)

    # z notation image bracket: an arc closed by a bar
    def image(h):
        Bu, tm, te = DL.paren_dims(h)
        L = h / 2
        Bo = Bu * 1.3
        tb = tm * 0.85
        return _paren(L, Bo, tm, te) | rect(Bo + te - tb, -L, Bo + te, L)
    fence(0x2987, 0x2988, image)

    # z notation binding bracket: an angle closed by a bar
    def binding(h):
        a = DL.angle(h)
        b = a.bounds
        tb = 150 * s_(h) ** 0.3
        return a | rect(b[2] - tb, -h / 2, b[2], h / 2)
    fence(0x2989, 0x298A, binding)

    # square bracket with underbar
    def ubar(h):
        ts, ta, wd = DL.bracket_dims(h)
        L = h / 2
        g = 105 * s_(h) ** 0.3
        return DL.bracket(h - g - ta).t(0, (g + ta) / 2) | rect(0, -L, wd, -L + ta)
    fence(0x298B, 0x298C, ubar)

    # square brackets with a tick in one corner
    def ticked(top):
        def mk(h):
            ts, ta, wd = DL.bracket_dims(h)
            L = h / 2
            run = 0.95 * (wd - ts)
            t = line((ts * 0.35, L - ta * 0.35), (ts + run, L - ta - run), ta * 0.9)
            sh = DL.bracket(h) | t
            return sh if top else sh.flipy(0)
        return mk
    fence(0x298D, 0x2990, ticked(True))
    fence(0x298F, 0x298E, ticked(False))

    # angle bracket with a dot
    def angdot(h):
        a = DL.angle(h)
        b = a.bounds
        r = 100 * s_(h) ** 0.35
        return a | dot(b[2] - r * 0.8, 0, r)
    fence(0x2991, 0x2992, angdot)

    # arcs crossed by a less-than / greater-than sign
    def chev(h, xa, xv, w):
        yh = 0.2 * h
        k = (xa - xv) / yh
        ext = 300
        sh = polyline([(xa + k * ext, yh + ext), (xv, 0), (xa + k * ext, -yh - ext)], w, miter_limit=20)
        return sh & (rect(-BIG, -BIG, xa, BIG) if xa > xv else rect(xa, -BIG, BIG, BIG))
    def parenless(h):
        s = s_(h)
        Bu, tm, te = DL.paren_dims(h)
        w = 150 * s ** 0.3
        span = 330 * s ** 0.55
        return DL.paren(h) | chev(h, tm + span, -0.62 * span, w)
    fence(0x2993, 0x2994, parenless)
    def dparengtr(h):
        s = s_(h)
        Bu, tm, te = DL.paren_dims(h)
        w = 150 * s ** 0.3
        span = 330 * s ** 0.55
        sep = tm + 115 * s ** 0.4
        return DL.paren(h) | DL.paren(h).t(sep, 0) | chev(h, -0.62 * span, sep + tm + span, w)
    fence(0x2995, 0x2996, dparengtr)

    # wiggly fences
    def wiggly(double):
        def mk(h):
            s = s_(h)
            w = 140 * s ** 0.3
            amp = 80 * s ** 0.4
            n = 2 * int(round(h / (2 * 232 * s ** 0.35))) + 1
            L = h / 2
            pts = [((amp if i % 2 == 0 else -amp), -L + h * i / n) for i in range(n + 1)]
            z = polyline(pts, w, miter_limit=10) & rect(-BIG, -L, BIG, L)
            if double:
                z = z | z.t(w + 120 * s ** 0.3, 0)
            return z
        return mk
    fence(0x29D8, 0x29D9, wiggly(False))
    fence(0x29DA, 0x29DB, wiggly(True))

    # curved angle brackets
    def curvy(h):
        s = s_(h)
        w = 152 * s ** 0.3
        wd = 400 * s ** 0.62
        L = h / 2
        up = curve([((w * 0.55, 0), (w * 0.55 + 0.36 * wd, 0.22 * L), (0.82 * wd, 0.62 * L), (wd, L + 60))], w)
        return (up | up.flipy(0)) & rect(-BIG, -L, BIG, L)
    fence(0x29FC, 0x29FD, curvy)
