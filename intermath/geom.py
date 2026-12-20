"""Small constructive-geometry kit used to draw Inter Math's symbols.

Every symbol is built from a handful of primitives (bars, rings, arcs, strokes
along a skeleton) combined with boolean operations, so stroke weights and
terminals stay consistent across the whole font.
"""
import math

import pathops
from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.transformPen import TransformPen

KAPPA = 0.5522847498307936
BIG = 20000


class Shape:
    """A filled region (wrapper around a skia path) with boolean operators."""

    __slots__ = ("path",)

    def __init__(self, path=None):
        self.path = path if path is not None else pathops.Path()

    # -- construction -----------------------------------------------------
    @classmethod
    def from_ops(cls, ops):
        s = cls()
        RecordingPen.replay  # noqa (documentation hint)
        rp = RecordingPen()
        rp.value = list(ops)
        rp.replay(s.path.getPen())
        return s

    def copy(self):
        return self.transform(Transform())

    def pen(self):
        return self.path.getPen()

    # -- booleans ---------------------------------------------------------
    def _op(self, other, kind):
        return Shape(pathops.op(self.path, other.path, kind, fix_winding=True, keep_starting_points=False))

    def __or__(self, other):
        return self._op(other, pathops.PathOp.UNION)

    def __and__(self, other):
        return self._op(other, pathops.PathOp.INTERSECTION)

    def __sub__(self, other):
        return self._op(other, pathops.PathOp.DIFFERENCE)

    def __xor__(self, other):
        return self._op(other, pathops.PathOp.XOR)

    __add__ = __or__

    # -- transforms -------------------------------------------------------
    def transform(self, t):
        out = Shape()
        self.path.draw(TransformPen(out.path.getPen(), t))
        return out

    def t(self, dx=0, dy=0):
        return self.transform(Transform().translate(dx, dy))

    def scale(self, sx, sy=None, origin=(0, 0)):
        sy = sx if sy is None else sy
        ox, oy = origin
        return self.transform(Transform().translate(ox, oy).scale(sx, sy).translate(-ox, -oy))

    def rot(self, deg, origin=(0, 0)):
        ox, oy = origin
        return self.transform(Transform().translate(ox, oy).rotate(math.radians(deg)).translate(-ox, -oy))

    def skew(self, tan, origin_y=0):
        """Horizontal shear: x += tan * (y - origin_y)."""
        return self.transform(Transform(1, 0, tan, 1, -tan * origin_y, 0))

    def flipx(self, cx=0):
        """Mirror left-right about the vertical line x = cx."""
        return self.transform(Transform(-1, 0, 0, 1, 2 * cx, 0))

    def flipy(self, cy=0):
        """Mirror top-bottom about the horizontal line y = cy."""
        return self.transform(Transform(1, 0, 0, -1, 0, 2 * cy))

    # -- queries ----------------------------------------------------------
    @property
    def bounds(self):
        b = self.path.bounds
        return b

    @property
    def empty(self):
        return len(list(self.path.segments)) == 0

    def xspan_at(self, y0, y1):
        """(xmin, xmax) of the part of the shape lying in the band y0..y1."""
        band = self & rect(-BIG, y0, BIG, y1)
        if band.empty:
            return None
        b = band.bounds
        return b[0], b[2]

    def yspan_at(self, x0, x1):
        band = self & rect(x0, -BIG, x1, BIG)
        if band.empty:
            return None
        b = band.bounds
        return b[1], b[3]

    # -- output -----------------------------------------------------------
    def ops(self, ccw=True):
        """Cleaned, integer-rounded outline as RecordingPen operations."""
        p = pathops.Path()
        p.addPath(self.path)
        p.simplify(fix_winding=True, keep_starting_points=False, clockwise=not ccw)
        rp = RecordingPen()
        p.draw(rp)
        return clean_ops(rp.value)


def _r(pt):
    return (int(round(pt[0])), int(round(pt[1])))


