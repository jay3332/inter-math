"""Shared building blocks for symbols, all dimensioned from Inter's own operators."""
import math

from .core import AXIS, OPC, OPL, OPR, OPW, SW
from .geom import (BIG, Shape, arc, curve, dot, ellipse, hbar, line, poly, polyline, rect, ring, union, vbar, wedge)

CX = 678            # optical centre of Inter's operators inside their 1355 advance
EQ_OFF = 217        # '=' bars sit at AXIS +- 217
TRI_OFF = 385       # spacing for three stacked strokes (identical-to, congruent ...)
NEG_SLOPE = 0.401   # dx/dy of the slash in Inter's own not-equal sign
DOT_R = 115         # radius of small dots (therefore, dotted relations ...)

# Set and lattice symbols are larger than the arithmetic operators, as in other math fonts: Inter's own
# + = < are about x-height tall, these reach four fifths of the cap height.
SUB_X1 = 1296       # right end of the subset / element-of family (left end is OPL)
SUB_H = 590         # its half height
SUB_ADV = OPL + SUB_X1
SUB_CX = SUB_ADV / 2
LAT = (228, 1268, AXIS - 620, AXIS + 620)   # box of union, intersection, logical and / or
LAT_ADV = LAT[0] + LAT[1]
TIL_H = 380         # height of Inter's tilde
TRI = (176, 1180, 540)    # x extent and half height of the triangle relations (normal subgroup); as tall as < and >
STACK_GAP = 117     # clear space between a sign and the bar under it (as in Inter's own less-or-equal)
BAR_PITCH = 282     # centre to centre distance of two bars under a sign
CHEV = (206, 1150, 539)   # x extent and half height of a less-than / greater-than sign inside a stacked relation


def bar(yc, x0=OPL, x1=OPR, w=SW):
    return hbar(x0, x1, yc, w)


def equals(yc=AXIS, x0=OPL, x1=OPR, off=EQ_OFF, w=SW):
    return bar(yc + off, x0, x1, w) | bar(yc - off, x0, x1, w)


def slash(y0=46, y1=1118, cx=675, cy=582, w=164, slope=NEG_SLOPE):
    """Negation stroke with horizontal terminals, as in Inter's not-equal."""
    xa = cx + (y0 - cy) * slope
    xb = cx + (y1 - cy) * slope
    return poly([(xa - w / 2, y0), (xa + w / 2, y0), (xb + w / 2, y1), (xb - w / 2, y1)])


def negate(shape, cx=None, over=120, slope=NEG_SLOPE, lo=None, hi=None):
    b = shape.bounds
    cx = (b[0] + b[2]) / 2 if cx is None else cx
    cy = (b[1] + b[3]) / 2
    lo = min(46, b[1] - over) if lo is None else lo
    hi = max(1118, b[3] + over) if hi is None else hi
    return shape | slash(lo, hi, cx, cy, slope=slope)


def vnegate(shape, cx=None, over=130):
    """Negate with a vertical stroke (used for arrows and a few relations)."""
    b = shape.bounds
    cx = (b[0] + b[2]) / 2 if cx is None else cx
    return shape | vbar(cx, b[1] - over, b[3] + over, SW)


def less(x0=174, x1=1118, yc=AXIS, H=539, w=173, blunt=63):
    """Inter-style '<': mitred inside, blunt apex, vertical terminals."""
    s = (H - blunt) / (x1 - x0)
    tv = w * math.sqrt(1 + s * s)
    xi = x1 - (H - tv) / s
    return poly([(x0, yc - blunt), (x1, yc - H), (x1, yc - H + tv), (xi, yc),
                 (x1, yc + H - tv), (x1, yc + H), (x0, yc + blunt)])


def greater(x0=237, x1=1181, yc=AXIS, H=539, w=173, blunt=63):
    return less(x0, x1, yc, H, w, blunt).flipx((x0 + x1) / 2)


