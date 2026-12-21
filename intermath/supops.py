"""Supplemental mathematical operators (U+2A00-2AFF) not covered by the other modules, and the
remaining integrals of the Mathematical Operators block.

Nothing here is a new design: every glyph is put together from the signs the font already has
(Inter's + - x = < > and tilde, the kit's set, lattice and turnstile shapes, the integrals of
bigops.py) with the same strokes, gaps and sizes."""
import math

import pathops
from fontTools.pens.areaPen import AreaPen

from .bigops import DISP_H, DISP_W, NARY_SIZES, TEXT_H
from .core import AXIS, OPL, OPR, OPW, SW
from .geom import BIG, Shape, arc, curve, dot, ellipse, hbar, line, poly, polyline, rect, ring, vbar
from .kit import (BAR_PITCH, CHEV, CX, DOT_R, EQ_OFF, LAT, LAT_ADV, STACK_GAP, SUB_ADV, SUB_CX, SUB_H, SUB_X1, TRI_OFF, bar, cap,
                  centre_on, circled, cup, equals, greater, less, negate, prec, slant_eq, slash, sqcup, sqsubset, subset,
                  triangle, understack, vee, wedge_sym)

A = AXIS
GAP, PITCH = STACK_GAP, BAR_PITCH     # sign to bar, bar to bar (centres)
MW = 130             # stroke of small marks set over, under or inside a sign


# --- helpers ------------------------------------------------------------------------------------
def fatten(shape, d):
    """Grow a shape outward by d (used to bring a scaled-down Inter glyph back to weight)."""
    if d <= 0:
        return shape
    p = pathops.Path()
    p.addPath(shape.path)
    p.stroke(2 * d, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4)
    return Shape(p) | shape


def tidy(shape, min_area=3000):
    """Outline of a shape without the specks that crossing strokes leave (tiny enclosed counters)."""
    ops, cur, out = shape.ops() if isinstance(shape, Shape) else list(shape), [], []
    for op in ops:
        cur.append(op)
        if op[0] == "closePath":
            ap = AreaPen()
            for name, args in cur:
                getattr(ap, name)(*args)
            if abs(ap.value) >= min_area:
                out += cur
            cur = []
    return out


def small(shape, k, stroke_from, stroke_to, origin=(0, 0)):
    """Scale by k, then restore the stroke from k * stroke_from to stroke_to."""
    return fatten(shape.scale(k, origin=origin), (stroke_to - k * stroke_from) / 2)


def on_axis(shape, lift=0):
    return centre_on(shape, None, A + lift)


def hat(cx, y, hw, h, w=MW):
    """Circumflex: apex up, feet at height y (centre line)."""
    return line((cx - hw, y), (cx, y + h), w, "v") | line((cx, y + h), (cx + hw, y), w, "v")


