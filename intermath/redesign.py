"""Letters redrawn for formulas.

Inter's text letters are designed to be read in words.  As single-letter variables a few of them
collide, so they are redrawn here, in every weight that the build pulls from (the heavier cuts feed
the script-size variants):

* nu       - Inter's nu is a v with a small flag; here it gets a plain left arm and a right arm that
             bows outward and closes in at the top, so that v and nu stay apart at any size.
* upsilon  - Inter's upsilon is a u without its stem; here it gains an entry flag at the top left.
* ell      - Inter's looped U+2113, set on the italic angle like the variables around it.

Opt-in (stylistic set 10, "Hooked math italics"): entry/exit hooks on italic v w x i u q, for a
more cursive math italic.  (Inter's t already ends in such a hook.)  The z has two cursive forms of
its own: stylistic set 12 ("Swash z"), a foot that sweeps below the baseline, and stylistic set 11
("Wavy z"), a wavy top stroke and foot.

All edits are made on un-slanted outlines (so stems are vertical) and slanted back afterwards.
"""
import math

from .core import SLANT, XH
from .geom import BIG, Shape, curve, line, poly, rect

UPRIGHT = ("r", "m", "sb", "b", "xb")
ITALIC = {"i": "r", "mi": "m", "sbi": "sb", "bi": "b", "xbi": "xb"}
HOOKED = ("v", "w", "x", "z", "i", "dotlessi", "u", "q")
PIVOT = XH / 2      # Inter Italic is slanted about the middle of the x-height


# -- outline helpers -----------------------------------------------------------------

def _raw(src, name, italic):
    """[(op, [points])] with italics un-slanted."""
    out = []
    for op, args in src.ops(name):
        out.append((op, [((x - SLANT * (y - PIVOT), y) if italic else (x, y)) for x, y in args]))
    return out


def _shape(raw):
    return Shape.from_ops([(op, tuple(pts)) for op, pts in raw])


def _contours(raw):
    """On-curve points of each contour, in drawing order."""
    out = []
    for op, pts in raw:
        if op == "moveTo":
            out.append([pts[0]])
        elif pts:
            out[-1].append(pts[-1])
    return out


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def _dist(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _at(a, b, y):
    """x on the line a-b at height y."""
    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])


def _finish(shape, italic):
    return shape.skew(SLANT, PIVOT) if italic else shape


def _top_left_arm(on):
    """Outer and inner edge (each lower point, upper point) of the stroke that ends at the top left."""
    top = [i for i, p in enumerate(on) if abs(p[1] - XH) < 3]
    o1 = min(top, key=lambda i: on[i][0])
    n = len(on)
    nb = [(o1 - 1) % n, (o1 + 1) % n]
    i1 = next(i for i in nb if abs(on[i][1] - XH) < 3)
    o0 = next(i for i in nb if i != i1)
    step = 1 if (o1 + 1) % n == i1 else -1
    i0 = (i1 + step) % n
    return (on[o0], on[o1]), (on[i0], on[i1])


# -- nu ----------------------------------------------------------------------------------

def nu(src, italic):
    raw = _raw(src, "v", italic)
    on = _contours(raw)[0]
    bl, br, tro = on[0], on[1], on[2]
    v = _shape(raw)
    d0 = _unit(br, tro)
    length = _dist(br, tro)
    wh = br[0] - bl[0]                    # width of the foot = horizontal thickness of the arm
    w = wh * d0[1]
    # keep everything left of the inner edge of the right arm
    tri, low = on[3], on[4]
    di = _unit(low, tri)
    far = 4000
    left = v & poly([(low[0] - 3 - di[0] * far, low[1] - di[1] * far), (low[0] - 3 + di[0] * far, low[1] + di[1] * far),
                     (-far, low[1] + far), (-far, low[1] - far)])
    p0 = (br[0] - wh / 2, 0)
    p3 = (tro[0] - wh * 0.62, XH)
    d3 = _unit((0, 0), (-0.16, 1))
    c1 = (p0[0] + d0[0] * 0.46 * length, p0[1] + d0[1] * 0.46 * length)
    c2 = (p3[0] - d3[0] * 0.36 * length, p3[1] - d3[1] * 0.36 * length)
    pre = (p0[0] - d0[0] * 150, p0[1] - d0[1] * 150)
    post = (p3[0] + d3[0] * 150, p3[1] + d3[1] * 150)
    right = curve([(pre, p0), (p0, c1, c2, p3), (p3, post)], w) & rect(-BIG, 0, BIG, XH)
    return _finish(left | right, italic), src.width("v") + 10