def slant_eq(x0=CHEV[0], x1=CHEV[1], H=CHEV[2], w=173, blunt=63, bars=1):
    """Less-than over a bar (or two) parallel to its lower arm, centred on the axis.
    Returns (shape, yc of the chevron); mirror it for greater-than, flip it for the bar-on-top forms."""
    s = (H - blunt) / (x1 - x0)
    k = math.sqrt(1 + s * s)
    tv, gv, pv = SW * k, STACK_GAP * k, BAR_PITCH * k
    yc = AXIS + (gv + (bars - 1) * pv + tv) / 2
    sh = less(x0, x1, yc, H, w, blunt)
    for i in range(bars):
        yl = yc - blunt - gv - i * pv
        sh = sh | poly([(x0, yl), (x1, yl - (H - blunt)), (x1, yl - (H - blunt) - tv), (x0, yl - tv)])
    return sh, yc


def subset(x0=OPL, x1=SUB_X1, yc=AXIS, H=SUB_H, w=SW, mid=False):
    """Subset / element-of: half ring on the left with straight arms."""
    r = H - w / 2
    cx = x0 + w / 2 + r
    s = arc(cx, yc, r, r, 90, 270, w) | rect(cx - 1, yc + H - w, x1, yc + H) | rect(cx - 1, yc - H, x1, yc - H + w)
    if mid:
        s = s | hbar(x0 + w / 2, x1, yc, w)
    return s


def sqsubset(x0=OPL, x1=SUB_X1, yc=AXIS, H=SUB_H, w=SW):
    return rect(x0, yc - H, x0 + w, yc + H) | rect(x0, yc + H - w, x1, yc + H) | rect(x0, yc - H, x1, yc - H + w)


def prec(x0=OPL, x1=1130, yc=AXIS, H=480, w=SW):
    """Curved 'precedes' sign: two strokes fanning out from a point."""
    L = x1 - x0
    ext = 80
    segs = []
    for sgn in (1, -1):
        p0 = (x0 - 30, yc)
        p3 = (x1 + ext * 0.45, yc + sgn * (H - w * 0.42 + ext * 0.9))
        c1 = (x0 + 0.52 * L, yc + sgn * 0.05 * H)
        c2 = (x0 + 0.86 * L, yc + sgn * 0.52 * H)
        segs.append(curve([(p0, c1, c2, p3)], w))
    s = (segs[0] | segs[1] | rect(x0 - 30, yc - w / 2, x0 + 60, yc + w / 2)) & rect(x0, yc - H, x1, yc + H)
    return s


def understack(top, kind, H, tilde=None, x0=OPL, x1=SUB_X1, slashed=False, flip=False):
    """A sign over one or two bars or tildes.  The sign keeps the size it has on its own (H is its
    half height) and the whole is centred on the axis, so stacked relations are taller than plain ones.

    top(x0, x1, yc, H) draws the sign; kind is "bar", "bars", "sim" or "approx"; tilde(yc) draws a
    tilde of the right width when the kind needs one.  slashed adds the short stroke of the
    'not equal' forms through the lower part; flip puts the bars on top instead."""
    under, pitch, n, gap, ext = {"bar": (SW, 0, 1, STACK_GAP, 245), "bars": (SW, BAR_PITCH, 2, STACK_GAP, 345),
                                 "sim": (TIL_H, 0, 1, 45, 290), "approx": (TIL_H, 340, 2, 45, 445)}[kind]
    total = 2 * H + gap + under + (n - 1) * pitch
    bottom = AXIS - total / 2
    ys = [bottom + under / 2 + i * pitch for i in range(n)]
    sh = top(x0, x1, ys[-1] + under / 2 + gap + H, H)
    for y in ys:
        sh = sh | (hbar(x0, x1, y, SW) if under == SW else tilde(y))
    if slashed:
        m = sum(ys) / n
        sh = sh | slash(m - ext, m + ext, (x0 + x1) / 2, m, w=140)
    return sh.flipy(AXIS) if flip else sh