def clean_ops(ops):
    """Round to integers, elevate quadratics to cubics, drop degenerate and collinear points."""
    contours, cur, start, last = [], None, None, None
    for op, args in ops:
        if op == "moveTo":
            if cur:
                contours.append(cur)
            start = last = args[0]
            cur = [("m", args[0])]
        elif op == "lineTo":
            cur.append(("l", args[0]))
            last = args[0]
        elif op == "curveTo":
            cur.append(("c", args[0], args[1], args[2]))
            last = args[2]
        elif op == "qCurveTo":
            pts = list(args)
            # split implied on-curve points
            for i in range(len(pts) - 1):
                c = pts[i]
                e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                c1 = (last[0] + 2 / 3 * (c[0] - last[0]), last[1] + 2 / 3 * (c[1] - last[1]))
                c2 = (e[0] + 2 / 3 * (c[0] - e[0]), e[1] + 2 / 3 * (c[1] - e[1]))
                cur.append(("c", c1, c2, e))
                last = e
        elif op in ("closePath", "endPath"):
            if cur:
                contours.append(cur)
            cur = None
    if cur:
        contours.append(cur)

    out = []
    for c in contours:
        segs = []
        p = _r(c[0][1])
        first = p
        for s in c[1:]:
            if s[0] == "l":
                q = _r(s[1])
                if q != p:
                    segs.append(("l", q))
                    p = q
            else:
                a, b, q = _r(s[1]), _r(s[2]), _r(s[3])
                if q == p and a == p and b == p:
                    continue
                # a cubic whose handles lie on the chord is a line
                if _collinear(p, a, q) and _collinear(p, b, q) and _between(p, a, q) and _between(p, b, q):
                    if q != p:
                        segs.append(("l", q))
                else:
                    segs.append(("c", a, b, q))
                p = q
        if p != first:
            segs.append(("l", first))
        # merge collinear consecutive lines (cyclically)
        changed = True
        while changed and len(segs) > 2:
            changed = False
            n = len(segs)
            for i in range(n):
                s0, s1 = segs[i], segs[(i + 1) % n]
                if s0[0] == "l" and s1[0] == "l":
                    prev_pt = segs[i - 1][-1]
                    if _collinear(prev_pt, s0[1], s1[1]) and _between(prev_pt, s0[1], s1[1]):
                        del segs[i]
                        changed = True
                        break
        if len(segs) < 2:
            continue
        startpt = segs[-1][-1]
        out.append(("moveTo", (startpt,)))
        for s in segs[:-1] if segs[-1][0] == "l" else segs:
            if s[0] == "l":
                out.append(("lineTo", (s[1],)))
            else:
                out.append(("curveTo", (s[1], s[2], s[3])))
        out.append(("closePath", ()))
    return out


def _collinear(a, b, c, tol=0.75):
    cross = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d = math.hypot(c[0] - a[0], c[1] - a[1])
    if d == 0:
        return a == b
    return abs(cross) / d <= tol


def _between(a, b, c):
    return min(a[0], c[0]) - 1 <= b[0] <= max(a[0], c[0]) + 1 and min(a[1], c[1]) - 1 <= b[1] <= max(a[1], c[1]) + 1


# ---------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------

def poly(pts):
    s = Shape()
    pen = s.pen()
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()
    return s


def rect(x0, y0, x1, y1):
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    return poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def hbar(x0, x1, yc, w):
    return rect(x0, yc - w / 2, x1, yc + w / 2)


def vbar(xc, y0, y1, w):
    return rect(xc - w / 2, y0, xc + w / 2, y1)


def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    s = Shape()
    pen = s.pen()
    kx, ky = rx * KAPPA, ry * KAPPA
    pen.moveTo((cx + rx, cy))
    pen.curveTo((cx + rx, cy + ky), (cx + kx, cy + ry), (cx, cy + ry))
    pen.curveTo((cx - kx, cy + ry), (cx - rx, cy + ky), (cx - rx, cy))
    pen.curveTo((cx - rx, cy - ky), (cx - kx, cy - ry), (cx, cy - ry))
    pen.curveTo((cx + kx, cy - ry), (cx + rx, cy - ky), (cx + rx, cy))
    pen.closePath()
    return s


