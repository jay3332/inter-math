"""The remaining symbols math packages can call for: technical signs, a few astronomical and
miscellaneous symbols, block elements, letterlike forms, extra combining marks."""
import math

from .accents import ACC_Y, CONN, WIDTHS
from .accents import tilde as wave
from .core import AXIS, CAP, SW, XH
from .delimiters import BASE_H, SIZES, brace_dims, brace_top
from .geom import BIG, Shape, arc, curve, dot, ellipse, hbar, line, poly, polyline, rect, ring, vbar
from .kit import LAT, boxed, centre_on, star, wedge_sym
from .shapes import ADV, CR, CW, L, MX, MY, R, ngon, outline

A = AXIS
CELL_W, CELL_Y0, CELL_Y1 = 1229, -494, 1984        # block elements: 0.6 em wide, descender to ascender


def build(B):
    def add(cp, shape, width, **kw):
        return B.add(B.uname(cp), shape, width, cp, **kw)

    r = B.src("r")

    # --- letterlike -----------------------------------------------------------------
    eps = B.cmap[0x190]
    add(0x2107, B.shape(eps), B.width(eps))                                  # Euler constant
    io = B.cmap[0x3B9]
    add(0x2129, B.shape(io).rot(180, (B.width(io) / 2, XH / 2)), B.width(io))   # turned iota
    amp = B.shape("ampersand")
    add(0x214B, amp.rot(180, (B.width("ampersand") / 2, CAP / 2)), B.width("ampersand"))
    # property line: P standing on the foot of an L that starts a little to its left
    p = r.shape("P")
    pb = p.bounds
    foot = rect(pb[0] - 230, 0, pb[0] + 880, 158) | rect(pb[0] - 230, 0, pb[0] - 230 + 172, 620)
    add(0x214A, p.t(230, 0) | foot.t(230, 0), r.width("P") + 330)
    # blank symbol: b with a stroke through the ascender
    b = r.shape("b")
    bb = b.bounds
    add(0x2422, b | line((bb[0] - 190, 1060), (bb[0] + 400, 1300), 124), r.width("b"))
    # postal mark
    add(0x3012, hbar(170, 1330, CAP - 83, SW) | hbar(170, 1330, 1040, SW) | vbar(750, 0, 1040, 176), 1500)

    # --- astronomical and miscellaneous symbols -----------------------------------------
    add(0x2609, ring(750, A, 525, None, 150) | dot(750, A, 125), 1500)       # sun
    moon = ellipse(MX - 60, MY, CR) - ellipse(MX - 60 - 420, MY, CR * 0.93)
    add(0x263D, moon, ADV - 240)
    add(0x263E, moon.flipx((ADV - 240) / 2), ADV - 240)
    # Venus, Mars and their relatives: one ring, 150 stroke
    RW, RR = 150, 400                                                        # stroke, centre-line radius
    def venus(cx, cy, cross=True):
        sh = ring(cx, cy, RR, None, RW) | vbar(cx, cy - RR - 640, cy - RR + 20, RW)
        return sh | hbar(cx - 300, cx + 300, cy - RR - 330, RW) if cross else sh
    def mars(cx, cy, reach=560):
        d = RR / math.sqrt(2)
        tip = (cx + d + reach, cy + d + reach)
        sh = ring(cx, cy, RR, None, RW) | line((cx + d - 20, cy + d - 20), (tip[0] - 60, tip[1] - 60), RW)
        return sh | rect(tip[0] - 440, tip[1] - RW, tip[0], tip[1]) | rect(tip[0] - RW, tip[1] - 440, tip[0], tip[1])
    add(0x2640, venus(625, 920), 1250)
    add(0x26B2, venus(625, 920, cross=False), 1250)
    add(0x2642, mars(590, 500), 1700)
    add(0x26A5, venus(600, 800) | mars(600, 800, 420), 1570)
    # quarter note
    head = ellipse(0, 0, 300, 205).rot(22).t(430, 190)
    add(0x2669, head | vbar(430 + 278 - 60, 230, CAP, 120), 900)
    # permanent paper sign: infinity in a circle
    cring = ellipse(MX, MY, CR) - ellipse(MX, MY, CR - CW)
    inf = centre_on(B.src("sb").shape("infinity").scale(0.6), MX, MY)
    add(0x267E, cring | inf, ADV)
    # dice
    frame = rect(L, 0, R, CAP) - rect(L + SW, SW, R - SW, CAP - SW)
    q = (R - L) / 4
    grid = {(i, j): (L + q * i, q * j) for i in (1, 2, 3) for j in (1, 2, 3)}
    faces = [[(2, 2)], [(1, 3), (3, 1)], [(1, 3), (2, 2), (3, 1)], [(1, 1), (1, 3), (3, 1), (3, 3)],
             [(1, 1), (1, 3), (2, 2), (3, 1), (3, 3)], [(1, 1), (1, 2), (1, 3), (3, 1), (3, 2), (3, 3)]]
    for k, pips in enumerate(faces):
        sh = frame
        for ij in pips:
            sh = sh | dot(grid[ij][0], grid[ij][1], 128)
        add(0x2680 + k, sh, ADV)
    # circles with dots (Go markers)
    disc = ellipse(MX, MY, CR)
    d1, d2 = dot(MX + 290, MY, 135), dot(MX - 290, MY, 135)
    add(0x2686, cring | d1, ADV)
    add(0x2687, cring | d1 | d2, ADV)
    add(0x2688, disc - d1, ADV)
    add(0x2689, disc - d1 - d2, ADV)
    # stars
    add(0x272A, disc - star(MX, MY - 20, 600), ADV)
    add(0x2736, star(560, A, 520, 240, n=6), 1120)

    # --- technical signs ----------------------------------------------------------------
    c = 750
    add(0x2300, ring(c, A, 525, None, 150) | line((c - 520, A - 520), (c + 520, A + 520), 150), 1500)      # diameter
    add(0x233D, ring(c, A, 525, None, 150) | vbar(c, A - 760, A + 760, 150), 1500)                           # circle with bar
    house = [(210, 0), (1290, 0), (1290, 700), (750, 1240), (210, 700)]
    add(0x2302, outline(house, SW), 1500)
    add(0x2306, B.shape("uni2A5E"), B.width("uni2A5E"))                       # perspective: the wedge under two bars
    arc_r, arc_cy = 780, A - 430
    prof = arc(c, arc_cy, arc_r, arc_r, 35, 145, SW)
    add(0x2312, prof, 1500)
    sr = 580                                                                  # segment: half a circle on its chord
    seg = (ring(c, A - 270, sr - SW / 2, None, SW) & rect(-BIG, A - 270, BIG, BIG)) | hbar(c - sr, c + sr, A - 270 + SW / 2, SW)
    add(0x2313, seg, 1500)
    vd = 300
    add(0x2317, hbar(170, 1330, A + vd, 140) | hbar(170, 1330, A - vd, 140) | vbar(c - vd, A - 580, A + 580, 140) | vbar(c + vd, A - 580, A + 580, 140), 1500)
    nn = B.shape("logicalnot")
    add(0x2319, nn.rot(180, (B.width("logicalnot") / 2, A)), B.width("logicalnot"))
    # benzene rings
    hexpts = [(x + 880, y + MY) for x, y in ngon(0, 0, 800, 6, 90)]
    hexa = outline(hexpts, 150)
    bonds = None
    inner = [(x + 880, y + MY) for x, y in ngon(0, 0, 800 - 150 - 150, 6, 90)]
    for i in (0, 2, 4):
        (ax, ay), (bx, by) = inner[i], inner[(i + 1) % 6]
        s = line((ax + (bx - ax) * 0.08, ay + (by - ay) * 0.08), (ax + (bx - ax) * 0.92, ay + (by - ay) * 0.92), 110)
        bonds = s if bonds is None else bonds | s
    add(0x232C, hexa | bonds, 1760)
    add(0x23E3, hexa | ring(880, MY, 400, None, 120), 1760)
    # conical taper: a triangle on a centre line
    tri = [(330, A - 430), (1330, A), (330, A + 430)]
    add(0x2332, outline(tri, 150) | hbar(150, 1560, A, 130), 1710)
    add(0x2336, vbar(550, 0, CAP, SW) | hbar(170, 930, SW / 2, SW) | hbar(170, 930, CAP - SW / 2, SW), 1100)   # I-beam
    for cp, g in ((0x233F, "slash"), (0x2340, "backslash")):
        sh = B.shape(g)
        w = B.width(g)
        add(cp, sh | hbar(40, w - 40, A, 150), w)
    bc = 700
    add(0x2353, boxed(wedge_sym(bc - 330, bc + 330, A - 330, A + 330, 140, 50), 530, 150, bc, A), 1400)
    qm = centre_on(B.src("m").shape("question").scale(0.6), bc, A)
    add(0x2370, boxed(qm, 530, 150, bc, A), 1400)
    add(0x23AF, rect(0, A - SW / 2, 1355, A + SW / 2), 1355)                  # horizontal line extension
    add(0x23E4, hbar(170, ADV - 170, A, SW), ADV)                             # straightness
    add(0x23E5, B.shape("uni25B1"), B.width("uni25B1"))                       # flatness
    add(0x23E6, centre_on(wave(1160, 215, SW), 850, A) | hbar(170, 1530, A, 120), 1700)     # AC current
    add(0x3030, centre_on(wave(1700, 170, SW), 1024, A), 2048)                # wavy dash
    # bottom bracket over top bracket
    bw_, tick = 140, 260
    ub = hbar(170, 1330, A + 150, bw_) | vbar(170 + bw_ / 2, A + 150 - bw_ / 2, A + 150 + tick, bw_) | vbar(1330 - bw_ / 2, A + 150 - bw_ / 2, A + 150 + tick, bw_)
    add(0x23B6, ub | ub.flipy(A), 1500)
    # vertical box lines
    add(0x23B8, rect(90, CELL_Y0, 90 + SW, CELL_Y1), 620)
    add(0x23B9, rect(620 - 90 - SW, CELL_Y0, 620 - 90, CELL_Y1), 620)
    # summation top and bottom
    big = B.shape("summation.dp")
    bw = B.width("summation.dp")
    add(0x23B2, big & rect(-BIG, A, BIG, BIG), bw)
    add(0x23B3, big & rect(-BIG, -BIG, BIG, A), bw)
    # moustaches: the top of a brace on one side, its bottom turned the other way
    def moustache(h):
        d = brace_dims(h)
        up = brace_top(d, h / 2, 0)
        return up | up.rot(180)
    for cp, flip in ((0x23B0, False), (0x23B1, True)):
        name = B.uname(cp)
        names = []
        for k, h in enumerate([BASE_H] + SIZES):
            sh = moustache(h)
            if flip:
                sh = sh.flipx(0)
            bnd = sh.bounds
            lsb = 110 + 10 * k
            adv = round(bnd[2] - bnd[0] + 2 * lsb)
            n = name if k == 0 else "%s.s%d" % (name, k)
            B.add(n, sh.t(lsb - bnd[0], A), adv, cp if k == 0 else None)
            names.append(n)
        B.vvar[name] = names
        B.extended.update(names[1:])
    # tortoise-shell brackets laid flat, over and under, stretching like the other horizontal brackets
    def shell(wd, th=132, rise=250):
        return polyline([(-200, -200 * 1.0), (0, 0), (rise, rise), (wd - rise, rise), (wd, 0), (wd + 200, -200)], th, miter_limit=20) & rect(0, 0, wd, rise + th)
    for cp, under in ((0x23E0, False), (0x23E1, True)):
        name = B.uname(cp)
        def put(sh):
            return sh.flipy(0).t(0, -250) if under else sh.t(0, 1380)
        base = shell(1500)
        B.add(name, put(base).t(100, 0), 1700, cp)
        names = [name]
        for k, wd in enumerate([2100, 2800, 3600, 4600], 1):
            B.add("%s.w%d" % (name, k), put(shell(wd)), wd)
            names.append("%s.w%d" % (name, k))
        B.hvar[name] = names
        long = shell(4000)
        P, E = 700, 500
        parts = ((".l", long & rect(-BIG, -BIG, P, BIG), P, False, 0, CONN),
                 (".x", (long & rect(2000, -BIG, 2000 + E, BIG)).t(-2000, 0), E, True, CONN, CONN),
                 (".r", (long & rect(4000 - P, -BIG, BIG, BIG)).t(-(4000 - P), 0), P, False, CONN, 0))
        recs = []
        for suf, sh, wd, ext, sc, ec in parts:
            B.add(name + suf, put(sh), wd)
            recs.append((name + suf, ext, sc, ec))
        B.hasm[name] = (recs, 0)

    # --- block elements and a box-drawing dash ------------------------------------------
    full = rect(0, CELL_Y0, CELL_W, CELL_Y1)
    cy = (CELL_Y0 + CELL_Y1) / 2
    add(0x2588, full, CELL_W)
    add(0x2580, full & rect(-BIG, cy, BIG, BIG), CELL_W)
    add(0x2584, full & rect(-BIG, -BIG, BIG, cy), CELL_W)
    add(0x258C, full & rect(-BIG, -BIG, CELL_W / 2, BIG), CELL_W)
    add(0x2590, full & rect(CELL_W / 2, -BIG, BIG, BIG), CELL_W)
    nx, ny = 8, 16
    px, py = CELL_W / nx, (CELL_Y1 - CELL_Y0) / ny
    def cells(test):
        pen_shape = Shape()
        pen = pen_shape.pen()
        for i in range(nx):
            for j in range(ny):
                if test(i, j):
                    x, y = i * px, CELL_Y0 + j * py
                    pen.moveTo((x, y)); pen.lineTo((x + px, y)); pen.lineTo((x + px, y + py)); pen.lineTo((x, y + py)); pen.closePath()
        return pen_shape
    light = cells(lambda i, j: (i + 2 * j) % 4 == 0)
    add(0x2591, light, CELL_W)
    add(0x2592, cells(lambda i, j: (i + j) % 2 == 0), CELL_W)
    add(0x2593, full - light, CELL_W)
    dash = (CELL_Y1 - CELL_Y0) / 3
    td = None
    for k in range(3):
        s = vbar(CELL_W / 2, CELL_Y0 + k * dash + 100, CELL_Y0 + (k + 1) * dash - 100, 140)
        td = s if td is None else td | s
    add(0x2506, td, CELL_W)

    # --- combining marks ----------------------------------------------------------------
    def mark(cp, shape, attach=None):
        bnd = shape.bounds
        name = B.add(B.uname(cp), shape, 0, cp, klass=3)
        B.accent[name] = (bnd[0] + bnd[2]) / 2 if attach is None else attach
        return name
    br = B.shape("uni0306")
    bbn = br.bounds
    mark(0x310, br | dot((bbn[0] + bbn[2]) / 2, bbn[3] + 30, 78))            # candrabindu
    cm = B.shape("comma")
    cb = cm.bounds
    mark(0x312, cm.rot(180, ((cb[0] + cb[2]) / 2, (cb[1] + cb[3]) / 2)).scale(0.82).t(60, 0).t(0, ACC_Y + 20 - cb[1] * 0.82))
    mark(0x31A, hbar(100, 480, ACC_Y + 250, 124) | vbar(480 - 62, ACC_Y, ACC_Y + 250 + 62, 124))
    mark(0x20D2, vbar(-560, -300, 1620, 140))                                # long vertical line overlay
    mark(0x20E7, hbar(60, 900, 1349 + 71, 142) | vbar(900 - 71, 0, 1349 + 142, 142), 480)    # annuity
    # enclosing diamond and triangle: spacing glyphs like Inter's enclosing circle
    ew = B.width("uni20DD")
    ecx = ew / 2
    rr = 1390
    add(0x20DF, outline([(ecx - rr, MY), (ecx, MY - rr), (ecx + rr, MY), (ecx, MY + rr)], 130), ew)
    add(0x20E4, outline([(ecx - 1360, -420), (ecx + 1360, -420), (ecx, 1935)], 130), ew)