def cup(x0, x1, y0, y1, w=SW):
    """U shape (union) inside the box."""
    r = (x1 - x0 - w) / 2
    cx = (x0 + x1) / 2
    cy = y0 + w / 2 + r
    return arc(cx, cy, r, r, 180, 360, w) | rect(x0, cy - 1, x0 + w, y1) | rect(x1 - w, cy - 1, x1, y1)


def cap(x0, x1, y0, y1, w=SW):
    return cup(x0, x1, y0, y1, w).flipy((y0 + y1) / 2)


def sqcup(x0, x1, y0, y1, w=SW):
    return rect(x0, y0, x0 + w, y1) | rect(x1 - w, y0, x1, y1) | rect(x0, y0, x1, y0 + w)


def vee(x0, x1, y0, y1, w=173, blunt=63):
    """Logical-or shape: '<' turned to point down."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    s = less(0, y1 - y0, 0, (x1 - x0) / 2, w, blunt)        # points left, apex at origin
    return s.rot(90).t(cx, y0)


def wedge_sym(x0, x1, y0, y1, w=173, blunt=63):
    return vee(x0, x1, y0, y1, w, blunt).flipy((y0 + y1) / 2)


def circled(inner, r=545, w=150, cx=0, cy=0):
    return ring(cx, cy, r - w / 2, None, w) | (inner & ellipse(cx, cy, r - w / 2))


def boxed(inner, h=500, w=150, cx=0, cy=0):
    outer = rect(cx - h, cy - h, cx + h, cy + h)
    return (outer - rect(cx - h + w, cy - h + w, cx + h - w, cy + h - w)) | (inner & outer)


def star(cx, cy, R, r=None, n=5, rot=90):
    r = R * 0.382 if r is None else r
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180 / n)
        rad = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return poly(pts)


def triangle(x0, x1, y0, y1, w=None, direction="up"):
    """Triangle in a box; outlined with stroke w, or filled if w is None."""
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    pts = {"up": [(x0, y0), (x1, y0), (cx, y1)], "down": [(x0, y1), (cx, y0), (x1, y1)],
           "left": [(x1, y0), (x1, y1), (x0, cy)], "right": [(x0, y0), (x1, cy), (x0, y1)]}[direction]
    outer = poly(pts)
    if w is None:
        return outer
    # inset by w: offset each edge inward
    n = len(pts)
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
    sign = 1 if area > 0 else -1
    lines = []
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[(i + 1) % n]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy)
        nx, ny = -dy / L * sign, dx / L * sign
        lines.append(((ax + nx * w, ay + ny * w), (dx, dy)))
    inner = []
    for i in range(n):
        (p, d), (q, e) = lines[i - 1], lines[i]
        det = d[0] * e[1] - d[1] * e[0]
        t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / det
        inner.append((p[0] + d[0] * t, p[1] + d[1] * t))
    return outer - poly(inner)


def diamond(cx, cy, rx, ry=None, w=None):
    ry = rx if ry is None else ry
    outer = poly([(cx - rx, cy), (cx, cy - ry), (cx + rx, cy), (cx, cy + ry)])
    if w is None:
        return outer
    k = w * math.hypot(rx, ry)
    return outer - poly([(cx - rx + k / ry, cy), (cx, cy - ry + k / rx), (cx + rx - k / ry, cy), (cx, cy + ry - k / rx)])


def centre_on(shape, cx=None, cy=None):
    b = shape.bounds
    dx = 0 if cx is None else cx - (b[0] + b[2]) / 2
    dy = 0 if cy is None else cy - (b[1] + b[3]) / 2
    return shape.t(dx, dy)


def fit_width(shape, lsb=None, rsb=None, default=160):
    """Return (shape shifted so its left bearing is lsb, advance)."""
    lsb = default if lsb is None else lsb
    rsb = lsb if rsb is None else rsb
    b = shape.bounds
    return shape.t(lsb - b[0], 0), (b[2] - b[0]) + lsb + rsb
