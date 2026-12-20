"""Shared building blocks for symbols, all dimensioned from Inter's own operators."""
import math

from .core import AXIS, OPC, OPL, OPR, OPW, SW
from .geom import (BIG, Shape, arc, curve, dot, ellipse, hbar, line, poly, polyline, rect, ring, union, vbar, wedge)

CX = 678            # optical centre of Inter's operators inside their 1355 advance
EQ_OFF = 217        # '=' bars sit at AXIS +- 217
TRI_OFF = 385       # spacing for three stacked strokes (identical-to, congruent ...)
NEG_SLOPE = 0.401   # dx/dy of the slash in Inter's own not-equal sign
DOT_R = 115         # radius of small dots (therefore, dotted relations ...)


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


def subset(x0=OPL, x1=1090, yc=AXIS, H=460, w=SW, mid=False):
    """Subset / element-of: half ring on the left with straight arms."""
    r = H - w / 2
    cx = x0 + w / 2 + r
    s = arc(cx, yc, r, r, 90, 270, w) | rect(cx - 1, yc + H - w, x1, yc + H) | rect(cx - 1, yc - H, x1, yc - H + w)
    if mid:
        s = s | hbar(x0 + w / 2, x1, yc, w)
    return s


def sqsubset(x0=OPL, x1=1090, yc=AXIS, H=460, w=SW):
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