# -- entry flag (taken from Inter's own nu, fitted to another stroke) ----------------------

def _flag(src, italic, outer, inner):
    """(cutout, flag) for a stroke with the given outer-left / inner-right edges."""
    ops = _raw(src, "nu", italic)
    b = ops[7][1][0]
    cb1, cb2, e2 = ops[8][1]
    tl, blp, p = ops[9][1][0], ops[10][1][0], ops[11][1][0]
    ca1, ca2, a = ops[12][1]
    uo, ui = _unit(*outer), _unit(*inner)
    at = (_at(outer[0], outer[1], a[1]), a[1])
    dx = at[0] - a[0]
    bt = (_at(inner[0], inner[1], b[1]), b[1])
    sh = lambda q: (q[0] + dx, q[1])
    cb1t = (bt[0] + ui[0] * _dist(cb1, b), bt[1] + ui[1] * _dist(cb1, b))
    ca2t = (at[0] + uo[0] * _dist(ca2, a), at[1] + uo[1] * _dist(ca2, a))
    lap = 3          # overlap with the stroke below the cut; no deeper, the stroke may curve there
    s = Shape()
    pen = s.pen()
    pen.moveTo(bt)
    pen.curveTo(cb1t, sh(cb2), sh(e2))
    pen.lineTo(sh(tl))
    pen.lineTo(sh(blp))
    pen.lineTo(sh(p))
    pen.curveTo(sh(ca1), ca2t, at)
    pen.lineTo((_at(outer[0], outer[1], a[1] - lap), a[1] - lap))
    pen.lineTo((_at(inner[0], inner[1], b[1] - lap), b[1] - lap))
    pen.closePath()
    top = XH + 120
    cut = poly([(at[0] - 4, at[1]), (bt[0] + 4, bt[1]),
                (_at(inner[0], inner[1], top) + 60, top), (_at(outer[0], outer[1], top) - 200, top)])
    return cut, s


def _with_flag(src, name, italic):
    raw = _raw(src, name, italic)
    on = _contours(raw)[0]
    outer, inner = _top_left_arm(on)
    cut, flag = _flag(src, italic, outer, inner)
    g = _shape(raw)
    return g, cut, flag, on


def _reseat(shape, old_xmin, width):
    """Keep the original left side bearing after something grew to the left."""
    shift = max(0, old_xmin - shape.bounds[0])
    return shape.t(shift, 0), width + shift


def upsilon(src, italic):
    g, cut, flag, _ = _with_flag(src, "upsilon", italic)
    sh, w = _reseat((g - cut) | flag, g.bounds[0] - 60, src.width("upsilon"))
    return _finish(sh, italic), w


# -- hooked italics (ss10) ---------------------------------------------------------------

def hooked_v(src):
    return _finish(_shape(_raw(src, "nu", True)), True), src.width("nu")     # Inter's nu *is* a flagged v


def hooked_w(src):
    g, cut, flag, _ = _with_flag(src, "w", True)
    sh, w = _reseat((g - cut) | flag, g.bounds[0] - 10, src.width("w"))
    return _finish(sh, True), w


def hooked_x(src):
    g, cut, flag, on = _with_flag(src, "x", True)
    tlo = min((p for p in on if abs(p[1] - XH) < 3), key=lambda p: p[0])
    bro = max((p for p in on if abs(p[1]) < 3), key=lambda p: p[0])
    c = ((tlo[0] + bro[0]) / 2, (tlo[1] + bro[1]) / 2)
    out = (g - cut - cut.rot(180, c)) | flag | flag.rot(180, c)
    b0 = g.bounds
    grow = b0[0] - out.bounds[0]
    sh = out.t(grow * 0.6, 0)
    return _finish(sh, True), src.width("x") + grow * 1.2


def _tail(src):
    """The curved foot of Inter's tailed l, with its stem edges and the extra advance it needs."""
    l = _shape(_raw(src, "l.ss02", True))
    stem = l.xspan_at(XH * 0.6, XH * 0.7)
    return l, l & rect(-BIG, -BIG, BIG, 450), stem, src.width("l.ss02") - src.width("l")


def hooked_i(src, dot=True):
    l, _, stem, extra = _tail(src)
    i = _shape(_raw(src, "i", True))
    istem = i.xspan_at(XH * 0.6, XH * 0.7)
    sh = (l & rect(-BIG, -BIG, BIG, XH)).t(istem[0] - stem[0], 0)
    if dot:
        sh = sh | (i & rect(-BIG, XH + 40, BIG, BIG))
    return _finish(sh, True), src.width("i") + extra


