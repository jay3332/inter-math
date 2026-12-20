"""Geometric shapes (U+25A0-25FF, U+2B12-2B54), drawn to the cell and stroke of Inter's own square and circle.

Size classes follow the names the symbols carry in math use: large, medium large (Inter's own: one cap
height), medium, medium small, small, very small.  Shapes a cap height tall or more sit on the baseline;
smaller ones are centred on the math axis, like operators."""
import math

from .core import AXIS, CAP, SW
from .geom import BIG, arc, dot, ellipse, hbar, line, poly, rect, ring, vbar, wedge
from .kit import TRI, star

A = AXIS
MY = CAP / 2                 # middle of the cap height
L, R = 192, 1682             # Inter's square: x extent, on an advance of 1872
ADV = L + R
MX = ADV / 2
CR = 768                     # outer radius of Inter's circle
CW = 174                     # and its stroke


def inset(pts, w):
    """Vertices of a convex polygon moved inward by w."""
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        d = math.hypot(dx, dy)
        lines.append(((ax - dy / d * sign * w, ay + dx / d * sign * w), (dx, dy)))
    out = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        det = d[0] * e[1] - d[1] * e[0]
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / det
        out.append((p[0] + d[0] * t, p[1] + d[1] * t))
    return out


def outline(pts, w):
    return poly(pts) - poly(inset(pts, w))


def ngon(cx, cy, r, n, rot=90):
    return [(cx + r * math.cos(math.radians(rot + i * 360 / n)), cy + r * math.sin(math.radians(rot + i * 360 / n))) for i in range(n)]


