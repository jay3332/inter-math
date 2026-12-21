"""Large (n-ary) operators: text-size glyphs plus display-size variants; integrals also stretch."""
from .core import AXIS
import math

from .geom import BIG, Shape, curve, dot, hbar, line, rect, ring, vbar
from .kit import cap, circled, cup, sqcup, vee, wedge_sym

A = AXIS
REF_H = 1760                         # Inter's own summation: widths below are given at this height
TEXT_H, DISP_H = 2030, 3000          # text size: 1.36 cap heights, about 1 em; display: two cap heights
TEXT_W, DISP_W = 180, 212            # strokes at the two sizes
# (suffix, height, stroke, scale of the widths) for the two sizes of a drawn n-ary operator
NARY_SIZES = (("", TEXT_H, TEXT_W, TEXT_H / REF_H), (".dp", DISP_H, DISP_W, DISP_H / REF_H))
CONN = 250


def build(B):
    light, xlight = B.src("l"), B.src("xl")

    def centred(sh, cy=A):
        b = sh.bounds
        return sh.t(0, cy - (b[1] + b[3]) / 2)

    def variant(name, sh, adv):
        B.add(name + ".dp", sh, adv)
        B.vvar[name] = [name, name + ".dp"]
        B.extended.add(name + ".dp")

    # --- sum, product, coproduct: display forms are drawn two cap heights tall and wider than the
    # text glyphs (a scaled-up text glyph stays narrow and looks slight above a tall formula)
    D_BAR, D_LEG, D_DIAG = 205, 228, 228
    y0, y1 = A - DISP_H / 2, A + DISP_H / 2

    def big_sum(W=2300):
        ym = (y0 + y1) / 2
        vo = (0.585 * W, ym)                             # where the two outer (left) edges meet
        bands, tip = [], 0
        for ya in (y1 - 0.93 * D_BAR, y0 + 0.93 * D_BAR):
            a = (0, ya)
            L = math.hypot(vo[0] - a[0], vo[1] - a[1])
            ux, uy = (vo[0] - a[0]) / L, (vo[1] - a[1]) / L
            nx, ny = (abs(uy), abs(ux)) if ya > ym else (abs(uy), -abs(ux))     # towards the right
            c0 = (a[0] + nx * D_DIAG / 2 - ux * BIG / 4, a[1] + ny * D_DIAG / 2 - uy * BIG / 4)
            c1 = (a[0] + nx * D_DIAG / 2 + ux * BIG / 4, a[1] + ny * D_DIAG / 2 + uy * BIG / 4)
            half = rect(0, ym, BIG, y1) if ya > ym else rect(0, y0, BIG, ym)
            bands.append(line(c0, c1, D_DIAG) & half)
            tip = vo[0] + D_DIAG / abs(uy)
        sh = (bands[0] | bands[1]) & rect(0, y0, tip - 38, y1)      # the point is cut, as in Inter
        return sh | rect(0, y1 - D_BAR, 0.934 * W, y1) | rect(0, y0, W, y0 + D_BAR)

    def big_prod(W=2200):
        return rect(0, y1 - D_BAR, W, y1) | rect(0, y0, D_LEG, y1) | rect(W - D_LEG, y0, W, y1)

    # text size: Inter's own glyphs enlarged to TEXT_H.  The outline is taken between Light and Regular
    # so that the enlarged stroke matches the drawn operators instead of getting heavier.
    reg = B.src("r")
    K = TEXT_H / REF_H
    def leg(src):                    # thickness of the product's left leg
        xs = sorted({round(x) for _, pts in src.ops("product") for x, _ in pts})
        return xs[1] - xs[0]
    mix = (leg(reg) * TEXT_W / 172 / K - leg(light)) / (leg(reg) - leg(light))
    for name in ("summation", "product"):
        ops = [(op, [(xl + (xr - xl) * mix, yl + (yr - yl) * mix) for (xl, yl), (xr, yr) in zip(pl, pr)])
               for (op, pl), (_, pr) in zip(light.ops(name), reg.ops(name))]
        sh = Shape.from_ops(ops).scale(K)
        b = sh.bounds
        sh = sh.scale(1, TEXT_H / (b[3] - b[1]))                 # both exactly TEXT_H tall
        B.add(name, centred(sh), round((light.width(name) + (reg.width(name) - light.width(name)) * mix) * K), None)

    for name, sh, lsb, rsb in (("summation", big_sum(), 90, 120), ("product", big_prod(), 280, 280)):
        variant(name, sh.t(lsb, 0), round(sh.bounds[2] + lsb + rsb))
    prod = B.shape("product")
    pb = prod.bounds
    B.add("uni2210", prod.flipy((pb[1] + pb[3]) / 2), B.width("product"), 0x2210)
    variant("uni2210", B.shape("product.dp").flipy(A), B.width("product.dp"))

    # --- opt-in (ss13): the bar of the product / coproduct overhangs the legs a little on both sides
    def overhang(name, alt, bar, leg, bottom):
        sh, e = B.shape(name), round(0.55 * leg)
        x0, y0, x1, y1 = sh.bounds
        ext = rect(x0 - e, y0, x1 + e, y0 + bar) if bottom else rect(x0 - e, y1 - bar, x1 + e, y1)
        B.add(alt, (sh | ext).t(e, 0), B.width(name) + 2 * e)   # side bearings stay as they were
        B.feat["ss13"][name] = alt

    pops = B.shape("product").ops()
    ys = sorted({round(y) for _, pts in pops for _, y in pts})
    xs = sorted({round(x) for _, pts in pops for x, _ in pts})
    for name, bottom in (("product", False), ("uni2210", True)):
        overhang(name, name + ".ob", ys[-1] - ys[-2], xs[1] - xs[0], bottom)
        overhang(name + ".dp", name + ".ob.dp", D_BAR, D_LEG, bottom)
        B.vvar[name + ".ob"] = [name + ".ob", name + ".ob.dp"]
        B.extended.add(name + ".ob.dp")
    B.feat_names["ss13"] = "Product sign with overhanging bar"

    # --- drawn n-ary operators ------------------------------------------------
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

    def bigcirc(inner):
        def draw(x0, x1, y0, y1, w):
            r = (x1 - x0) / 2
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            return circled(inner(cx, cy, r, w), r, w, cx, cy)
        return draw

    W = 1360
    nary(0x22C3, lambda x0, x1, y0, y1, w: cup(x0, x1, y0, y1, w), W)
    nary(0x22C2, lambda x0, x1, y0, y1, w: cap(x0, x1, y0, y1, w), W)
    nary(0x2A06, lambda x0, x1, y0, y1, w: sqcup(x0, x1, y0, y1, w), W)
    nary(0x2A05, lambda x0, x1, y0, y1, w: sqcup(x0, x1, y0, y1, w).flipy((y0 + y1) / 2), W)
    nary(0x22C1, lambda x0, x1, y0, y1, w: vee(x0, x1, y0, y1, w * 1.06, w * 0.38), W + 60)
    nary(0x22C0, lambda x0, x1, y0, y1, w: wedge_sym(x0, x1, y0, y1, w * 1.06, w * 0.38), W + 60)
    def uplus(x0, x1, y0, y1, w):
        cx = (x0 + x1) / 2
        arm = (x1 - x0) * 0.21
        cy = y0 + (y1 - y0) * 0.55
        return cup(x0, x1, y0, y1, w) | hbar(cx - arm, cx + arm, cy, w * 0.9) | vbar(cx, cy - arm, cy + arm, w * 0.9)
    nary(0x2A04, uplus, W)
    nary(0x2A03, lambda x0, x1, y0, y1, w: cup(x0, x1, y0, y1, w) | dot((x0 + x1) / 2, y0 + (y1 - y0) * 0.55, w * 0.85), W)
    D = REF_H
    nary(0x2A01, bigcirc(lambda cx, cy, r, w: hbar(cx - r, cx + r, cy, w) | vbar(cx, cy - r, cy + r, w)), D)
    nary(0x2A02, bigcirc(lambda cx, cy, r, w: (hbar(cx - r, cx + r, cy, w) | vbar(cx, cy - r, cy + r, w)).rot(45, (cx, cy))), D)
    nary(0x2A00, bigcirc(lambda cx, cy, r, w: dot(cx, cy, w * 1.05)), D)
    def bigtimes(x0, x1, y0, y1, w):
        return (line((x0, y0), (x1, y1), w, "v") | line((x0, y1), (x1, y0), w, "v")) & rect(x0, y0, x1, y1)
    nary(0x2A09, bigtimes, 1300)

    # --- integrals ------------------------------------------------------------------
    # Default: a slanted integral drawn natively (a sheared upright glyph has pinched hooks).
    # Upright set (stylistic set 9): Inter's own glyph at text size, Inter ExtraLight x2 for display.
    T_INT = 0.21                     # slant, about 12 degrees

    def slanted_one(H, cy, w=180, wh=168):
        """One slanted integral of height H centred on (0, cy); stem through the centre."""
        th = math.atan(T_INT)
        s, c = math.sin(th), math.cos(th)
        R = 60 + 0.105 * H           # hook radius
        e = 80 + 0.03 * H            # terminal run
        qy = H / 2 - wh / 2          # hook apex (centre line), relative to the centre
        py = qy - R * (1 - s)        # where the stem ends and the hook starts
        px = T_INT * py
        qx = px + R * c
        k = 4 / 3 * math.tan((math.pi / 2 - th) / 4) * R
        P, Q = (px, py), (qx, qy)
        E = (qx + e, qy - 0.1 * e)
        hook = curve([(P, (px + s * k, py + c * k), (qx - k, qy), Q),
                      (Q, (qx + e * 0.45, qy), (qx + e * 0.8, qy - 0.045 * e), E)], w * c, wh)
        stem = line((-px, -py), P, w * c)
        top = hook | stem
        return (top | top.rot(180)).t(0, cy), (px, py, R)

    def stem_right(H, y, w=180):
        """Right edge of the slanted stem at height y (relative to the centre)."""
        return T_INT * y + w / 2

    KI = 2.0
    # text size: 1.15 em tall, so that limits set at script size do not dwarf an inline integral
    # (Inter's own glyph is 1 em).  Upright form: Inter's outline between Light and Regular, scaled up
    # so that the stem comes out at Regular weight.
    H_TEXT = 2360
    reg = B.src("r")
    rb = reg.shape("integral").bounds
    KT, MIX = H_TEXT / (rb[3] - rb[1]), 0.48
    lerp = [(op, [(xl + (xr - xl) * MIX, yl + (yr - yl) * MIX) for (xl, yl), (xr, yr) in zip(pl, pr)])
            for (op, pl), (_, pr) in zip(light.ops("integral"), reg.ops("integral"))]
    base = centred(Shape.from_ops(lerp).scale(KT), (rb[3] + rb[1]) / 2)
    bw = (light.width("integral") + (reg.width("integral") - light.width("integral")) * MIX) * KT
    disp = centred(xlight.shape("integral").scale(KI))
    dw = xlight.width("integral") * KI
    IC_T, IC_D = 290, 540            # upright: how far a subscript tucks under the top hook
    H_T = base.bounds[3] - base.bounds[1]
    CY_T = (base.bounds[3] + base.bounds[1]) / 2
    H_D = disp.bounds[3] - disp.bounds[1]
    SIZES = [("", H_T, CY_T), (".dp", H_D, A)]
    EXTRA = [(".dp2", 5600, A), (".dp3", 7200, A)]      # plain integral only

    def decorate(sh, n, H, cy, contour, bar):
        b = sh.bounds
        cx = (b[0] + b[2]) / 2
        text = H < 3000
        if contour:
            ry = 100 + 0.073 * H
            sh = sh | ring(cx, cy, ry + (n - 1) * (240 + 0.126 * H) * 0.42, ry, 140 if text else 180)
        if bar:
            half = 100 + 0.112 * H
            sh = sh | hbar(cx - half, cx + half, cy, 150 if text else 180)
        return sh

    def integral(cp, n=1, contour=False, bar=False):
        name = B.cmap.get(cp) if cp == 0x222B else B.uname(cp)
        # -- slanted (default)
        names = []
        for sfx, H, cy in SIZES + (EXTRA if (n == 1 and not contour and not bar) else []):
            one, _ = slanted_one(H, cy)
            step = 240 + 0.126 * H
            sh = one
            for i in range(1, n):
                sh = sh | one.t(step * i, 0)
            sh = decorate(sh, n, H, cy, contour, bar)
            shift = 50 + 0.01 * H - sh.bounds[0]
            sh = sh.t(shift, 0)
            # advance covers the whole glyph (superscripts sit after the top hook);
            # the italic correction pulls subscripts back in beside the lower stem
            y_sub = min(-H / 2 + 950, 0)
            sub_x = shift + step * (n - 1) + stem_right(H, y_sub) + 70
            adv = round(shift + step * (n - 1) + one.bounds[2] + 40)
            ic = round(adv - sub_x)
            B.add(name + sfx, sh, adv, cp if not sfx else None)
            B.italic[name + sfx] = ic
            # every size is an "extended shape", the text size too (as in Latin Modern Math): engines
            # that add the italic correction to the width of ordinary glyphs (Typst) would otherwise
            # push both limits of an inline integral away from it
            B.extended.add(name + sfx)
            names.append(name + sfx)
        B.vvar[name] = names
        # -- upright (ss09)
        def make(one, step, lsb_fix, H, cy):
            sh = one
            for i in range(1, n):
                sh = sh | one.t(step * i, 0)
            sh = decorate(sh, n, H, cy, contour, bar)
            shift = max(0, lsb_fix - sh.bounds[0])
            return sh.t(shift, 0), shift
        up = name + ".up"
        sh_t, sft = make(base, 575, 70, H_T, CY_T)
        sh_d, sfd = make(disp, 760, 80, H_D, A)
        adv_d = round(dw + 760 * (n - 1) + sfd)
        B.add(up, sh_t, round(bw + 575 * (n - 1) + sft))
        B.add(up + ".dp", sh_d, adv_d)
        B.vvar[up] = [up, up + ".dp"]
        B.extended.update((up, up + ".dp"))
        B.italic[up] = IC_T
        B.italic[up + ".dp"] = IC_D
        B.feat["ss09"][name] = up
        B.feat["ss09"][name + ".dp"] = up + ".dp"
        return up, sh_d, adv_d

    B.feat_names["ss09"] = "Upright integrals"
    name, sh_d, adv_d = integral(0x222B)
    integral(0x222C, 2)
    integral(0x222D, 3)
    integral(0x2A0C, 4)
    integral(0x222E, 1, contour=True)
    integral(0x222F, 2, contour=True)
    integral(0x2230, 3, contour=True)
    integral(0x2A0D, 1, bar=True)

    # extensible upright integral: hooks + straight stem cut from the display glyph
    db = sh_d.bounds
    cut_hi, cut_lo = A + 700, A - 700
    top = (sh_d & rect(-BIG, cut_hi - CONN, BIG, BIG))
    bot = (sh_d & rect(-BIG, -BIG, BIG, cut_lo + CONN))
    ext = (sh_d & rect(-BIG, A - 250, BIG, A + 250))
    B.add("integral.top", top.t(0, -(cut_hi - CONN)), adv_d)
    B.add("integral.bot", bot.t(0, -bot.bounds[1]), adv_d)
    B.add("integral.ext", ext.t(0, -(A - 250)), adv_d)
    B.vasm["integral.up"] = ([("integral.bot", False, 0, CONN), ("integral.ext", True, CONN, CONN), ("integral.top", False, CONN, 0)], IC_D)
    for n in ("integral.top", "integral.bot", "integral.ext"):
        B.italic[n] = IC_D
    B.map(0x2320, "integral.top")
    B.map(0x2321, "integral.bot")
    B.map(0x23AE, "integral.ext")