def hooked_u(src):
    """Cursive u: the bowl rises, thinning, into the stem well above the baseline, so that the stem's
    exit hook stands clear of it (Inter's bowl runs into the stem right where the hook would turn)."""
    l, _, stem, extra = _tail(src)
    raw = _raw(src, "u", True)
    u = _shape(raw)
    on = _contours(raw)[0]
    o0, i1_old, i0 = on[0], on[6], on[7]                # bowl bottom outside, old crotch, bowl bottom inside
    thick = i0[1] - o0[1]
    xs = i1_old[0]                                      # left edge of the right stem
    rise = _unit((0, 0), (0.574, 0.819))
    o1 = (xs, 0.22 * XH + 0.4 * thick)
    i1 = (xs, o1[1] + 0.76 * thick / rise[0])
    lo, li = 0.33 * _dist(o0, o1), 0.40 * _dist(i0, i1)
    arm = Shape()
    pen = arm.pen()
    pen.moveTo((o0[0] - 2, o0[1]))
    pen.lineTo(o0)
    pen.curveTo((o0[0] + 0.55 * (o1[0] - o0[0]), o0[1]), (o1[0] - rise[0] * lo, o1[1] - rise[1] * lo), o1)
    pen.lineTo((xs + 40, o1[1]))
    pen.lineTo((xs + 40, i1[1]))
    pen.lineTo(i1)
    pen.curveTo((i1[0] - rise[0] * li, i1[1] - rise[1] * li), (i0[0] + 0.5 * (i1[0] - i0[0]), i0[1]), i0)
    pen.lineTo((i0[0] - 2, i0[1]))
    pen.closePath()
    left = u & poly([(-BIG, BIG), (i0[0], BIG), i0, o0, (o0[0], -BIG), (-BIG, -BIG)])
    hook = (l & rect(-BIG, -BIG, BIG, XH)).t(u.bounds[2] - stem[1], 0)
    return _finish(left | arm | hook, True), src.width("u") + extra


def hooked_q(src):
    _, tail, stem, extra = _tail(src)
    q = _shape(_raw(src, "q", True))
    b = q.bounds
    foot = q.xspan_at(b[1], b[1] + 40)
    sh = (q - rect(foot[0] - 1, -BIG, BIG, b[1] + 255)) | tail.t(foot[1] - stem[1], b[1])
    return _finish(sh, True), src.width("q") + extra * 0.6


def _miter(p, a, b, w1, w2):
    """Outer wedge of a sharp joint at p between strokes arriving along a and leaving along b."""
    left = (a[0] * b[1] - a[1] * b[0]) > 0
    na = (a[1], -a[0]) if left else (-a[1], a[0])
    nb = (b[1], -b[0]) if left else (-b[1], b[0])
    q1 = (p[0] + na[0] * w1 / 2, p[1] + na[1] * w1 / 2)
    q2 = (p[0] + nb[0] * w2 / 2, p[1] + nb[1] * w2 / 2)
    # tip: q1 + t*a = q2 + u*b
    den = a[0] * b[1] - a[1] * b[0]
    t = ((q2[0] - q1[0]) * b[1] - (q2[1] - q1[1]) * b[0]) / den
    tip = (q1[0] + a[0] * t, q1[1] + a[1] * t)
    return poly([p, q1, tip, q2])


def _s(a, b, k=0.5):
    """S-shaped (or arched) cubic between two points whose tangents are both horizontal."""
    dx = b[0] - a[0]
    return (a, (a[0] + k * dx, a[1]), (b[0] - k * dx, b[1]), b)