def dot(cx, cy, r):
    return ellipse(cx, cy, r, r)


def ring(cx, cy, rx, ry=None, w=100):
    """Elliptical ring whose centre-line has radii rx, ry."""
    ry = rx if ry is None else ry
    return ellipse(cx, cy, rx + w / 2, ry + w / 2) - ellipse(cx, cy, rx - w / 2, ry - w / 2)


def wedge(cx, cy, a0, a1, r=BIG):
    """Pie slice from angle a0 to a1 (degrees, counter-clockwise)."""
    pts = [(cx, cy)]
    n = max(2, int(abs(a1 - a0) / 30) + 2)
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return poly(pts)


def arc(cx, cy, rx, ry, a0, a1, w):
    """Stroked elliptical arc with radial butt ends."""
    if ry is None:
        ry = rx
    return ring(cx, cy, rx, ry, w) & wedge(cx, cy, a0, a1)


def line(p0, p1, w, cap="butt"):
    """Straight stroke. cap: butt | square | h (horizontal cut) | v (vertical cut)."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy * w / 2, ux * w / 2
    if cap == "square":
        x0, y0, x1, y1 = x0 - ux * w / 2, y0 - uy * w / 2, x1 + ux * w / 2, y1 + uy * w / 2
    if cap == "h":  # ends cut horizontally: keep stroke thickness, parallelogram
        hx = (w / 2) / abs(uy)
        return poly([(x0 - hx, y0), (x0 + hx, y0), (x1 + hx, y1), (x1 - hx, y1)])
    if cap == "v":
        vy = (w / 2) / abs(ux)
        return poly([(x0, y0 - vy), (x1, y1 - vy), (x1, y1 + vy), (x0, y0 + vy)])
    return poly([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny)])


def polyline(pts, w, closed=False, join="miter", cap="butt", miter_limit=12):
    """Stroke a straight-segment skeleton."""
    p = pathops.Path()
    pen = p.getPen()
    pen.moveTo(pts[0])
    for q in pts[1:]:
        pen.lineTo(q)
    if closed:
        pen.closePath()
    else:
        pen.endPath()
    caps = {"butt": pathops.LineCap.BUTT_CAP, "round": pathops.LineCap.ROUND_CAP, "square": pathops.LineCap.SQUARE_CAP}
    joins = {"miter": pathops.LineJoin.MITER_JOIN, "round": pathops.LineJoin.ROUND_JOIN, "bevel": pathops.LineJoin.BEVEL_JOIN}
    p.stroke(w, caps[cap], joins[join], miter_limit)
    p.simplify(fix_winding=True, keep_starting_points=False)
    return Shape(p)


# ---------------------------------------------------------------------------
# curved strokes (offsetting cubic skeletons with cubic output)
# ---------------------------------------------------------------------------

def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _split(c, t):
    p0, p1, p2, p3 = c
    a, b, d = _lerp(p0, p1, t), _lerp(p1, p2, t), _lerp(p2, p3, t)
    e, f = _lerp(a, b, t), _lerp(b, d, t)
    g = _lerp(e, f, t)
    return (p0, a, e, g), (g, f, d, p3)


def _pt(c, t):
    return _split(c, t)[0][3]


def _tan(c, t):
    p0, p1, p2, p3 = c
    mt = 1 - t
    x = 3 * mt * mt * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
    y = 3 * mt * mt * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
    L = math.hypot(x, y)
    if L < 1e-9:
        # degenerate handle: fall back to chord-ish direction
        q = _pt(c, min(1, t + 1e-3))
        r = _pt(c, max(0, t - 1e-3))
        x, y = q[0] - r[0], q[1] - r[1]
        L = math.hypot(x, y) or 1
    return (x / L, y / L)


def _offset_seg(c, d0, d1):
    """Approximate offset of one cubic by distance d0 (start) .. d1 (end)."""
    p0, p1, p2, p3 = c
    t0, t3 = _tan(c, 0), _tan(c, 1)
    n0, n3 = (-t0[1], t0[0]), (-t3[1], t3[0])
    q0 = (p0[0] + n0[0] * d0, p0[1] + n0[1] * d0)
    q3 = (p3[0] + n3[0] * d1, p3[1] + n3[1] * d1)
    chord = math.hypot(p3[0] - p0[0], p3[1] - p0[1]) or 1
    s = math.hypot(q3[0] - q0[0], q3[1] - q0[1]) / chord
    h0 = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * s
    h3 = math.hypot(p3[0] - p2[0], p3[1] - p2[1]) * s
    q1 = (q0[0] + t0[0] * h0, q0[1] + t0[1] * h0)
    q2 = (q3[0] - t3[0] * h3, q3[1] - t3[1] * h3)
    return (q0, q1, q2, q3)


def _offset_adaptive(c, d0, d1, tol=0.5, depth=0):
    o = _offset_seg(c, d0, d1)
    m = _pt(c, 0.5)
    tm = _tan(c, 0.5)
    dm = (d0 + d1) / 2
    want = (m[0] - tm[1] * dm, m[1] + tm[0] * dm)
    got = _pt(o, 0.5)
    if depth < 5 and math.hypot(want[0] - got[0], want[1] - got[1]) > tol:
        a, b = _split(c, 0.5)
        return _offset_adaptive(a, d0, dm, tol, depth + 1) + _offset_adaptive(b, dm, d1, tol, depth + 1)
    return [o]


def _seglen(c, n=8):
    L, prev = 0, c[0]
    for i in range(1, n + 1):
        p = _pt(c, i / n)
        L += math.hypot(p[0] - prev[0], p[1] - prev[1])
        prev = p
    return L


def curve(segs, w, w_end=None, cap0="butt", cap1="butt"):
    """Stroke a smooth skeleton.

    segs: list of segments, each (p0, p1) for a line or (p0, c1, c2, p3) for a cubic.
    w may taper linearly (by arc length) to w_end.  Caps: butt | h | v (axis-aligned cut).
    """
    cubics = []
    for s in segs:
        if len(s) == 2:
            a, b = s
            cubics.append((a, _lerp(a, b, 1 / 3), _lerp(a, b, 2 / 3), b))
        else:
            cubics.append(tuple(s))
    w_end = w if w_end is None else w_end
    lens = [_seglen(c) for c in cubics]
    total = sum(lens) or 1
    left, right = [], []
    acc = 0
    for c, L in zip(cubics, lens):
        wa = w + (w_end - w) * acc / total
        wb = w + (w_end - w) * (acc + L) / total
        acc += L
        left += _offset_adaptive(c, wa / 2, wb / 2)
        right += _offset_adaptive(c, -wa / 2, -wb / 2)
    s = Shape()
    pen = s.pen()
    pen.moveTo(left[0][0])
    for q in left:
        pen.curveTo(q[1], q[2], q[3])
    pen.lineTo(right[-1][3])
    for q in reversed(right):
        pen.curveTo(q[2], q[1], q[0])
    pen.closePath()
    # axis-aligned terminal cuts
    for which, cap in ((0, cap0), (1, cap1)):
        if cap in ("h", "v"):
            c = cubics[0] if which == 0 else cubics[-1]
            p = c[0] if which == 0 else c[3]
            tg = _tan(c, 0 if which == 0 else 1)
            sign = -1 if which == 0 else 1
            if cap == "h":  # remove everything beyond the horizontal line through p
                beyond = rect(-BIG, p[1], BIG, p[1] + sign * (1 if tg[1] > 0 else -1) * BIG)
            else:
                beyond = rect(p[0], -BIG, p[0] + sign * (1 if tg[0] > 0 else -1) * BIG, BIG)
            near = dot(p[0], p[1], w * 1.5)
            s = s - (beyond & near)
    return s


def union(shapes):
    out = None
    for s in shapes:
        out = s if out is None else (out | s)
    return out if out is not None else Shape()
