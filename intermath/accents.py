"""Math accents: attachment points for Inter's marks, wide (stretchy) hats, tildes, bars, arrows,
and horizontal braces / brackets / parentheses."""
from .arrows import single
from .core import AXIS, XH
from .delimiters import BASE_H, SIZES, bracket, brace, paren
from .geom import BIG, curve, polyline, rect

ACC_Y = 1282          # bottom of Inter's circumflex: accents sit this far above the x-height
# Size ladders of the stretchy accents.  The steps are small so that an accent grows with its base
# rather than jumping from the text size to almost the full width: Typst widens every accent over
# a wide base, TeX the \wide ones.  Each (width, k) of LADDER also sets height and weight.
LADDER = [(880, -0.5), (1150, 0), (1400, 0.5), (1700, 1), (2000, 1.5), (2300, 2), (3000, 3), (3800, 4)]
WIDTHS = [wd for wd, _ in LADDER]
BAR = 640             # the bar accent: as long as the circumflex is wide (Inter's text macron is 554)
BAR_WIDTHS = [760, 880, 1000, 1150, 1300, 1500, 1700, 2000, 2300]
ARROW_WIDTHS = [950, 1150, 1400, 1700, 2000, 2300, 3000]
CONN = 200


def hat(wd, ht, w):
    ext = 300
    k = ht / (wd / 2)
    sh = polyline([(-ext, -ext * k), (wd / 2, ht), (wd + ext, -ext * k)], w, miter_limit=30)
    top = sh.bounds[3]
    return sh & rect(0, 0, wd, top)


def tilde(wd, a, w):
    segs = [((0, -0.55 * a), (0.08 * wd, 0.5 * a), (0.16 * wd, a), (0.28 * wd, a)),
            ((0.28 * wd, a), (0.44 * wd, a), (0.56 * wd, -a), (0.72 * wd, -a)),
            ((0.72 * wd, -a), (0.84 * wd, -a), (0.92 * wd, -0.5 * a), (wd, 0.55 * a))]
    return curve(segs, w)