def swash_z(src, wavy):
    """Cursive z drawn with an even stroke.

    wavy=False: Inter's bar and diagonal, with a foot that leaves the corner, sweeps below the baseline
    and flicks up.  wavy=True: the top is a tilde that starts with a small hook and the foot is a tilde
    sitting on the baseline.
    """
    raw = _raw(src, "z", True)
    on = _contours(raw)[0]
    n = len(on)
    base = [i for i, p in enumerate(on) if abs(p[1]) < 3]
    ibl = min(base, key=lambda i: on[i][0])
    ibr = max(base, key=lambda i: on[i][0])
    step = 1 if (ibl + 1) % n != ibr else -1           # walking away from the baseline
    p10, p9 = on[(ibl + step) % n], on[(ibl + 2 * step) % n]
    p1, p2, p3, p4 = (on[(ibr - k * step) % n] for k in (1, 2, 3, 4))
    bl, br = on[ibl], on[ibr]
    th = p1[1]                                          # weight of the horizontal strokes
    wd = br[0] - bl[0]
    x0 = bl[0]
    yb, yt = th / 2, XH - th / 2

    def left(y):
        return _at(p10, p9, y)

    def right(y):
        return _at(p3, p4, y)

    # Inter's diagonal, with its own vertical cuts at both ends
    diag = poly([(left(0), 0), (right(0), 0), (right(XH), XH), (left(XH), XH)]) & rect(x0, 0, p4[0], XH)
    flick = _unit((0, 0), (0.62, 0.78))

    if not wavy:
        bar = _shape(raw) & rect(-BIG, p9[1], BIG, BIG)
        f0 = (x0 + 0.06 * wd, yb)
        f1 = (x0 + 0.80 * wd, yb - 0.235 * XH)
        f2 = (x0 + 1.05 * wd, f1[1] + 0.125 * XH)
        dx = f1[0] - f0[0]
        foot = curve([
            (f0, (f0[0] + 0.36 * dx, f0[1]), (f1[0] - 0.42 * dx, f1[1]), f1),
            (f1, (f1[0] + 0.12 * wd, f1[1]), (f2[0] - flick[0] * 0.09 * wd, f2[1] - flick[1] * 0.09 * wd), f2),
        ], th)
        return _finish(bar | diag | foot, True), src.width("z") + 0.05 * wd

    # tilde top: hook, hump, a long dip, and a short rise into the corner (cut like Inter's own corner)
    dip = 0.06 * XH + 0.2 * th
    up = _unit((0, 0), (1, 0.52))
    t3 = ((left(yt) + right(yt)) / 2, yt - 0.03 * XH)
    t0 = (x0 - 0.04 * wd + th / 2, yt - 0.20 * XH)
    t1 = (t0[0] + th / 2 + 0.135 * wd, yt + 10)
    t2 = (t1[0] + 0.62 * (t3[0] - t1[0]), yt - dip)
    run = t3[0] - t2[0]
    wave = [
        (t0, (t0[0], t0[1] + 0.58 * (t1[1] - t0[1])), (t1[0] - 0.58 * (t1[0] - t0[0]), t1[1]), t1),
        _s(t1, t2, 0.42),
        (t2, (t2[0] + 0.5 * run, t2[1]), (t3[0] - up[0] * 0.35 * run, t3[1] - up[1] * 0.35 * run), t3),
        (t3, (t3[0] + up[0] * 1.5 * th, t3[1] + up[1] * 1.5 * th)),
    ]
    top = curve(wave, th) & poly([(-BIG, BIG), (t2[0], BIG), (t2[0], XH), (p4[0], XH), p4, (right(0), 0), (-BIG, 0)])
    # the foot is the same wave turned half a circle about the middle of the diagonal
    cx = (left(XH / 2) + right(XH / 2)) / 2

    def turn(q):
        return (2 * cx - q[0], XH - q[1])
    r2 = turn(t2)
    foot = curve([tuple(turn(q) for q in seg) for seg in wave], th)
    foot = foot & poly([(BIG, -BIG), (r2[0], -BIG), (r2[0], 0), (x0, 0), p10, (left(XH), XH), (BIG, XH)])
    return _finish(top | diag | foot, True), src.width("z")


HOOK_FN = {"v": hooked_v, "w": hooked_w, "x": hooked_x, "z": lambda s: swash_z(s, False), "i": hooked_i,
           "dotlessi": lambda s: hooked_i(s, dot=False), "u": hooked_u, "q": hooked_q}


# -- ell ------------------------------------------------------------------------------------

def ell(src):
    return _shape(_raw(src, "uni2113", False)).skew(SLANT, PIVOT), src.width("uni2113")


# -- installation ----------------------------------------------------------------------------

def install(B):
    """Put the redrawn outlines into every source cut (and the base font) before anything is imported."""
    B.redrawn = set()
    jobs = []
    for key in UPRIGHT + tuple(ITALIC):
        src = B.src(key)
        italic = key in ITALIC
        new = {"nu": nu(src, italic), "upsilon": upsilon(src, italic)}
        if italic:
            for g, fn in HOOK_FN.items():
                new[g + ".hk"] = fn(src)
            new["z.wv"] = swash_z(src, True)
        else:
            new["uni2113"] = ell(src)
        jobs.append((src, new))
    for src, new in jobs:                 # only now: the builders above read the original outlines
        for name, (shape, width) in new.items():
            src.override(name, shape.ops(), round(width))
    r = B.src("r")
    for name in ("nu", "upsilon", "uni2113"):
        B.add(name, r.ops(name), r.width(name))
        B.redrawn.add(name)
