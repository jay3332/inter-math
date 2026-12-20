"""Calligraphic (script) alphabet drawn for Inter Math.

Each letter is a set of pen skeletons (smooth curves through a few knots, solved
with Hobby's spline as in METAFONT) drawn upright, sheared to the script angle
and stroked with one constant weight and flat terminals, the way Inter itself is
built.  The bold alphabet reuses the same skeletons with a heavier pen.
"""
import cmath
import math

import numpy as np
import pathops

from .alphabets import LOWER, UPPER, tgt
from .core import CAP
from .geom import BIG, Shape, curve, dot, rect, union

TAN = 0.22            # script slant (about 12.4 degrees)
SKEW_Y = 560          # shear pivot, as in Inter Italic
W_REG = 172
W_BOLD = 276
T = 1404              # centre-line of a top stroke (regular pen)
Bm = 86               # centre-line of a baseline stroke


# ---------------------------------------------------------------------------
# Hobby splines
# ---------------------------------------------------------------------------

def _wrap(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a <= -math.pi:
        a += 2 * math.pi
    return a


def _vel(th, ph):
    s2 = math.sqrt(2)
    num = 2 + s2 * (math.sin(th) - math.sin(ph) / 16) * (math.sin(ph) - math.sin(th) / 16) * (math.cos(th) - math.cos(ph))
    den = 3 * (1 + 0.5 * (math.sqrt(5) - 1) * math.cos(th) + 0.5 * (3 - math.sqrt(5)) * math.cos(ph))
    return num / den


def _piece(z, d0, dn, tension):
    n = len(z) - 1
    if n == 1 and d0 is None and dn is None:
        a, b = z
        return [(a, a + (b - a) / 3, a + 2 * (b - a) / 3, b)]
    d = [abs(z[k + 1] - z[k]) for k in range(n)]
    a = [cmath.phase(z[k + 1] - z[k]) for k in range(n)]
    psi = [0.0] * (n + 1)
    for k in range(1, n):
        psi[k] = _wrap(a[k] - a[k - 1])
    A = np.zeros((n + 1, n + 1))
    rhs = np.zeros(n + 1)
    if d0 is not None:
        A[0, 0] = 1
        rhs[0] = _wrap(d0 - a[0])
    else:
        A[0, 0] = 1
        A[0, 1] = 1
        rhs[0] = -psi[1]
    for k in range(1, n):
        A[k, k - 1] = 1 / d[k - 1]
        A[k, k] = 2 / d[k - 1] + 2 / d[k]
        A[k, k + 1] = 1 / d[k]
        rhs[k] = -2 * psi[k] / d[k - 1] - psi[k + 1] / d[k]
    if dn is not None:
        A[n, n] = 1
        rhs[n] = _wrap(dn - a[n - 1])
    else:
        A[n, n - 1] = 1
        A[n, n] = 1
    th = np.linalg.solve(A, rhs)
    out = []
    for k in range(n):
        t = th[k]
        p = -psi[k + 1] - th[k + 1]
        c1 = z[k] + cmath.rect(d[k] * _vel(t, p) / tension, a[k] + t)
        c2 = z[k + 1] - cmath.rect(d[k] * _vel(p, t) / tension, a[k] - p)
        out.append((z[k], c1, c2, z[k + 1]))
    return out


def hobby(knots, tension=1.0):
    """knots: (x, y) or (x, y, direction in degrees).  Returns cubic segments (complex points)."""
    z = [complex(k[0], k[1]) for k in knots]
    dirs = [math.radians(k[2]) if len(k) > 2 and k[2] is not None else None for k in knots]
    segs = []
    i = 0
    n = len(z) - 1
    while i < n:
        j = i + 1
        while j < n and dirs[j] is None:
            j += 1
        segs += _piece(z[i:j + 1], dirs[i], dirs[j], tension)
        i = j
    return segs


# ---------------------------------------------------------------------------
# pen
# ---------------------------------------------------------------------------

class Pen:
    """A constant-weight pen.  For the bold pen the design is remapped vertically
    so heavier strokes still land on the baseline, x-height and cap height."""

    def __init__(self, w, bold, zones=()):
        self.w = w
        self.bold = bold
        self.half = w / 2
        r, h = W_REG / 2, w / 2
        pts = [(-436, -436), (-350, -436 + h), (0, 0), (r, h)]
        for z in zones:                       # e.g. the x-height for lowercase
            pts += [(z - r, z - h), (z, z)]
        pts += [(CAP - r, CAP - h), (CAP, CAP)]
        self.pts = pts
        self.sx = 1.07 if bold else 1.0

    def _seg(self, y):
        pts = self.pts
        if y <= pts[0][0] or y >= pts[-1][0]:
            return None
        for (y0, v0), (y1, v1) in zip(pts, pts[1:]):
            if y0 <= y <= y1:
                return y0, v0, y1, v1
        return None

    def fy(self, y):
        if not self.bold:
            return y
        sg = self._seg(y)
        if sg is None:
            return y
        y0, v0, y1, v1 = sg
        return v0 + (y - y0) * (v1 - v0) / (y1 - y0)

    def dfy(self, y):
        if not self.bold:
            return 1.0
        sg = self._seg(y)
        if sg is None:
            return 1.0
        y0, v0, y1, v1 = sg
        return (v1 - v0) / (y1 - y0)

    def knot(self, k):
        x, y = k[0] * self.sx, self.fy(k[1])
        if len(k) > 2 and k[2] is not None:
            a = math.radians(k[2])
            vx, vy = math.cos(a) * self.sx, math.sin(a) * self.dfy(k[1])
            return (x, y, math.degrees(math.atan2(vy, vx)))
        return (x, y)

    def level(self, c):
        if c == "b":
            return 0.0
        if c == "t":
            return float(CAP)
        return self.fy(c)

    def stroke(self, knots, cut0=None, cut1=None, tension=1.0):
        segs = hobby([self.knot(k) for k in knots], tension)
        sk = lambda p: (p.real + TAN * (p.imag - SKEW_Y), p.imag)
        segs = [tuple(sk(p) for p in s) for s in segs]
        ext = self.w * 1.3
        cuts = []
        if cut0 is not None:
            p0, c1 = segs[0][0], segs[0][1]
            dx, dy = p0[0] - c1[0], p0[1] - c1[1]
            L = math.hypot(dx, dy)
            q = (p0[0] + dx / L * ext, p0[1] + dy / L * ext)
            segs.insert(0, (q, p0))
            cuts.append((p0, dy, self.level(cut0)))
        if cut1 is not None:
            p3, c2 = segs[-1][3], segs[-1][2]
            dx, dy = p3[0] - c2[0], p3[1] - c2[1]
            L = math.hypot(dx, dy)
            q = (p3[0] + dx / L * ext, p3[1] + dy / L * ext)
            segs.append((p3, q))
            cuts.append((p3, dy, self.level(cut1)))
        sh = curve(segs, self.w)
        for p, dy, lev in cuts:
            beyond = rect(-BIG, lev, BIG, lev + (BIG if dy > 0 else -BIG))
            sh = sh - (beyond & dot(p[0], lev, self.w * 2.2))
        return sh


def _outer(shape):
    """The shape with its counters filled in (largest contour only)."""
    p = pathops.Path()
    p.addPath(shape.path)
    p.simplify(fix_winding=True, keep_starting_points=False)
    best = max(p.contours, key=lambda c: abs(c.area))
    return Shape(best)


def draw(spec, pen):
    strokes = list(spec["s"])
    if pen.bold:
        for i, repl in spec.get("bold", {}).items():
            strokes[i] = repl
    shapes = []
    for st in strokes:
        if st is None:
            shapes.append(None)
        elif isinstance(st, tuple) and st and st[0] == "dot":
            _, x, y, r = st
            x, y = x * pen.sx, pen.fy(y)
            if pen.bold:
                r, y = r * 1.5, y + 40
            shapes.append(dot(x + TAN * (y - SKEW_Y), y, r))
        elif isinstance(st, tuple):
            shapes.append(pen.stroke(st[0], st[1] if len(st) > 1 else None, st[2] if len(st) > 2 else None))
        else:
            shapes.append(pen.stroke(st))
    # a stroke may be trimmed to the silhouette of another (hides its starting cap)
    for i, ref in spec.get("inside", {}).items():
        if shapes[i] is not None:
            shapes[i] = shapes[i] & _outer(shapes[ref])
    shape = union([sh for sh in shapes if sh is not None])
    up = shape.skew(-TAN, SKEW_Y).bounds
    lsb = spec.get("l", 100)
    rsb = spec.get("r", 100)
    if pen.bold:
        lsb, rsb = lsb * 0.8, rsb * 0.8
    dx = lsb - up[0]
    width = (up[2] - up[0]) + lsb + rsb
    return shape.t(dx, 0), width


def flag(x, y=T, reach=370, drop=205, a=55):
    """Entry stroke flowing into the top of a stem at x."""
    return [(x - reach, y - drop, a), (x - 150, y, 0), (x, y)]


# ---------------------------------------------------------------------------
# skeletons (upright design space, cap height 1490)
# ---------------------------------------------------------------------------
def tail(x, y0=410, reach=300, extra=95):
    """Stem (heading down at x) turning into a short flat tail, like Inter's tailed l."""
    return [(x, y0, 270), (x + reach, Bm, 0), (x + reach + extra, Bm + 6, 6)]


FOOT = [(10, 235, 288), (185, Bm, 5)]     # entry curl at the foot of A, M, N
FOOT_B = [(-80, 260, 285), (185, Bm, 5)]  # the same, opened up for the bold pen
SWASH = [(790, 1436, 180), (545, 1262, 240), (500, 800, 265)]
SWASH_B = [(790, 1436, 180), (650, 1285, 240), (612, 700, 264)]   # inner stroke of O and Q
HOOK = [(400, Bm, 180), (180, 225, 112)]  # stem swinging left at the baseline (F, I, T)

CAPS = {
    "A": dict(s=[
        (FOOT + [(350, 400), (640, 1490)], None, "t"),
        ([(665, 1490), (1040, 0)], "t", "b"),
        [(375, 480), (915, 480)],
    ], bold={0: (FOOT_B + [(350, 400), (640, 1490)], None, "t")}),
    "B": dict(s=[
        ([(340, T), (340, 0)], None, "b"),
        flag(330) + [(940, 1110, 270), (430, 790, 180)],
        [(430, 790, 0), (1020, 430, 270), (650, Bm, 180), (340, Bm, 180)],
    ], l=60),
    "C": dict(s=[
        [(880, 1010, 65), (1040, 1250, 98), (780, 1424, 180), (150, 760, 270), (690, 66, 0), (1090, 330, 65)],
    ]),
    "D": dict(s=[
        ([(360, T), (360, 0)], None, "b"),
        flag(350) + [(1170, 760, 270), (650, Bm, 180), (200, Bm, 180)],
    ], l=60),
    "E": dict(s=[
        [(860, 1080, 65), (1010, 1280, 98), (700, 1424, 180), (290, 1110, 270), (630, 800, 0)],
        [(630, 800, 180), (150, 430, 270), (630, 66, 0), (1070, 330, 65)],
    ]),
    "F": dict(s=[
        [(170, 1190, 75), (440, T, 0), (1220, T, 0)],
        [(660, T, 270), (630, 420), (400, Bm, 180), (190, 150, 150)],
        [(400, 770), (960, 770)],
    ]),
    "G": dict(s=[
        [(880, 1010, 65), (1040, 1250, 98), (790, 1424, 180), (150, 770, 270), (650, 66, 0), (1060, 520, 90), (1060, 690, 90)],
        ([(1060, 740, 270), (1060, 60, 270), (830, -350, 180), (630, -285, 150)], 740, None),
    ]),
    "H": dict(s=[
        flag(340),
        ([(340, 1490), (340, 0)], "t", "b"),
        ([(1020, 1490)] + tail(1020), "t", None),
        [(170, 760), (1020, 760)],
    ], l=60, bold={3: [(95, 760), (1020, 760)]}),
    "I": dict(s=[
        [(190, 1200, 70), (430, T, 0), (1010, T, 0)],
        [(640, T), (640, Bm)],
        [(270, Bm, 0), (850, Bm, 0), (1090, 290, 70)],
    ]),
    "J": dict(s=[
        [(280, 1210, 70), (520, T, 0), (1010, T, 0)],
        [(880, T, 270), (880, 60, 270), (640, -350, 180), (440, -285, 150)],
    ]),
    "K": dict(s=[
        flag(340),
        ([(340, 1490), (340, 0)], "t", "b"),
        ([(1075, 1490, 255), (980, 1230), (700, 930), (340, 730)], "t", None),
        [(540, 850, -42), (860, 320, -58), (1110, Bm, -3), (1230, Bm + 8, 8)],
    ], l=60),
    "L": dict(s=[
        ([(790, 1230, 92), (640, 1424, 180), (470, 1250, 258), (420, 700, 270), (420, 0)], None, "b"),
        [(120, 190, -55), (300, Bm, 0), (1010, Bm, 0), (1130, Bm + 8, 6)],
    ]),
    "M": dict(s=[
        (FOOT + [(330, 400), (400, 1490)], None, "t"),
        ([(425, 1490), (790, 150)], "t", 150),
        ([(805, 150), (1150, 1490)], 150, "t"),
        ([(1175, 1490)] + tail(1210), "t", None),
    ], bold={0: (FOOT_B + [(330, 400), (400, 1490)], None, "t")}),
    "N": dict(s=[
        (FOOT + [(330, 400), (400, 1490)], None, "t"),
        ([(425, 1490), (1010, 0)], "t", "b"),
        ([(1030, 0), (1075, 1000, 86), (1300, T, 0), (1460, T + 8, 6)], "b", None),
    ], bold={0: (FOOT_B + [(330, 400), (400, 1490)], None, "t")}),
    "O": dict(s=[
        [(650, 1424, 180), (150, 745, 270), (650, 66, 0), (1150, 745, 90), (640, 1424, 180)],
        SWASH,
    ], inside={1: 0}, bold={1: SWASH_B}),
    "P": dict(s=[
        ([(360, T), (360, 0)], None, "b"),
        flag(350) + [(1050, 1070, 270), (700, 720, 180), (360, 720, 180)],
    ], l=60),
    "Q": dict(s=[
        [(650, 1424, 180), (150, 745, 270), (650, 66, 0), (1150, 745, 90), (640, 1424, 180)],
        SWASH,
        [(560, 340, -30), (900, 110, -35), (1290, -20, 8)],
    ], inside={1: 0}, bold={1: SWASH_B[:2] + [(612, 790, 265)]}),
    "R": dict(s=[
        ([(360, T), (360, 0)], None, "b"),
        flag(350) + [(1050, 1070, 270), (700, 720, 180), (360, 720, 180)],
        [(620, 720, -40), (900, 320, -58), (1130, Bm, -3), (1250, Bm + 8, 8)],
    ], l=60),
    "S": dict(s=[
        [(880, 1040, 65), (1030, 1260, 98), (700, 1424, 180), (310, 1090, 270), (660, 750, -28), (1010, 400, 270), (630, 66, 180), (190, 360, 100)],
    ]),
    "T": dict(s=[
        [(130, 1180, 75), (400, T, 0), (1280, T, 0)],
        [(730, T, 270), (700, 420), (470, Bm, 180), (260, 150, 150)],
    ]),
    "U": dict(s=[
        flag(340),
        ([(340, 1490), (340, 520, 270), (690, 66, 0), (1040, 520, 90), (1040, 1490)], "t", "t"),
        ([(1040, 1490)] + tail(1040), "t", None),
    ], l=60),
    "V": dict(s=[
        flag(216),
        ([(190, 1490), (650, 0)], "t", "b"),
        ([(672, 0), (1020, 950), (1150, 1490)], "b", "t"),
    ], l=60),
    "W": dict(s=[
        flag(205),
        ([(180, 1490), (520, 0)], "t", "b"),
        ([(540, 0), (810, 1490)], "b", "t"),
        ([(835, 1490), (1100, 0)], "t", "b"),
        ([(1122, 0), (1440, 950), (1570, 1490)], "b", "t"),
    ], l=60),
    "X": dict(s=[
        [(60, 1290, 30), (330, 1380, -25), (700, 745, -58), (1090, 110, -20), (1300, 130, 20)],
        ([(1250, 1490), (700, 745, 235), (170, 0)], "t", "b"),
    ]),
    "Y": dict(s=[
        flag(340),
        ([(340, 1490), (340, 950, 270), (660, 600, 0), (980, 950, 90), (980, 1490)], "t", "t"),
        ([(980, 1490), (980, 80, 270), (740, -350, 180), (540, -285, 150)], "t", None),
    ], l=60),
    "Z": dict(s=[
        [(150, 1190, 75), (400, T, 0), (1060, T, 0)],
        ([(1080, 1490), (240, 0)], "t", "b"),
        [(260, Bm, 0), (1010, Bm, 0), (1210, 200, 60)],
    ]),
}

X = 1118             # x-height
XT = X - 86          # centre-line of a flat stroke at the x-height
XR = 1050            # centre-line of a round top


def xflag(x):
    return flag(x, XT, 240, 140)


def aflag(x):
    return flag(x, T, 300, 170)


def stail(x):
    return tail(x, 380, 250, 90)


BOWL_A = [(820, 780, 110), (520, XR, 180), (150, 555, 270), (500, 66, 0), (820, 400, 72)]       # a d g q
BOWL_B = [(300, 700, 65), (570, XR, 0), (890, 555, 270), (560, 66, 180), (300, 100, 168)]       # b p
CUP = ([(300, X), (300, 480, 270), (560, 66, 0), (820, 480, 90), (820, X)], X, X)               # u y
DESC = ([(820, X, 270), (820, -60, 270), (580, -350, 180), (380, -285, 150)], X, None)           # g y

SMALL = {
    "a": dict(s=[BOWL_A, ([(820, X, 270)] + stail(820), X, None)]),
    "b": dict(s=[aflag(300), ([(300, 1490), (300, 0)], "t", "b"), BOWL_B], l=60),
    "c": dict(s=[[(770, 740, 65), (880, 900, 98), (560, XR, 180), (150, 555, 270), (540, 66, 0), (890, 300, 65)]]),
    "d": dict(s=[BOWL_A, ([(820, 1490, 270)] + stail(820), "t", None)]),
    "e": dict(s=[[(165, 535, 12), (850, 740, 88), (560, XR, 180), (150, 560, 270), (530, 66, 0), (890, 300, 65)]]),
    "f": dict(s=[
        [(900, 1260, 95), (720, 1424, 180), (540, 1150, 263), (500, 0, 268), (300, -350, 180), (100, -285, 150)],
        [(220, XT), (830, XT)],
    ]),
    "g": dict(s=[BOWL_A, DESC]),
    "h": dict(s=[aflag(300), ([(300, 1490), (300, 0)], "t", "b"),
                 [(300, 720, 70), (590, XR, 0), (820, 780, 270)] + stail(820)], l=60),
    "i": dict(s=[xflag(300), ([(300, X, 270)] + stail(300), X, None), ("dot", 300, 1470, 105)], l=60),
    "j": dict(s=[xflag(420), ([(420, X, 270), (420, -60, 270), (180, -350, 180), (-20, -285, 150)], X, None),
                 ("dot", 420, 1470, 105)]),
    "k": dict(s=[aflag(300), ([(300, 1490), (300, 0)], "t", "b"),
                 [(300, 575, 36), (600, 830), (790, 1050, 58)],
                 [(465, 705, -50), (760, 300, -60), (1000, Bm, 0), (1090, Bm + 6, 6)]], l=60),
    "l": dict(s=[[(150, 520, 48), (630, 1150, 78), (490, 1424, 180), (300, 1150, 262), (300, 380, 270), (550, Bm, 0), (640, Bm + 6, 6)]],
              bold={0: [(150, 520, 48), (720, 1150, 78), (550, 1424, 180), (300, 1150, 262), (300, 380, 270), (550, Bm, 0), (640, Bm + 6, 6)]}),
    "m": dict(s=[xflag(300), ([(300, X), (300, 0)], X, "b"),
                 ([(300, 740, 70), (540, XR, 0), (740, 800, 270), (740, 0)], None, "b"),
                 [(740, 740, 70), (980, XR, 0), (1180, 800, 270)] + stail(1180)], l=60),
    "n": dict(s=[xflag(300), ([(300, X), (300, 0)], X, "b"),
                 [(300, 740, 70), (570, XR, 0), (800, 790, 270)] + stail(800)], l=60),
    "o": dict(s=[[(540, XR, 180), (150, 555, 270), (540, 66, 0), (930, 555, 90), (530, XR, 180)],
                 [(660, 1062, 180), (455, 925, 240), (425, 590, 265)]],
              inside={1: 0}, bold={1: None}),
    "p": dict(s=[xflag(300), ([(300, X), (300, -420)], X, -420), BOWL_B], l=60),
    "q": dict(s=[BOWL_A, ([(820, X), (820, -420)], X, -420)]),
    "r": dict(s=[xflag(300), ([(300, X), (300, 0)], X, "b"), [(300, 740, 70), (570, XR, 0), (790, 950, -55)]], l=60),
    "s": dict(s=[[(790, 820, 100), (520, XR, 180), (240, 810, 270), (500, 560, -25), (780, 320, 270), (500, 66, 180), (150, 300, 100)]]),
    "t": dict(s=[([(400, 1400, 270)] + stail(400), 1400, None), [(110, XT), (760, XT)]]),
    "u": dict(s=[xflag(300), CUP, ([(820, X, 270)] + stail(820), X, None)], l=60),
    "v": dict(s=[xflag(214), ([(190, X), (500, 0)], X, "b"), ([(520, 0), (790, 700), (880, X)], "b", X)], l=60),
    "w": dict(s=[xflag(214), ([(190, X), (430, 0)], X, "b"), ([(450, 0), (660, X)], "b", X),
                 ([(685, X), (900, 0)], X, "b"), ([(920, 0), (1180, 700), (1270, X)], "b", X)], l=60),
    "x": dict(s=[[(60, 960, 30), (280, 1020, -25), (540, 560, -58), (830, 100, -20), (1010, 120, 20)],
                 ([(960, X), (540, 560, 235), (140, 0)], X, "b")]),
    "y": dict(s=[xflag(300), CUP, DESC], l=60),
    "z": dict(s=[[(130, 870, 75), (330, XT, 0), (800, XT, 0)], ([(820, X), (200, 0)], X, "b"),
                 [(220, Bm, 0), (760, Bm, 0), (930, 180, 60)]]),
}


def build(B):
    reg, bold = Pen(W_REG, False), Pen(W_BOLD, True)
    sreg, sbold = Pen(W_REG, False, (X,)), Pen(W_BOLD, True, (X,))
    for i, ch in enumerate(UPPER):
        spec = CAPS.get(ch)
        if spec is None:
            continue
        for start, pen in ((0x1D49C, reg), (0x1D4D0, bold)):
            cp = tgt(start + i)
            shape, width = draw(spec, pen)
            name = B.uname(cp)
            B.add(name, shape, width, cp)
            B.slanted.add(name)
    for i, ch in enumerate(LOWER):
        spec = SMALL.get(ch)
        if spec is None:
            continue
        for start, pen in ((0x1D4B6, sreg), (0x1D4EA, sbold)):
            cp = tgt(start + i)
            shape, width = draw(spec, pen)
            name = B.uname(cp)
            B.add(name, shape, width, cp)
            B.slanted.add(name)
    return B