def build(B):
    def centre(name):
        b = B.glyph(name).bounds
        return (b[0] + b[2]) / 2

    # attachment points for the marks Inter already has
    for cp in list(range(0x300, 0x370)) + [0x20DB, 0x20DC, 0x5E, 0x60, 0x7E, 0xA8, 0xAF, 0xB4, 0x2C6, 0x2C7, 0x2D8, 0x2D9, 0x2DA, 0x2DC]:
        n = B.cmap.get(cp)
        if n:
            B.accent[n] = centre(n)

    def wide(base, shapes, also=()):
        """Register horizontal variants; each shape is drawn with its left edge at x=0."""
        names = [base]
        for k, sh in enumerate(shapes, 1):
            b = sh.bounds
            n = "%s.w%d" % (base, k)
            B.add(n, sh, round(b[2]), klass=1)
            B.accent[n] = b[2] / 2
            names.append(n)
        B.hvar[base] = names
        for cp in also:
            g = B.cmap.get(cp)
            if g and g != base:
                B.hvar[g] = [g] + names[1:]
        return names

    hats = [hat(wd, 300 + 30 * i, 135 + 6 * i).t(0, ACC_Y) for wd, i in LADDER]
    wide("uni0302", hats, also=(0x5E, 0x2C6))
    wide("uni030C", [h.flipy(ACC_Y + (h.bounds[3] - ACC_Y) / 2) for h in hats], also=(0x2C7,))
    tils = []
    for wd, i in LADDER:
        a, w = 78 + 9 * i, 138 + 6 * i
        t = tilde(wd, a, w)
        tils.append(t.t(0, ACC_Y + 30 - t.bounds[1]))
    wide("tildecomb", tils, also=(0x7E, 0x2DC))

    # bars: macron / overline / underline, with an extender so they reach any width
    def bar_family(name, y0, th, cp=None, new=False, also=()):
        if new:
            B.add(name, rect(0, y0, BAR, y0 + th), 0, cp, klass=3)
            B.accent[name] = BAR / 2
        else:                       # lengthen Inter's mark about its own centre, which keeps its anchors true
            c = centre(name)
            B.add(name, rect(c - BAR / 2, y0, c + BAR / 2, y0 + th), 0, klass=3)
        shapes = [rect(0, y0, wd, y0 + th) for wd in BAR_WIDTHS]
        wide(name, shapes, also=also)
        B.add(name + ".x", rect(0, y0, 600, y0 + th), 600, klass=1)
        B.hasm[name] = ([(name + ".x", True, CONN, CONN)], 0)
        for cp2 in also:
            g = B.cmap.get(cp2)
            if g:
                B.hasm[g] = B.hasm[name]
    bar_family("uni0304", 1349, 142, also=(0xAF, 0x203E))
    bar_family("uni0305", 1349, 142, 0x305, new=True)
    bar_family("uni0331", -340, 142, 0x331, new=True)
    bar_family("uni0332", -340, 142, 0x332, new=True)

    # arrows over / under
    HH, W, WA = 175, 118, 116
    yc = ACC_Y + HH
    def acc_arrow(name, cp, maker, below=False):
        y = (-200 - HH) if below else yc
        base = maker(0, 760).t(0, y)
        B.add(name, base.t(60, 0), 0, cp, klass=3)
        B.accent[name] = 60 + 380
        shapes = [maker(0, wd).t(0, y) for wd in ARROW_WIDTHS]
        wide(name, shapes)
        long = maker(0, 4000)
        P, E = 520, 400
        lp = long & rect(-BIG, -BIG, P, BIG)
        rp = (long & rect(4000 - P, -BIG, BIG, BIG)).t(-(4000 - P), 0)
        ex = (long & rect(2000, -BIG, 2000 + E, BIG)).t(-2000, 0)
        B.add(name + ".l", lp.t(0, y), P, klass=1)
        B.add(name + ".x", ex.t(0, y), E, klass=1)
        B.add(name + ".r", rp.t(0, y), P, klass=1)
        B.hasm[name] = ([(name + ".l", False, 0, CONN), (name + ".x", True, CONN, CONN), (name + ".r", False, CONN, 0)], 0)
    kw = dict(hh=HH, w=W, wa=WA)
    right = lambda a, b: single(a, b, **kw)
    left = lambda a, b: single(a, b, **kw).flipx((a + b) / 2)
    both = lambda a, b: single(a, b, tail="head", **kw)
    acc_arrow("uni20D7", 0x20D7, right)
    acc_arrow("uni20D6", 0x20D6, left)
    acc_arrow("uni20E1", 0x20E1, both)
    acc_arrow("uni20D1", 0x20D1, lambda a, b: single(a, b, tip="harp_up", **kw))
    acc_arrow("uni20D0", 0x20D0, lambda a, b: single(a, b, tip="harp_up", **kw).flipx((a + b) / 2))
    acc_arrow("uni20EF", 0x20EF, right, below=True)
    acc_arrow("uni20EE", 0x20EE, left, below=True)
    acc_arrow("uni20EC", 0x20EC, lambda a, b: single(a, b, tip="harp_dn", **kw), below=True)
    acc_arrow("uni20ED", 0x20ED, lambda a, b: single(a, b, tip="harp_dn", **kw).flipx((a + b) / 2), below=True)

    # tilde below, stretching like the one above
    utils = []
    for wd, i in LADDER:
        t = tilde(wd, 78 + 9 * i, 138 + 6 * i)
        utils.append(t.t(0, -230 - t.bounds[3]))
    t0 = tilde(600, 74, 134)
    B.add("uni0330", t0.t(0, -230 - t0.bounds[3]), 0, 0x330, klass=3)
    B.accent["uni0330"] = 300
    wide("uni0330", utils)

    # horizontal braces, brackets, parentheses: the vertical fences laid on their side
    OVER_Y, UNDER_Y = 1380, -250
    def lay(sh):
        return sh.rot(-90)
    def horizontal(cp_over, cp_under, maker, part_prefix, part_suffixes):
        for cp, under in ((cp_over, False), (cp_under, True)):
            name = B.uname(cp)
            def put(sh, x_from_zero=True):
                sh = lay(sh)
                b = sh.bounds
                sh = sh.t(-b[0], -b[1])           # left edge at 0, bottom at 0
                h = b[3] - b[1]
                if under:
                    sh = sh.flipy(h / 2).t(0, UNDER_Y - h)
                else:
                    sh = sh.t(0, OVER_Y)
                return sh, b[2] - b[0]
            sh, wd = put(maker(BASE_H))
            B.add(name, sh.t(100, 0), round(wd + 200), cp)
            names = [name]
            for k, hsz in enumerate(SIZES, 1):
                sh, wd = put(maker(hsz))
                B.add("%s.w%d" % (name, k), sh, round(wd))
                names.append("%s.w%d" % (name, k))
            B.hvar[name] = names
            # assembly from the vertical parts (all drawn in one coordinate system, so they line up)
            raw = [B.shape(part_prefix + s) for s in part_suffixes]
            rot = [lay(s) for s in raw]
            ymin = min(r.bounds[1] for r in rot)
            ymax = max(r.bounds[3] for r in rot)
            recs = []
            vrecs = B.vasm[part_prefix][0]
            for s, r, (vn, ext, sc, ec) in zip(part_suffixes, rot, vrecs):
                b = r.bounds
                r = r.t(-b[0], -ymin)
                if under:
                    r = r.flipy((ymax - ymin) / 2).t(0, UNDER_Y - (ymax - ymin))
                else:
                    r = r.t(0, OVER_Y)
                pn = name + s
                B.add(pn, r, round(b[2] - b[0]))
                recs.append((pn, ext, sc, ec))
            B.hasm[name] = (recs, 0)
    horizontal(0x23DE, 0x23DF, brace, "braceleft", [".bot", ".ext", ".mid", ".ext2", ".top"])
    horizontal(0x23DC, 0x23DD, paren, "parenleft", [".bot", ".ext", ".top"])
    horizontal(0x23B4, 0x23B5, bracket, "bracketleft", [".bot", ".ext", ".top"])
    # wide bridge above: the over-bracket as a combining mark
    B.add("uni20E9", B.shape("uni23B4").t(-100, 0).scale(0.4, 1), 0, 0x20E9, klass=3)
    B.accent["uni20E9"] = 372
    B.hvar["uni20E9"] = ["uni20E9"] + B.hvar["uni23B4"]
    B.hasm["uni20E9"] = B.hasm["uni23B4"]