def tri_head(tip, ang, L, hw):
    """Solid arrowhead with its tip at `tip`, pointing in direction ang (degrees)."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    bx, by = tip[0] - ux * L, tip[1] - uy * L
    return poly([tip, (bx - uy * hw, by + ux * hw), (bx + uy * hw, by - ux * hw)])


def cross(cx, cy, arm, w):
    return hbar(cx - arm, cx + arm, cy, w) | vbar(cx, cy - arm, cy + arm, w)


def saltire(cx, cy, arm, w):
    """Small multiplication sign; arm is the half extent along each axis."""
    a = arm - w / (2 * math.sqrt(2))                       # butt ends, as on Inter's own sign
    return line((cx - a, cy - a), (cx + a, cy + a), w) | line((cx - a, cy + a), (cx + a, cy - a), w)


def smash(cx, cy, arm, w, off):
    """Smash product: two multiplication signs, one above the other, interlocked."""
    return saltire(cx, cy + off, arm, w) | saltire(cx, cy - off, arm, w)


def vstack(parts, gaps, lift=0):
    """Stack shapes top to bottom with the given gaps between their boxes, centred on the axis."""
    gaps = [gaps] * (len(parts) - 1) if not isinstance(gaps, (list, tuple)) else list(gaps)
    hs = [p.bounds[3] - p.bounds[1] for p in parts]
    total = sum(hs) + sum(gaps)
    y = A + total / 2 + lift
    out = None
    for i, (p, h) in enumerate(zip(parts, hs)):
        q = p.t(0, y - p.bounds[3])
        out = q if out is None else out | q
        y -= h + (gaps[i] if i < len(gaps) else 0)
    return out


def semicolon(x0, x1, y0, y1, w, gap, tail):
    """Z-notation composition sign: a ring over a ring with a comma tail."""
    cx = (x0 + x1) / 2
    ro = (x1 - x0) / 2
    r = ro - w / 2
    top = ring(cx, y1 - ro, r, None, w)
    cyl = y1 - 2 * ro - gap - ro
    low = ring(cx, cyl, r, None, w)
    yt = y0 + w / 2
    tl = curve([((cx + r, cyl), (cx + r, cyl - 0.62 * (cyl - yt)), (cx + 0.35 * r, yt), (cx - 0.95 * r, yt))], w)
    return top | low | (tl & rect(-BIG, y0, BIG, cyl))


def build(B):
    def add(cp, shape, width=OPW):
        return B.add(B.uname(cp), tidy(shape), width, cp)

    def pair(cl, cr, shape, width=OPW):
        """A left-handed sign and its exact mirror image."""
        add(cl, shape, width)
        add(cr, shape.flipx(width / 2), width)

    plus, minus, times = B.shape("plus"), B.shape("minus"), B.shape("multiply")
    pb, tb = plus.bounds, times.bounds
    til0 = centre_on(B.shape("asciitilde"), CX, 0)       # Inter's tilde, centred at y = 0
    tilde = lambda yc: til0.t(0, yc)
    stilde = lambda cx, yc: small(til0, 0.56, SW, MW, (CX, 0)).t(cx - CX, yc)      # small tilde for marks
    sb = B.src("sb")

    def letter(ch, k, cx=None, y=0, x=None, grow=0):
        """A SemiBold Inter character scaled to k (reads at Regular weight around k = 0.5)."""
        g = sb.name(ord(ch))
        sh = fatten(sb.shape(g).scale(k), grow)
        b = sh.bounds
        dx = (cx - (b[0] + b[2]) / 2) if cx is not None else (x - b[0])
        return sh.t(dx, y)

    # =============================================================================================
    # integrals: the font's own integral outlines with a mark added
    # =============================================================================================
    iname = B.cmap[0x222B]

    def integral(cp, mark, limits="keep"):
        """mark(sh, cx, cy, r, w, H) -> shape.  Builds slanted text/display forms and the upright
        (ss09) pair from the four existing outlines, keeping their metrics."""
        name = B.uname(cp)
        for base, new in ((iname, name), (iname + ".up", name + ".up")):
            names = []
            for sfx in ("", ".dp"):
                src = B.glyph(base + sfx)
                sh = src.shape
                x0, y0, x1, y1 = sh.bounds
                H = y1 - y0
                text = H < 3000
                r, w = 100 + 0.073 * H, (140 if text else 180)
                out = mark(sh, (x0 + x1) / 2, (y0 + y1) / 2, r, w, H)
                nb = out.bounds
                shift = max(0, x0 - nb[0])                   # keep the left side bearing
                out = out.t(shift, 0)
                adv = max(src.width + shift, round(nb[2] + shift + 40))
                # subscripts keep their place beside the lower stem unless the mark itself is in the way
                sub_x = src.width - B.italic[base + sfx] + shift
                low = (out - sh.t(shift, 0)).xspan_at(y0, y0 + 0.3 * H) if limits == "keep" else None
                if low:
                    sub_x = max(sub_x, low[1] + 70)
                ic = 0 if limits == "none" else max(0, round(adv - sub_x))
                B.add(new + sfx, tidy(out), adv, cp if (base == iname and not sfx) else None)
                B.italic[new + sfx] = ic
                B.extended.add(new + sfx)
                names.append(new + sfx)
            B.vvar[new] = names
        B.feat["ss09"][name] = name + ".up"
        B.feat["ss09"][name + ".dp"] = name + ".up.dp"

    def m_arc_arrow(up):
        def mark(sh, cx, cy, r, w, H):
            R = r * 1.2
            L = 1.45 * w
            a = arc(cx, cy, R, R, 0, 200, 0.9 * w) | tri_head((cx + R, cy - L * 0.8), -90, L, 0.8 * w)
            return sh | (a if up else a.flipy(cy))
        return mark

    def m_ring_arrow(clockwise):
        def mark(sh, cx, cy, r, w, H):
            L = 1.75 * w
            hd = tri_head((cx + r, cy - L * 0.55), -90, L, 1.05 * w)
            return sh | ring(cx, cy, r, None, w) | (hd if clockwise else hd.flipy(cy))
        return mark

    def m_bars(sh, cx, cy, r, w, H):
        half = 100 + 0.112 * H
        o = 1.05 * w
        return sh | hbar(cx - half, cx + half, cy + o, w) | hbar(cx - half, cx + half, cy - o, w)

    def m_slash(sh, cx, cy, r, w, H):
        d = 1.45 * r
        return sh | line((cx - d, cy - 0.62 * d), (cx + d, cy + 0.62 * d), w)

    def m_open_ring(sh, cx, cy, r, w, H):
        return sh | arc(cx, cy, 1.1 * r, 1.1 * r, 40, 320, w)

    def m_rect_pole(sh, cx, cy, r, w, H):
        xr, h, w = cx + 2.1 * r, 1.05 * r, 0.86 * w
        box = (rect(cx - 0.2 * r, cy - h, xr, cy + h) - rect(cx - 0.2 * r - 1, cy - h + w, xr - w, cy + h - w))
        return sh | box | dot(cx + 1.05 * r, cy, 0.6 * w)

    def m_semi_pole(sh, cx, cy, r, w, H):
        R, w = 1.3 * r, 0.86 * w
        return sh | arc(cx + 0.35 * r, cy, R, R, -90, 90, w) | hbar(cx, cx + 0.35 * r + 1, cy + R, w) | hbar(cx, cx + 0.35 * r + 1, cy - R, w) | dot(cx + 0.95 * r, cy, 0.6 * w)

    def m_no_pole(sh, cx, cy, r, w, H):
        R, w = 1.0 * r, 0.86 * w
        return sh | ring(cx + R + 0.3 * r, cy, R, None, w) | dot(cx + R + 0.3 * r, cy, 0.6 * w)

    def m_point(sh, cx, cy, r, w, H):
        return (sh - ellipse(cx, cy, r, r)) | ring(cx, cy, r, None, w) | dot(cx, cy, 0.66 * w)

    def m_square(sh, cx, cy, r, w, H):
        h, w = 1.12 * r, 0.86 * w
        return sh | (rect(cx - h, cy - h, cx + h, cy + h) - rect(cx - h + w, cy - h + w, cx + h - w, cy + h - w))

    def m_hook_arrow(sh, cx, cy, r, w, H):
        w = 0.9 * w
        xl, xr, rr = cx - 2.1 * r, cx + 1.1 * r, 0.5 * r
        hh = 0.8 * r
        d = w / math.sqrt(2)
        hd = poly([(0, 0), (hh, hh), (hh + d, hh - d), (2 * d, 0), (hh + d, -(hh - d)), (hh, -hh)]).t(xl, cy)
        hook = arc(xr, cy + rr, rr, rr, -90, 90, w) | hbar(xr - 0.5 * r, xr + 1, cy + 2 * rr, w)
        return sh | hd | hbar(xl + d, xr + 1, cy, w) | hook

    def m_times(sh, cx, cy, r, w, H):
        return sh | saltire(cx, cy, 1.08 * r, 0.9 * w)

    def m_cupcap(is_cup):
        def mark(sh, cx, cy, r, w, H):
            f = cup if is_cup else cap
            return sh | f(cx - 1.2 * r, cx + 1.2 * r, cy - 1.15 * r, cy + 1.15 * r, 0.9 * w)
        return mark

    def m_bar_end(top):
        def mark(sh, cx, cy, r, w, H):
            w2, g = (130, 70) if H < 3000 else (180, 0.05 * H)
            if H < 3000:
                # the text size must stay under DisplayOperatorMinHeight (2500) with its bar, or engines
                # take it for the display size: the integral gives up three per cent of its height
                x0, y0, x1, y1 = sh.bounds
                sh = sh.scale((2490 - g - w2) / H, origin=((x0 + x1) / 2, cy))
            x0, y0, x1, y1 = sh.bounds
            H = y1 - y0
            if top:
                xa, xb = sh.xspan_at(y1 - 0.1 * H, y1)
                return sh | hbar(xa - 0.2 * r, xb, y1 + g + w2 / 2, w2)
            xa, xb = sh.xspan_at(y0, y0 + 0.1 * H)
            return sh | hbar(xa, xb + 0.2 * r, y0 - g - w2 / 2, w2)
        return mark

    def m_sum(sh, cx, cy, r, w, H):
        s = B.shape("summation").scale(0.87) if H < 3000 else B.shape("summation.dp")   # the integral must clear it
        b = s.bounds
        my = (b[1] + b[3]) / 2
        tip = s.xspan_at(my - 6, my + 6)[1]                  # the stem runs through the point of the sum
        return sh | s.t(cx + 0.12 * r - tip, cy - my)

    integral(0x2231, m_arc_arrow(True))
    integral(0x2232, m_ring_arrow(True))
    integral(0x2233, m_ring_arrow(False))
    integral(0x2A0B, m_sum, limits="none")
    integral(0x2A0E, m_bars)
    integral(0x2A0F, m_slash)
    integral(0x2A10, m_open_ring)
    integral(0x2A11, m_arc_arrow(False))
    integral(0x2A12, m_rect_pole)
    integral(0x2A13, m_semi_pole)
    integral(0x2A14, m_no_pole)
    integral(0x2A15, m_point)
    integral(0x2A16, m_square)
    integral(0x2A17, m_hook_arrow)
    integral(0x2A18, m_times)
    integral(0x2A19, m_cupcap(False))
    integral(0x2A1A, m_cupcap(True))
    integral(0x2A1B, m_bar_end(True), limits="plain")
    integral(0x2A1C, m_bar_end(False), limits="plain")

    # =============================================================================================
    # n-ary operators (text size and display size, as in bigops.py)
    # =============================================================================================
    def variant(name, sh, adv):
        B.add(name + ".dp", sh, adv)
        B.vvar[name] = [name, name + ".dp"]
        B.extended.add(name + ".dp")

    def nary(cp, draw, wd_text, lsb=170):
        """draw(x0, x1, y0, y1, w) -> shape."""
        name = B.uname(cp)
        for suffix, h, w, k in NARY_SIZES:
            wd = wd_text * k
            l = lsb * (1 + (k - 1) * 0.6)
            sh = draw(l, l + wd, A - h / 2, A + h / 2, w)
            adv = round(wd + 2 * l)
            if suffix:
                variant(name, sh, adv)
            else:
                B.add(name, sh, adv, cp)

    W = 1420
    DX = 0.27
    def two(f):
        def draw(x0, x1, y0, y1, w):
            d = (x1 - x0) * DX
            return f(x0, x1 - d, y0, y1, w * 1.02, w * 0.38) | f(x0 + d, x1, y0, y1, w * 1.02, w * 0.38)
        return draw
    nary(0x2A07, two(wedge_sym), W / (1 - DX) * 0.93)
    nary(0x2A08, two(vee), W / (1 - DX) * 0.93)

    # modulo two sum: the summation sign with a ring on its vertex
    for sfx, rr, rw in (("", 170, 130), (".dp", 265, 170)):
        s = B.glyph("summation" + sfx)
        sh = s.shape
        b = sh.bounds
        cy = (b[1] + b[3]) / 2
        tip = sh.xspan_at(cy - 6, cy + 6)[1]
        c = tip - 0.25 * rr
        out = (sh - ellipse(c, cy, rr, rr)) | ring(c, cy, rr, None, rw)
        if sfx:
            variant("uni2A0A", out, s.width)
        else:
            B.add("uni2A0A", out, s.width, 0x2A0A)

    def join(x0, x1, y0, y1, w):
        x = (line((x0 + w / 2, y0), (x1 - w / 2, y1), w, "square") | line((x0 + w / 2, y1), (x1 - w / 2, y0), w, "square"))
        return (x & rect(x0, y0, x1, y1)) | rect(x0, y0, x0 + w, y1) | rect(x1 - w, y0, x1, y1)
    nary(0x2A1D, join, 1340)
    nary(0x2A1E, lambda x0, x1, y0, y1, w: triangle(x0, x1, y0, y1, w * 0.96, "left"), 1480, 150)
    nary(0x2A1F, lambda x0, x1, y0, y1, w: semicolon(x0, x1, y0, y1, w, 0.07 * (y1 - y0), 0), 640, 190)
    def pipe(x0, x1, y0, y1, w):
        d = (x1 - x0) * 0.36
        g = greater(x0, x1 - d, (y0 + y1) / 2, (y1 - y0) / 2, w * 1.02, w * 0.38)
        return g | g.t(d, 0)
    nary(0x2A20, pipe, 1560)
    def project(x0, x1, y0, y1, w):
        b = x1 - x0 - w
        barb = line((x0 + w / 2, y1 + w * 0.2), (x1 + 40, y1 + w * 0.2 - b - 40 - w / 2), w * 0.96)
        return rect(x0, y0, x0 + w, y1) | (barb & rect(x0, y0, x1, y1))
    nary(0x2A21, project, 560, 230)
    def bars3(x0, x1, y0, y1, w):
        p = (x1 - x0 - w) / 2
        return rect(x0, y0, x0 + w, y1) | rect(x0 + p, y0, x0 + p + w, y1) | rect(x1 - w, y0, x1, y1)
    nary(0x2AFC, bars3, 900, 230)
    nary(0x2AFF, lambda x0, x1, y0, y1, w: rect(x0, y0, x1, y1) - rect(x0 + w, y0 + w, x1 - w, y1 - w), 640, 230)

    # =============================================================================================
    # plus, minus and times with marks
    # =============================================================================================
    PT, PB = pb[3], pb[1]            # top and bottom of Inter's plus
    add(0x2A22, plus | ring(CX, PT + 75 + 170, 105, None, MW))
    add(0x2A23, plus | hat(CX, PT + 120, 240, 215))
    add(0x2A24, plus | stilde(CX, PT + 75 + 125))
    add(0x2A25, plus | dot(CX, PB - 190, DOT_R))
    add(0x2A26, plus | stilde(CX, PB - 75 - 125))
    two_ = letter("2", 0.44, x=pb[2] + 40, y=PB - 300)
    add(0x2A27, plus | two_, round(two_.bounds[2] + 150))
    add(0x2A28, plus | poly([(CX, A + 40), (CX - 260, A - 370), (CX + 260, A - 370)]))
    comma = B.shape("comma")
    cb = comma.bounds
    add(0x2A29, minus | comma.t(CX - (cb[0] + cb[2]) / 2 + 20, A + 83 + 110 - cb[1]))
    add(0x2A2A, minus | dot(CX, A - 340, DOT_R))
    fd = dot(CX - 255, A + 340, DOT_R) | dot(CX + 255, A - 340, DOT_R)
    add(0x2A2B, minus | fd)
    add(0x2A2C, minus | fd.flipx(CX))

    # plus / times in a half circle
    R, cw = 600, 150
    HC = 720                                             # centre of the circle
    def half_rim(inner, adv=1400):
        return arc(HC, A, R - cw / 2, R - cw / 2, 68, 292, cw) | inner
    in_plus = cross(HC + 60, A, 350, cw)
    in_times = saltire(HC + 60, A, 300, cw)
    pair(0x2A2D, 0x2A2E, half_rim(in_plus), 1400)
    pair(0x2A34, 0x2A35, half_rim(in_times), 1400)

    TT, TB = tb[3], tb[1]
    add(0x2A30, times | dot(CX + 2, TT + 90, DOT_R))
    add(0x2A31, on_axis(times | hbar(tb[0], tb[2], TB - GAP - SW / 2, SW)))
    add(0x2A32, times | hbar(tb[0] + 60, tb[2] - 60, TB + 75, 150))
    add(0x2A33, smash(CX + 2, A, 400, 140, 165))
    ot = B.glyph("uni2297")
    add(0x2A36, ot.shape | hat(ot.width / 2, ot.bounds[3] + 90, 250, 215), ot.width)
    c2 = 830
    add(0x2A37, ring(c2, A, 605, None, 150) | ring(c2, A, 375, None, MW) | (saltire(c2, A, 300, MW) & ellipse(c2, A, 375)), 2 * c2)

    # operators in a triangle
    tx0, tx1, ty0, ty1 = 150, 1370, A - 520, A + 580
    tcx, tcy = (tx0 + tx1) / 2, ty0 + (ty1 - ty0) * 0.36
    tri = triangle(tx0, tx1, ty0, ty1, 145, "up")
    add(0x2A39, tri | cross(tcx, tcy, 200, 112), tx0 + tx1)
    add(0x2A3A, tri | hbar(tcx - 200, tcx + 200, tcy, 112), tx0 + tx1)
    add(0x2A3B, tri | saltire(tcx, tcy, 160, 112), tx0 + tx1)

    # interior products, relational composition
    ip = rect(226, A - 300, 1010, A - 300 + SW) | rect(1010 - 172, A - 300, 1010, A + 300)
    pair(0x2A3C, 0x2A3D, ip, 1236)
    add(0x2A3E, semicolon(190, 190 + 480, A - 700, A + 700, 135, 70, 0), 860)

    # =============================================================================================
    # union / intersection variants (the full box of the plain signs)
    # =============================================================================================
    x0, x1, y0, y1 = LAT
    cm = (x0 + x1) / 2
    adv = LAT_ADV
    U, N = cup(x0, x1, y0, y1), cap(x0, x1, y0, y1)
    add(0x2A40, N | dot(cm, A - 110, DOT_R), adv)
    add(0x2A41, U | hbar(cm - 260, cm + 260, A + 110, 140), adv)
    over = hbar(x0, x1, y1 + GAP + SW / 2, SW)
    add(0x2A42, on_axis(U | over), adv)
    add(0x2A43, on_axis(N | over), adv)
    add(0x2A44, N | wedge_sym(cm - 250, cm + 250, y0, y0 + 520, MW, 45), adv)
    add(0x2A45, U | vee(cm - 250, cm + 250, y1 - 520, y1, MW, 45), adv)
    # stacked small cups and caps
    sx0, sx1, sh_ = cm - 380, cm + 380, 560
    su, sn = cup(sx0, sx1, 0, sh_), cap(sx0, sx1, 0, sh_)
    sbar = hbar(sx0, sx1, 0, SW)
    add(0x2A46, vstack([su, sn], GAP), adv)
    add(0x2A47, vstack([sn, su], GAP), adv)
    add(0x2A48, vstack([su, sbar, sn], GAP), adv)
    add(0x2A49, vstack([sn, sbar, su], GAP), adv)
    # two cups side by side, joined
    cwd, ch2 = 720, 400
    tc = cup(x0, x0 + cwd, A - ch2, A + ch2) | cup(x0 + cwd - SW, x0 + 2 * cwd - SW, A - ch2, A + ch2)
    add(0x2A4A, tc, 2 * x0 + 2 * cwd - SW)
    add(0x2A4B, tc.flipy(A), 2 * x0 + 2 * cwd - SW)
    serif = hbar(x0 - 95, x1 + 95, y1 - SW / 2, SW)
    add(0x2A4C, (U | serif).t(60, 0), adv + 120)
    add(0x2A4D, (U | serif).flipy(A).t(60, 0), adv + 120)
    sq2 = sqcup(x0 - 40, x1 + 40, y0, y1, 150) | sqcup(x0 + 260, x1 - 260, y0 + 300, y1, 150)
    add(0x2A4F, sq2, adv)
    add(0x2A4E, sq2.flipy(A), adv)
    add(0x2A50, (U | serif | smash(cm, A + 110, 250, 92, 125)).t(60, 0), adv + 120)

    # =============================================================================================
    # logical and / or variants
    # =============================================================================================
    V, L = vee(x0, x1, y0, y1), wedge_sym(x0, x1, y0, y1)
    add(0x2A51, L | dot(cm, y1 + 70 + DOT_R, DOT_R), adv)
    add(0x2A52, V | dot(cm, y1 + 70 + DOT_R, DOT_R), adv)
    # nested pair: the inner sign is the outer one moved along its own axis
    dxn = 330
    dyn = dxn * (y1 - y0) / ((x1 - x0 + 80) / 2)
    LL = wedge_sym(x0 - 40, x1 + 40, y0, y1, 150, 55) | wedge_sym(x0 - 40 + dxn, x1 + 40 - dxn, y0, y1 - dyn, 150, 55)
    add(0x2A53, LL, adv)
    add(0x2A54, LL.flipy(A), adv)
    ww, off = 820, 420
    LX = wedge_sym(x0, x0 + ww, y0, y1, 150, 55) | wedge_sym(x0 + off, x0 + off + ww, y0, y1, 150, 55)
    add(0x2A55, LX, 2 * x0 + off + ww)
    add(0x2A56, LX.flipy(A), 2 * x0 + off + ww)
    # sloping large or / and
    sw_ = 860
    diag = line((x0 + 86, y0 - 173), (x0 + sw_ - 60, y1 + 60), 173) & rect(x0, y0, x0 + sw_, y1)
    sv = rect(x0, y0, x0 + 172, y1) | diag
    add(0x2A57, sv, 2 * x0 + sw_)
    add(0x2A58, sv.flipx(x0 + sw_ / 2).flipy(A), 2 * x0 + sw_)
    vw = 420
    add(0x2A59, vee(cm - vw, cm + vw, A - 330, y1 + 60, 150, 55) | wedge_sym(cm - vw, cm + vw, y0 - 60, A + 330, 150, 55), adv)
    add(0x2A5A, L | vbar(cm, y0, y1 - 200, 150), adv)
    add(0x2A5B, V | vbar(cm, y0 + 200, y1, 150), adv)
    dash = hbar(x0 - 40, x1 + 40, A - 130, 150)
    add(0x2A5C, L | dash, adv)
    add(0x2A5D, V | dash.flipy(A), adv)
    lat = lambda f: (lambda a, b, yc, H: f(a, b, yc - H, yc + H))
    HL = (y1 - y0) / 2
    add(0x2A5F, understack(lat(wedge_sym), "bar", HL, None, x0, x1), adv)
    add(0x2A60, understack(lat(wedge_sym), "bars", HL, None, x0, x1), adv)
    add(0x2A63, understack(lat(vee), "bars", HL, None, x0, x1), adv)
    add(0x2A5E, understack(lat(vee), "bars", HL, None, x0, x1, flip=True), adv)
    add(0x2A62, understack(lat(wedge_sym), "bars", HL, None, x0, x1, flip=True), adv)
    add(0x2A61, vstack([vee(CX - 300, CX + 300, 0, 620, 150, 55), hbar(CX - 300, CX + 300, 0, 150)], 100))
    # domain / range antirestriction
    tl = triangle(330, 1334, A - 540, A + 540, 150, "left")
    pair(0x2A64, 0x2A65, tl | hbar(180, 1334, A, 150), 1560)

    # =============================================================================================
    # equality family
    # =============================================================================================
    eq = equals()
    equiv = bar(A + TRI_OFF) | bar(A) | bar(A - TRI_OFF)
    dt = lambda x, y: dot(x, y, DOT_R)
    etop, ebot = A + EQ_OFF + 83 + 190, A - EQ_OFF - 83 - 190        # dots over / under '=', as in relations.py
    add(0x2A67, equiv | dt(CX, A + TRI_OFF + 83 + 190))
    vs = lambda x: vbar(x, A - TRI_OFF - 83 - 120, A + TRI_OFF + 83 + 120, 150)
    add(0x2A68, equiv | vs(CX - 175) | vs(CX + 175))
    add(0x2A69, equiv | vs(CX - 270) | vs(CX) | vs(CX + 270))
    add(0x2A6B, tilde(A) | dot(CX - 330, A - 360, 130) | dot(CX + 330, A + 360, 130))
    add(0x2A6C, tilde(A + TRI_OFF + 10) | bar(A) | tilde(A - TRI_OFF - 10))
    cong = B.glyph("uni2245")
    add(0x2A6D, cong.shape | dt(CX, cong.bounds[3] + 75 + DOT_R))
    ast = B.shape("asterisk")
    ab = ast.bounds
    ast = small(ast.t(-(ab[0] + ab[2]) / 2, -ab[1]), 0.62, 150, MW)
    add(0x2A6E, eq | ast.t(CX, A + EQ_OFF + 83 + 110 - ast.bounds[1]))
    apx = B.glyph("approxequal")
    add(0x2A6F, apx.shape | hat(CX, apx.bounds[3] + 110, 240, 215))
    add(0x2A70, tilde(A + 490) | tilde(A + 90) | bar(A - 315) | bar(A - 315 - PITCH))
    two_bars = bar(PITCH / 2) | bar(-PITCH / 2)
    add(0x2A71, vstack([two_bars, plus], GAP))
    add(0x2A72, vstack([plus, two_bars], GAP))
    add(0x2A73, vstack([two_bars, tilde(0)], 100))
    EW, EG = OPR - OPL, 150
    add(0x2A75, eq | eq.t(EW + EG, 0), OPW + EW + EG)
    add(0x2A76, eq | eq.t(EW + EG, 0) | eq.t(2 * (EW + EG), 0), OPW + 2 * (EW + EG))
    add(0x2A77, eq | dt(CX - 170, etop) | dt(CX + 170, etop) | dt(CX - 170, ebot) | dt(CX + 170, ebot))
    y4 = A + TRI_OFF + 83 + 175
    add(0x2A78, equiv | dot(CX - 396, y4, 100) | dot(CX - 132, y4, 100) | dot(CX + 132, y4, 100) | dot(CX + 396, y4, 100))
    hump = lambda y: arc(CX, y, 215, 215, 0, 180, SW)
    cut = lambda y: rect(CX - 215 + 83, y - 100, CX + 215 - 83, y + 100)
    add(0x2AAE, on_axis((bar(A + TRI_OFF) - cut(A + TRI_OFF)) | hump(A + TRI_OFF) | bar(A) | bar(A - TRI_OFF)))

    # =============================================================================================
    # orderings
    # =============================================================================================
    CX0, CX1, CH = CHEV
    Lf = lambda x0, x1, yc, H: less(x0, x1, yc, H, 173, 63)
    Gf = lambda x0, x1, yc, H: greater(x0, x1, yc, H, 173, 63)
    L0, G0 = Lf(CX0, CX1, 0, CH), Gf(CX0, CX1, 0, CH)          # full-size chevrons of the stacked forms
    SH, SG = 400, 100                                           # two signs sharing the height: 3/4 size
    l0, g0 = less(CX0, CX1, 0, SH, 170, 63), greater(CX0, CX1, 0, SH, 170, 63)
    ubar = hbar(CX0, CX1, 0, SW)
    ubars = hbar(CX0, CX1, PITCH / 2, SW) | hbar(CX0, CX1, -PITCH / 2, SW)
    til = tilde(0)
    TG = 45                                                     # sign to tilde, as in kit.understack
    lt, gt = B.shape("less"), B.shape("greater")
    lb = lt.bounds
    # circle inside, question mark above
    pair(0x2A79, 0x2A7A, lt | ring(lb[2] - 215, A, 140, None, 120))
    q = letter("?", 0.36, cx=0, y=0, grow=14)
    qb = q.bounds
    qx = lb[0] + 215
    add(0x2A7B, lt | q.t(qx, A + 395 - qb[1]))
    add(0x2A7C, gt | q.t(OPW - qx, A + 395 - qb[1]))
    # slanted equal with dots
    se, sey = slant_eq()
    pair(0x2A7F, 0x2A80, se | dt(CX1 - 330, sey))
    pair(0x2A81, 0x2A82, se | dt(CX0 + 150, sey + 420))
    pair(0x2A83, 0x2A84, se | dt(CX1 - DOT_R, sey + CH + 75 + DOT_R))
    pair(0x2A97, 0x2A98, (se | dt(CX1 - 330, sey)).flipy(A))
    se2, _ = slant_eq(bars=2)
    pair(0x2AF9, 0x2AFA, se2)
    pair(0x2A9B, 0x2A9C, se2.flipy(A))
    # over similar-or-equal, similar on top
    pair2 = lambda cl, cr, a, b: (add(cl, a), add(cr, b))
    pair2(0x2A8D, 0x2A8E, vstack([L0, til, ubar], [TG, 100]), vstack([G0, til, ubar], [TG, 100]))
    pair2(0x2A8F, 0x2A90, vstack([l0, til, g0], TG), vstack([g0, til, l0], TG))
    pair2(0x2A91, 0x2A92, vstack([l0, g0, ubars], [SG, GAP]), vstack([g0, l0, ubars], [SG, GAP]))
    ses, _ = slant_eq(H=SH, w=170)
    sesg = ses.flipx(CX)
    pair2(0x2A93, 0x2A94, vstack([ses, sesg], 70), vstack([sesg, ses], 70))
    pair2(0x2A99, 0x2A9A, understack(Lf, "bars", CH, None, CX0, CX1, flip=True), understack(Gf, "bars", CH, None, CX0, CX1, flip=True))
    pair2(0x2A9D, 0x2A9E, vstack([til, L0], TG), vstack([til, G0], TG))
    pair2(0x2A9F, 0x2AA0, vstack([til, L0, ubars], [TG, GAP]), vstack([til, G0, ubars], [TG, GAP]))
    # nested chevrons: the inner signs are the outer one moved along its axis
    def nest(n, x1, H, dx, w):
        s_ = (H - 63) / (x1 - 174)
        out = None
        for i in range(n):
            c = less(174 + i * dx, x1, A, 63 + s_ * (x1 - 174 - i * dx), w, 63 if i == 0 else 50)
            out = c if out is None else out | c
        return out
    pair(0x2AA1, 0x2AA2, nest(2, 1400, 600, 560, 150), 1400 + 174)
    pair(0x2AF7, 0x2AF8, nest(3, 1640, 640, 520, 140), 1640 + 174)
    ll = B.glyph("uni226A")
    lls = ll.shape
    add(0x2AA3, on_axis(lls | hbar(lls.bounds[0], lls.bounds[2], lls.bounds[1] - GAP - SW / 2, SW)), ll.width)
    gl_off = 944 - 430
    add(0x2AA4, gt | lt.t(gt.bounds[2] - 430 - lb[0], 0), round(gt.bounds[2] - 430 + 944 + 237))
    add(0x2AA5, gt | lt.t(gt.bounds[2] + 70 - lb[0], 0), round(gt.bounds[2] + 70 + 944 + 237))
    # closed by a curve
    XJ, RC = 880, 270
    def closed(yc, H=CH):
        return Lf(CX0, XJ, yc, H) | arc(XJ - 1, yc, RC, H - SW / 2, -90, 90, SW)
    CADV = XJ + RC + 83 + 180
    pair(0x2AA6, 0x2AA7, closed(A), CADV)
    sec, secy = slant_eq(CX0, XJ, CH)
    pair(0x2AA8, 0x2AA9, sec | arc(XJ - 1, secy, RC, CH - SW / 2, -90, 90, SW), CADV)
    # smaller than / larger than
    smt_f = lambda x0, x1, yc, H: Lf(x0, x1, yc, H) | hbar(x0 + 120, x1, yc, SW)
    pair(0x2AAA, 0x2AAB, smt_f(lb[0], lb[2], A, CH))
    pair(0x2AAC, 0x2AAD, understack(smt_f, "bar", CH, None, CX0, CX1))
    # double precedes
    pr = prec()
    w2 = OPW + 440
    pair(0x2ABB, 0x2ABC, pr | pr.t(440, 0), w2)

    # =============================================================================================
    # subsets
    # =============================================================================================
    SCX = SUB_CX
    sub = subset()
    def spair(cl, cr, sh, width=SUB_ADV):
        add(cl, sh, width)
        add(cr, sh.flipx(width / 2), width)
    spair(0x2ABF, 0x2AC0, vstack([sub, cross(SCX + 60, 0, 235, MW)], 70))
    spair(0x2AC1, 0x2AC2, vstack([sub, saltire(SCX + 60, 0, 195, MW)], 80))
    sube = B.glyph("uni2286")
    spair(0x2AC3, 0x2AC4, sube.shape | dt(SCX + 40, sube.bounds[3] + 75 + DOT_R))
    hook = rect(OPL, A - SUB_H, OPL + SW, A + SUB_H) | rect(OPL, A + SUB_H - SW, SUB_X1, A + SUB_H) | rect(OPL, A - SUB_H, OPL + 560, A - SUB_H + SW)
    spair(0x2ACD, 0x2ACE, hook)
    csub = lambda x0, x1, yc, H: subset(x0, x1, yc, H) | rect(x1 - SW, yc - H, x1, yc + H)
    spair(0x2ACF, 0x2AD0, csub(OPL, SUB_X1, A, SUB_H))
    spair(0x2AD1, 0x2AD2, understack(csub, "bar", SUB_H))
    HS2 = 440
    ssub = subset(OPL, SUB_X1, 0, HS2)
    ssup = ssub.flipx(SCX)
    add(0x2AD3, vstack([ssub, ssup], SG), SUB_ADV)
    add(0x2AD4, vstack([ssup, ssub], SG), SUB_ADV)
    add(0x2AD5, vstack([ssub, ssub], SG), SUB_ADV)
    add(0x2AD6, vstack([ssup, ssup], SG), SUB_ADV)
    sup = sub.flipx(SCX)
    SWD = SUB_X1 - OPL
    add(0x2AD7, sup | sub.t(SWD + 130, 0), SUB_ADV + SWD + 130)
    add(0x2AD8, sup | sub.t(SWD + 330, 0) | hbar(SUB_X1 - SW, OPL + SWD + 330 + SW, A, SW), SUB_ADV + SWD + 330)

    # =============================================================================================
    # forks, tacks, turnstiles
    # =============================================================================================
    el = subset(mid=True)
    fv = el.rot(-90, (SCX, A))
    fb = fv.bounds
    add(0x2AD9, on_axis(fv.t(226 - fb[0], 0)), round(fb[2] - fb[0] + 452))
    FKW, FKT = 330, 300                       # pitchfork: half width of the cap, its top above the axis
    pf_cap = cap(CX - FKW, CX + FKW, A - 480, A + FKT)
    add(0x2ADA, on_axis(pf_cap | vbar(CX, A - 480, A + 640, SW) | hbar(CX - 270, CX + 270, A + 640 - SW / 2, SW)))
    add(0x2ADB, on_axis(pf_cap | vbar(CX, A - 660, A + 480, SW)))
    nf = cup(CX - 300, CX + 300, A - 330, A + 290, 150) | vbar(CX, A - 330 + 10, A + 400, 150)
    add(0x2ADD, nf)
    add(0x2ADC, nf | slash(A - 520, A + 560, CX, A + 20, w=140, slope=0.62))
    T0, T1, TH = 226, 1190, SUB_H             # turnstile box of relations.py
    TADV = T0 + T1
    stem = lambda x, lo=A - TH, hi=A + TH: vbar(x, lo, hi, 172)
    hb = lambda xa, xb, y=A: hbar(xa, xb, y, SW)
    srt = B.glyph("uni22A6")                  # short right tack
    add(0x2ADE, srt.shape.flipx(srt.width / 2), srt.width)
    STW, STH = 400, 300                       # short tacks: half width, half height
    sdt = hbar(TADV / 2 - STW, TADV / 2 + STW, A + STH - SW / 2, SW) | vbar(TADV / 2, A - STH, A + STH, 172)
    add(0x2ADF, sdt, TADV)
    add(0x2AE0, sdt.flipy(A), TADV)
    perp = B.glyph("uni22A5")
    pbb = perp.bounds
    s_ = letter("s", 0.56, x=TADV / 2 + 86 + 70, y=pbb[1] + SW + 70)
    add(0x2AE1, perp.shape | s_ | hbar(pbb[0], s_.bounds[2] + 10, pbb[1] + SW / 2, SW), round(s_.bounds[2] + 10 + pbb[0]))
    add(0x2AE2, stem(T0 + 86) | hb(T0, T1, A + TRI_OFF) | hb(T0, T1) | hb(T0, T1, A - TRI_OFF), TADV)
    for cp, base in ((0x2AE3, 0x22A9), (0x2AE4, 0x22A8), (0x2AE5, 0x22AB)):
        g = B.glyph(B.uname(base))
        add(cp, g.shape.flipx(g.width / 2), g.width)
    add(0x2AE6, stem(T0 + 86) | stem(T0 + 86 + 330) | hb(T0, T1 + 130), TADV + 130)
    BW = 440                                  # half width of the barred tacks
    c_ = TADV / 2
    bv = hbar(c_ - BW, c_ + BW, PITCH, SW) | hbar(c_ - BW, c_ + BW, 0, SW) | vbar(c_, -460, 0, 172)
    add(0x2AE7, on_axis(bv), TADV)
    add(0x2AE8, on_axis(bv.flipy(0)), TADV)
    add(0x2AE9, on_axis(hbar(c_ - BW, c_ + BW, PITCH, SW) | hbar(c_ - BW, c_ + BW, 0, SW) | vbar(c_, -400, 0, 172) | vbar(c_, PITCH, PITCH + 400, 172)), TADV)
    tee2 = hbar(T0 - 30, T1 + 30, A + TH - SW / 2, SW) | stem(c_ - 175) | stem(c_ + 175)
    add(0x2AEA, tee2, TADV)
    add(0x2AEB, tee2.flipy(A), TADV)
    # double stroke not sign
    nb = B.glyph("logicalnot").bounds
    drop = (nb[3] - nb[1]) - SW
    nn = (rect(nb[0], PITCH - SW / 2, nb[2], PITCH + SW / 2) | rect(nb[0], -SW / 2, nb[2], SW / 2)
          | rect(nb[2] - 172, -SW / 2 - drop, nb[2], PITCH + SW / 2))
    pair(0x2AEC, 0x2AED, on_axis(nn))
    # divides and parallel variants (operator height, as in relations.py)
    VH = 620
    vb = lambda x: vbar(x, A - VH, A + VH, 160)
    add(0x2AEE, vb(360) | slash(A - 250, A + 250, 360, A, w=150, slope=-1.15), 720)
    cr_ = 205                                 # outer radius of the circle on a stem
    cm_ = ring(300, A + VH - cr_, cr_ - 65, None, 130) | vbar(300, A - VH, A + VH - 2 * cr_ + 20, 160)
    add(0x2AEF, cm_, 600)
    add(0x2AF0, cm_.flipy(A), 600)
    tc_ = (hbar(T0 - 30, T1 + 30, A + TH - SW / 2, SW) | vbar(c_, A - TH + 2 * cr_ - 20, A + TH, 172)
           | ring(c_, A - TH + cr_, cr_ - 65, None, 130))
    add(0x2AF1, tc_, TADV)
    add(0x2AF2, vb(330) | vb(680) | hbar(140, 870, A, 150), 1010)
    add(0x2AF3, vb(330) | vb(770) | small(til0, 0.9, SW, 150, (CX, 0)).t(550 - CX, A), 1100)
    add(0x2AF4, vb(280) | vb(630) | vb(980), 1260)
    add(0x2AF5, vb(330) | vb(680) | vb(1030) | hbar(140, 1220, A, 150), 1360)
    add(0x2AF6, dot(290, A + 450, 125) | dot(290, A, 125) | dot(290, A - 450, 125), 580)
    sl = lambda x: slash(A - VH, A + VH, x, A, w=165, slope=0.45)
    add(0x2AFB, sl(420) | sl(760) | sl(1100), 1520)
    add(0x2AFE, rect(210, A - VH, 610, A + VH) - rect(210 + 150, A - VH + 150, 610 - 150, A + VH - 150), 820)