def build(B):
    def add(cp, shape, width=ADV):
        name = B.cmap.get(cp)
        if name is None or sum(1 for n in B.cmap.values() if n == name) > 1:      # Inter shares some glyphs between shapes
            name = B.uname(cp)
        return B.add(name, shape, width, cp)

    def both(cp_black, cp_white, pts, w, width):
        if cp_black:
            add(cp_black, poly(pts), width)
        if cp_white:
            add(cp_white, outline(pts, w), width)

    def centred(pts, cy, lsb):
        """Move a point list so its box is centred at height cy with the given left bearing."""
        x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
        y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
        return [(x - x0 + lsb, y - (y0 + y1) / 2 + cy) for x, y in pts], (x1 - x0) + 2 * lsb

    # --- squares ----------------------------------------------------------------
    full = rect(L, 0, R, CAP)
    inner = rect(L + SW, SW, R - SW, CAP - SW)
    frame = full - inner
    add(0x25A3, frame | rect(L + 2 * SW, 2 * SW, R - 2 * SW, CAP - 2 * SW))
    n, lw = 4, 96
    gap = (CAP - 2 * SW - n * lw) / (n + 1)
    hl = None
    for i in range(n):
        y = SW + gap * (i + 1) + lw * (i + 0.5)
        b = hbar(L, R, y, lw)
        hl = b if hl is None else hl | b
    vl = hl.rot(90, (MX, MY))
    add(0x25A4, frame | hl)
    add(0x25A5, frame | vl)
    add(0x25A6, frame | hl | vl)
    dg = None
    for k in range(-3, 4):
        d = line((MX + k * 330 - 900, MY + 900), (MX + k * 330 + 900, MY - 900), lw)
        dg = d if dg is None else dg | d
    dg = dg & inner
    add(0x25A7, frame | dg)
    add(0x25A8, frame | dg.flipx(MX))
    add(0x25A9, frame | dg | dg.flipx(MX))
    half_l = rect(L, 0, MX, CAP)
    add(0x25E7, frame | half_l)
    add(0x25E8, frame | half_l.flipx(MX))
    tri_ul = poly([(L, 0), (L, CAP), (R, CAP)])
    add(0x25E9, frame | tri_ul)
    add(0x25EA, frame | tri_ul.rot(180, (MX, MY)))
    add(0x2B14, frame | tri_ul.flipx(MX))
    add(0x2B15, frame | tri_ul.flipy(MY))
    add(0x25EB, frame | vbar(MX, 0, CAP, SW))
    add(0x2B12, frame | rect(L, MY, R, CAP))
    add(0x2B13, frame | rect(L, 0, R, MY))
    qw = 140
    quad = vbar(MX, MY - qw / 2, CAP, qw) | hbar(L, MX + qw / 2, MY, qw)          # upper left quadrant
    for cp, q in ((0x25F0, quad), (0x25F1, quad.flipy(MY)), (0x25F2, quad.rot(180, (MX, MY))), (0x25F3, quad.flipx(MX))):
        add(cp, frame | q)
    # corner triangles
    UL, UR, LL, LR = (L, CAP), (R, CAP), (L, 0), (R, 0)
    for cb, cw, pts in ((0x25E2, 0x25FF, [LL, LR, UR]), (0x25E3, 0x25FA, [UL, LL, LR]),
                        (0x25E4, 0x25F8, [UL, UR, LL]), (0x25E5, 0x25F9, [UL, UR, LR])):
        both(cb, cw, pts, SW, ADV)
    # dotted square: square dots along the frame
    ds, nd = 118, 7
    step = (R - L - ds) / (nd - 1)
    dsq = None
    for i in range(nd):
        for x, y in ((L + i * step, 0), (L + i * step, CAP - ds), (L, i * step), (R - ds, i * step)):
            d = rect(x, y, x + ds, y + ds)
            dsq = d if dsq is None else dsq | d
    add(0x2B1A, dsq)
    # other sizes: (black, white, side, stroke, centre height, side bearing)
    for cb, cw, side, w, cy, sb in ((0x2B1B, 0x2B1C, 1730, SW, MY, 200), (0x25FC, 0x25FB, 1100, 150, A, 180),
                                    (0x25FE, 0x25FD, 840, 140, A, 170), (None, 0x25AB, 582, 122, A + 10, 285),
                                    (0x2B1D, 0x2B1E, 400, 104, A, 150)):
        pts = [(sb, cy - side / 2), (sb + side, cy - side / 2), (sb + side, cy + side / 2), (sb, cy + side / 2)]
        both(cb, cw, pts, w, side + 2 * sb)
    # rectangles and parallelograms
    both(0x25AC, 0x25AD, [(L, MY - 372), (R, MY - 372), (R, MY + 372), (L, MY + 372)], SW, ADV)
    both(0x25AE, 0x25AF, [(L, 0), (L + 745, 0), (L + 745, CAP), (L, CAP)], SW, 745 + 2 * L)
    sk = 400
    both(0x25B0, 0x25B1, [(L, MY - 372), (R, MY - 372), (R + sk, MY + 372), (L + sk, MY + 372)], SW, ADV + sk)
    # trapezium
    both(None, 0x23E2, [(L, 180), (R, 180), (R - 330, 1310), (L + 330, 1310)], SW, ADV)

    # --- circles ------------------------------------------------------------------
    disc = ellipse(MX, MY, CR)
    hole = ellipse(MX, MY, CR - CW)
    cring = disc - hole
    add(0x25C9, cring | dot(MX, MY, CR - CW - 175))
    vls = None
    for k in (-1.5, -0.5, 0.5, 1.5):
        b = vbar(MX + k * 250, MY - CR, MY + CR, lw)
        vls = b if vls is None else vls | b
    add(0x25CD, cring | (vls & disc))
    add(0x25CE, cring | ring(MX, MY, CR - CW - 150 - 75, None, 150))
    lefth = disc & rect(-BIG, -BIG, MX, BIG)
    add(0x25D0, cring | lefth)
    add(0x25D1, cring | lefth.flipx(MX))
    add(0x25D2, cring | lefth.rot(90, (MX, MY)))
    add(0x25D3, cring | lefth.rot(-90, (MX, MY)))
    ur = disc & rect(MX, MY, BIG, BIG)
    add(0x25D4, cring | ur)
    add(0x25D5, cring | (disc - (hole & rect(-BIG, MY, MX, BIG))))
    add(0x25D6, lefth)
    add(0x25D7, lefth.flipx(MX))
    cq = vbar(MX, MY - qw / 2, MY + CR - 10, qw) | hbar(MX - CR + 10, MX + qw / 2, MY, qw)
    for cp, q in ((0x25F4, cq), (0x25F5, cq.flipy(MY)), (0x25F6, cq.rot(180, (MX, MY))), (0x25F7, cq.flipx(MX))):
        add(cp, cring | q)
    # arcs of the same circle
    rc = CR - CW / 2
    for cp, a0, a1 in ((0x25DC, 90, 180), (0x25DD, 0, 90), (0x25DE, 270, 360), (0x25DF, 180, 270), (0x25E0, 0, 180), (0x25E1, 180, 360)):
        add(cp, arc(MX, MY, rc, rc, a0, a1, CW))
    # inverse forms: a black cell with the bullet or the circle cut out of it
    bw = 1152
    add(0x25D8, rect(60, A - 516, bw - 60, A + 516) - dot(bw / 2, A, 300), bw)
    inv = full - ring(MX, MY, 500, None, SW)
    add(0x25D9, inv)
    add(0x25DA, inv & rect(-BIG, MY, BIG, BIG))
    add(0x25DB, inv & rect(-BIG, -BIG, BIG, MY))
    # dotted circle (the base that combining marks are shown on)
    dc, dcx, dcy, dr = None, 620, 590, 470
    for i in range(12):
        a = math.radians(i * 30)
        d = dot(dcx + dr * math.cos(a), dcy + dr * math.sin(a), 52)
        dc = d if dc is None else dc | d
    add(0x25CC, dc, 2 * dcx)
    # other sizes: (black, white, radius, stroke, centre height, side bearing)
    for cb, cw, r, w, cy, sb in ((0x2B24, 0x25EF, 865, SW, A, 190), (0x26AB, 0x26AA, 540, 150, A, 180), (None, 0x26AC, 420, 140, A, 170)):
        if cb:
            add(cb, dot(sb + r, cy, r), 2 * (sb + r))
        add(cw, ring(sb + r, cy, r - w / 2, None, w), 2 * (sb + r))
    # ovals
    for cb, cw, rx, ry in ((0x2B2C, 0x2B2D, 810, 490), (0x2B2E, 0x2B2F, 470, 760)):
        add(cb, ellipse(L + rx, MY, rx, ry), 2 * (L + rx))
        add(cw, ring(L + rx, MY, rx - SW / 2, ry - SW / 2, SW), 2 * (L + rx))

    # --- triangles ------------------------------------------------------------------
    # large, pointing up and down
    tw, th = 1400, 1212
    up, wd = centred([(0, 0), (tw, 0), (tw / 2, th)], A + 60, 150)
    both(0x25B2, 0x25B3, up, SW, wd)
    dn = [(x, 2 * (A + 60) - y) for x, y in up]
    both(0x25BC, 0x25BD, dn, SW, wd)
    cxu, base = wd / 2, up[0][1]
    add(0x25EC, outline(up, SW) | dot(cxu, base + th / 3 + 10, 115), wd)
    lh = poly(up) & rect(-BIG, -BIG, cxu, BIG)
    add(0x25ED, outline(up, SW) | lh, wd)
    add(0x25EE, outline(up, SW) | lh.flipx(cxu), wd)
    # pointing left and right: the size and stroke of the normal-subgroup signs
    lt = [(TRI[1], A - TRI[2]), (TRI[1], A + TRI[2]), (TRI[0], A)]
    both(0x25C0, 0x25C1, lt, 150, 1355)
    rt = [(1355 - x, y) for x, y in lt]
    both(0x25B6, 0x25B7, rt, 150, 1355)
    # small
    sw_, sh_ = 900, 780
    su, swd = centred([(0, 0), (sw_, 0), (sw_ / 2, sh_)], A, 180)
    both(0x25B4, 0x25B5, su, 140, swd)
    both(0x25BE, 0x25BF, [(x, 2 * A - y) for x, y in su], 140, swd)
    sr, srw = centred([(0, 0), (sh_, sw_ / 2), (0, sw_)], A, 180)
    both(0x25B8, 0x25B9, sr, 140, srw)
    both(0x25C2, 0x25C3, [(srw - x, y) for x, y in sr], 140, srw)
    # pointers: long flat triangles
    pr_, prw = centred([(0, 0), (1300, 450), (0, 900)], A, 170)
    both(0x25BA, 0x25BB, pr_, 150, prw)
    both(0x25C4, 0x25C5, [(prw - x, y) for x, y in pr_], 150, prw)

    # --- diamonds and lozenges ------------------------------------------------------
    DA, DX, DR = 2152, 1076, 978               # Inter's diamond: advance, centre, half diagonal
    dia = [(DX - DR, MY), (DX, MY - DR), (DX + DR, MY), (DX, MY + DR)]
    dframe = outline(dia, SW)
    k = SW * math.sqrt(2)
    add(0x25C8, dframe | poly([(DX - DR + 2 * k, MY), (DX, MY - DR + 2 * k), (DX + DR - 2 * k, MY), (DX, MY + DR - 2 * k)]), DA)
    dl = poly(dia) & rect(-BIG, -BIG, DX, BIG)
    add(0x2B16, dframe | dl, DA)
    add(0x2B17, dframe | dl.flipx(DX), DA)
    add(0x2B18, dframe | dl.rot(-90, (DX, MY)), DA)
    add(0x2B19, dframe | dl.rot(90, (DX, MY)), DA)
    for cb, cw, rx, ry, w, sb in ((0x2B25, 0x2B26, 600, 600, 150, 150), (0x2B29, None, 350, 350, 0, 130),
                                  (0x2B27, 0x2B28, 420, 660, 150, 130), (0x2B2A, 0x2B2B, 250, 400, 118, 120)):
        cx = sb + rx
        both(cb, cw, [(cx - rx, A), (cx, A - ry), (cx + rx, A), (cx, A + ry)], w, 2 * cx)

    # --- pentagons, hexagons, stars -----------------------------------------------
    def reg(cb, cw, r, n, rot, cy=MY, sb=170, w=SW):
        pts, wd = centred(ngon(0, 0, r, n, rot), cy, sb)
        both(cb, cw, pts, w, wd)
    reg(0x2B1F, 0x2B20, 830, 5, 90)
    reg(0x2B53, 0x2B54, 830, 5, 0)
    reg(0x2B22, 0x2B21, 860, 6, 90)            # point up
    reg(0x2B23, 0x2394, 860, 6, 0)             # flat top
    def white_star(cx, cy, r, w):
        r_in = r * 0.382
        edge = math.hypot(r * math.cos(math.radians(36)) - r_in, r * math.sin(math.radians(36)))    # outer tip to inner corner
        apothem = r * r_in * math.sin(math.radians(36)) / edge
        k = (apothem - w) / apothem
        return star(cx, cy, r) - star(cx, cy, r * k)
    r1 = 680
    w1 = 2 * r1 * math.sin(math.radians(72))
    add(0x2B51, star(150 + w1 / 2, A - 20, r1), w1 + 300)
    add(0x2B50, white_star(150 + w1 / 2, A - 20, r1, 118), w1 + 300)
    add(0x2B52, white_star(500, A - 20, 440, 92), 1000)
