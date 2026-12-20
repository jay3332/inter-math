"""Relations: equalities, orderings, set relations, turnstiles, dots."""
from .core import AXIS, OPL, OPR, OPW, SW
from .geom import BIG, arc, curve, dot, hbar, line, poly, rect, ring, vbar
from .kit import (CX, DOT_R, EQ_OFF, TRI_OFF, bar, centre_on, equals, greater, less, negate, prec, slash, sqsubset,
                  subset, triangle, vnegate)

A = AXIS


def build(B):
    def rel(cp, shape, width=OPW):
        return B.add(B.uname(cp), shape, width, cp)

    def pair(cp_l, cp_r, shape, width=OPW, cx=OPW / 2):
        """Add a left-pointing relation and its mirror image."""
        rel(cp_l, shape, width)
        rel(cp_r, shape.flipx(width / 2), width)

    til0 = centre_on(B.shape("asciitilde"), CX, 0)       # Inter's tilde, centred at y = 0
    tilde = lambda yc: til0.t(0, yc)
    rtil0 = til0.flipx(CX)
    eq = equals()
    X0, X1 = OPL, OPR

    # --- equality family ---------------------------------------------------
    rel(0x2261, bar(A + TRI_OFF) | bar(A) | bar(A - TRI_OFF))                      # identical
    rel(0x2262, negate(bar(A + TRI_OFF) | bar(A) | bar(A - TRI_OFF), CX))
    rel(0x2263, bar(A + 570) | bar(A + 190) | bar(A - 190) | bar(A - 570))
    rel(0x223C, tilde(A))
    rel(0x223D, rtil0.t(0, A))
    rel(0x2241, negate(tilde(A), CX))
    rel(0x2243, tilde(A + 221) | bar(A - EQ_OFF))
    rel(0x22CD, rtil0.t(0, A + 221) | bar(A - EQ_OFF))
    rel(0x2244, negate(tilde(A + 221) | bar(A - EQ_OFF), CX))
    rel(0x2242, bar(A + EQ_OFF) | tilde(A - 221))
    cong = tilde(A + TRI_OFF + 10) | bar(A) | bar(A - TRI_OFF)
    rel(0x2245, cong)
    rel(0x2247, negate(cong, CX))
    rel(0x2246, cong | slash(A - TRI_OFF - 250, A + 250, CX, A - TRI_OFF / 2, w=150))
    rel(0x224C, rtil0.t(0, A + TRI_OFF + 10) | bar(A) | bar(A - TRI_OFF))
    rel(0x2249, negate(B.shape("approxequal"), CX))
    rel(0x224A, tilde(A + 420) | tilde(A + 20) | bar(A - TRI_OFF))
    rel(0x224B, tilde(A + 420) | tilde(A) | tilde(A - 420))
    # dotted equalities
    dt = lambda x, y: dot(x, y, DOT_R)
    top, bot = A + EQ_OFF + 83 + 190, A - EQ_OFF - 83 - 190
    rel(0x2250, eq | dt(CX, top))
    rel(0x2251, eq | dt(CX, top) | dt(CX, bot))
    rel(0x2252, eq | dt(X0 + DOT_R, top) | dt(X1 - DOT_R, bot))
    rel(0x2253, eq | dt(X1 - DOT_R, top) | dt(X0 + DOT_R, bot))
    rel(0x2A66, eq | dt(CX, bot))
    # colon-equals
    colon = lambda x: dot(x, A + EQ_OFF, 125) | dot(x, A - EQ_OFF, 125)
    w = 1355 + 420
    rel(0x2254, colon(300) | equals(x0=X0 + 420, x1=X1 + 420), w)
    rel(0x2255, equals() | colon(w - 300), w)
    rel(0x2A74, colon(260) | colon(640) | equals(x0=X0 + 800, x1=X1 + 800), 1355 + 800)
    # ring / marks over equals
    rel(0x2256, (eq - dot(CX, A, 300)) | ring(CX, A, 190, None, 130))
    over = A + EQ_OFF + 83
    rel(0x2257, eq | ring(CX, over + 150 + 215, 150, None, 130))
    rel(0x225C, eq | triangle(CX - 260, CX + 260, over + 130, over + 130 + 440, 120, "up"))
    from .kit import star, vee, wedge_sym
    rel(0x225B, eq | star(CX, over + 130 + 240, 270))
    rel(0x2259, eq | wedge_sym(CX - 250, CX + 250, over + 130, over + 130 + 420, 135, 50))
    rel(0x225A, eq | vee(CX - 250, CX + 250, over + 130, over + 130 + 420, 135, 50))
    rel(0x2258, eq | arc(CX, over + 130, 300, 300, 30, 150, 130))
    # letters over equals (def, m, ?)
    sb = B.src("sb")
    def over_text(text, k=0.44, gap=150):
        x = 0
        parts = []
        for ch in text:
            g = sb.name(ord(ch))
            parts.append(sb.shape(g).scale(k).t(x, 0))
            x += sb.width(g) * k
        sh = parts[0]
        for p in parts[1:]:
            sh = sh | p
        b = sh.bounds
        return sh.t(CX - (b[0] + b[2]) / 2, over + gap - b[1])
    rel(0x225D, eq | over_text("def"))
    rel(0x225E, eq | over_text("m", 0.5))
    rel(0x225F, eq | over_text("?", 0.5))
    # bumpy equals, asymptotic
    hump = arc(CX, A + EQ_OFF, 215, 215, 0, 180, SW)
    gap_top = rect(CX - 215 + 83, A + EQ_OFF - 100, CX + 215 - 83, A + EQ_OFF + 100)
    rel(0x224F, (eq - gap_top) | hump)
    rel(0x224E, (eq - gap_top - gap_top.flipy(A)) | hump | hump.flipy(A))
    smile = lambda yc, h=300, w=SW: curve([((X0 + 40, yc + h / 2), (X0 + 280, yc - h / 2 - 60), (X1 - 280, yc - h / 2 - 60), (X1 - 40, yc + h / 2))], w)
    rel(0x2323, smile(A, 330), OPW)
    rel(0x2322, smile(A, 330).flipy(A), OPW)
    rel(0x224D, smile(A + 240, 260).flipy(A + 240) | smile(A - 240, 260))
    # proportional: Inter's infinity with the right-hand loop cut open
    inf = B.shape("infinity")
    ib = inf.bounds
    right_apex = (ib[0] + ib[2]) / 2 + (ib[2] - ib[0]) * 0.27
    prop = inf & rect(-BIG, -BIG, right_apex, BIG)
    pb = prop.bounds
    B.add("uni221D", prop.t(180 - pb[0], A - (pb[1] + pb[3]) / 2), (pb[2] - pb[0]) + 360, 0x221D)

    # --- orderings ---------------------------------------------------------
    lt, gt = B.shape("less"), B.shape("greater")
    rel(0x226E, negate(lt, 660))
    rel(0x226F, negate(gt, 695))
    le, ge = B.shape("lessequal"), B.shape("greaterequal")
    rel(0x2270, negate(le, CX))
    rel(0x2271, negate(ge, CX))
    # compact chevron as in Inter's less-or-equal
    lc = lambda yc, H=395, x0=206, x1=1150: less(x0, x1, yc, H, 170, 63)
    gc = lambda yc, H=395, x0=206, x1=1150: greater(x0, x1, yc, H, 170, 63)
    ub = lambda y: hbar(206, 1150, y, SW)
    # over double bar
    pair(0x2266, 0x2267, lc(845, 365) | ub(295) | ub(13))
    pair(0x2268, 0x2269, lc(845, 365) | ub(295) | ub(13) | slash(-190, 500, CX, 154, w=140))
    # slanted equal
    sl = (1143 - 810) / 944
    slbar = poly([(206, 683 - 285), (1150, 352 - 285), (1150, 352 - 285 + 172), (206, 683 - 285 + 172)])
    pair(0x2A7D, 0x2A7E, lc(748).t(0, 100) | slbar.t(0, 100 - 60))
    pair(0x2A87, 0x2A88, lc(748) | ub(153) | slash(-90, 400, CX, 153, w=140))
    # much less / very much less
    w2 = OPW + 430
    ch = lambda dx: less(174 + dx, 1118 + dx, A, 539, 173, 63)
    rel(0x226A, ch(0) | ch(440), w2 + 10)
    rel(0x226B, (ch(0) | ch(440)).flipx((w2 + 10) / 2), w2 + 10)
    w3 = OPW + 800
    rel(0x22D8, ch(0) | ch(400) | ch(800), w3)
    rel(0x22D9, (ch(0) | ch(400) | ch(800)).flipx(w3 / 2), w3)
    # dotted
    pair(0x22D6, 0x22D7, lt.t(0, 0) | dot(800, A, DOT_R + 10))
    # less over tilde / approx
    pair(0x2272, 0x2273, lc(815, 380) | tilde(130))
    rel(0x2274, negate(lc(815, 380) | tilde(130), CX))
    rel(0x2275, negate(gc(815, 380) | tilde(130), CX))
    pair(0x2A85, 0x2A86, lc(900, 360) | tilde(300) | tilde(-80))
    pair(0x2A89, 0x2A8A, lc(900, 360) | tilde(300) | tilde(-80) | slash(-330, 560, CX, 110, w=140))
    pair(0x22E6, 0x22E7, lc(815, 380) | tilde(130) | slash(-160, 420, CX, 130, w=140))
    # less-greater stacks
    small = lambda f, yc: f(yc, 300)
    rel(0x2276, small(lc, 930) | small(gc, 236))
    rel(0x2277, small(gc, 930) | small(lc, 236))
    rel(0x2278, negate(small(lc, 930) | small(gc, 236), CX))
    rel(0x2279, negate(small(gc, 930) | small(lc, 236), CX))
    rel(0x22DA, small(lc, 1090) | ub(A) | small(gc, 76))
    rel(0x22DB, small(gc, 1090) | ub(A) | small(lc, 76))
    rel(0x2A8B, small(lc, 1240) | ub(A + 200) | ub(A - 200) | small(gc, -74))
    rel(0x2A8C, small(gc, 1240) | ub(A + 200) | ub(A - 200) | small(lc, -74))
    # equal-or-less (bar on top)
    pair(0x22DC, 0x22DD, lc(420) | ub(1060))
    pair(0x2A95, 0x2A96, (lc(748) | slbar.t(0, -60)).flipy(606))

    # --- precedes / succeeds -------------------------------------------------
    pr = prec()
    pair(0x227A, 0x227B, pr)
    rel(0x2280, negate(pr, CX))
    rel(0x2281, negate(pr.flipx(OPW / 2), CX))
    pc = lambda yc, H=385: prec(206, 1150, yc, H)
    # curly equal: a second curved stroke under the sign
    def curly_under(yc, H=385, drop=250):
        whole = prec(206, 1150, yc, H)
        lower = whole & rect(-BIG, -BIG, BIG, yc - 40)
        return lower.t(0, -drop)
    pair(0x227C, 0x227D, pc(790) | curly_under(790))
    rel(0x22E0, negate(pc(790) | curly_under(790), CX))
    rel(0x22E1, negate((pc(790) | curly_under(790)).flipx(OPW / 2), CX))
    pair(0x22DE, 0x22DF, (pc(790) | curly_under(790)).flipy(606))
    pair(0x2AAF, 0x2AB0, pc(748) | ub(153))
    pair(0x2AB3, 0x2AB4, pc(845, 365) | ub(295) | ub(13))
    pair(0x2AB5, 0x2AB6, pc(845, 365) | ub(295) | ub(13) | slash(-190, 500, CX, 154, w=140))
    pair(0x2AB1, 0x2AB2, pc(748) | ub(153) | slash(-90, 400, CX, 153, w=140))
    pair(0x227E, 0x227F, pc(815, 380) | tilde(130))
    pair(0x2AB7, 0x2AB8, pc(900, 360) | tilde(300) | tilde(-80))
    pair(0x2AB9, 0x2ABA, pc(900, 360) | tilde(300) | tilde(-80) | slash(-330, 560, CX, 110, w=140))
    pair(0x22E8, 0x22E9, pc(815, 380) | tilde(130) | slash(-160, 420, CX, 130, w=140))

    # --- membership and subsets ------------------------------------------------
    SX1 = 1100
    SW_ADV = OPL + SX1
    el = subset(OPL, SX1, A, 500, SW, mid=True)
    B.add("uni2208", el, SW_ADV, 0x2208)
    B.add("uni220B", el.flipx(SW_ADV / 2), SW_ADV, 0x220B)
    B.add("uni2209", negate(el, SW_ADV / 2 + 30), SW_ADV, 0x2209)
    B.add("uni220C", negate(el.flipx(SW_ADV / 2), SW_ADV / 2 - 30), SW_ADV, 0x220C)
    sm = subset(180, 820, A, 330, 150, mid=True)
    B.add("uni220A", sm, 1000, 0x220A)
    B.add("uni220D", sm.flipx(500), 1000, 0x220D)
    sub = subset(OPL, SX1, A, 500)
    def spair(cl, cr, sh, width=SW_ADV):
        B.add(B.uname(cl), sh, width, cl)
        B.add(B.uname(cr), sh.flipx(width / 2), width, cr)
    spair(0x2282, 0x2283, sub)
    B.add("uni2284", negate(sub, SW_ADV / 2 + 30), SW_ADV, 0x2284)
    B.add("uni2285", negate(sub.flipx(SW_ADV / 2), SW_ADV / 2 - 30), SW_ADV, 0x2285)
    sc = lambda yc, H=395, f=subset: f(OPL, SX1, yc, H)
    sbar = lambda y: hbar(OPL, SX1, y, SW)
    SCX = SW_ADV / 2
    for f, base in ((subset, 0), (sqsubset, 1)):
        s1 = sc(748, 395, f) | sbar(153)
        s2 = sc(845, 365, f) | sbar(295) | sbar(13)
        if f is subset:
            spair(0x2286, 0x2287, s1)
            B.add("uni2288", negate(s1, SCX + 20), SW_ADV, 0x2288)
            B.add("uni2289", negate(s1.flipx(SCX), SCX - 20), SW_ADV, 0x2289)
            spair(0x228A, 0x228B, s1 | slash(-90, 400, SCX, 153, w=140))
            spair(0x2AC5, 0x2AC6, s2)
            spair(0x2ACB, 0x2ACC, s2 | slash(-190, 500, SCX, 154, w=140))
            spair(0x2AC7, 0x2AC8, sc(815, 380, f) | tilde(130).t(SCX - CX, 0) & rect(OPL, -BIG, SX1, BIG))
            spair(0x2AC9, 0x2ACA, sc(900, 360, f) | (tilde(300) | tilde(-80)).t(SCX - CX, 0) & rect(OPL, -BIG, SX1, BIG))
            spair(0x2ABD, 0x2ABE, sub | dot(SCX + 110, A, DOT_R))
            spair(0x22D0, 0x22D1, subset(OPL, SX1, A, 520, 150) | subset(OPL + 290, SX1, A, 520 - 290, 150))
        else:
            spair(0x228F, 0x2290, sqsubset(OPL, SX1, A, 500))
            spair(0x2291, 0x2292, s1)
            B.add("uni22E2", negate(s1, SCX + 20), SW_ADV, 0x22E2)
            B.add("uni22E3", negate(s1.flipx(SCX), SCX - 20), SW_ADV, 0x22E3)
            spair(0x22E4, 0x22E5, s1 | slash(-90, 400, SCX, 153, w=140))

    # --- turnstiles, perpendicular, parallels ----------------------------------
    T0, T1, TH = 226, 1090, 500
    TADV = T0 + T1
    stem = lambda x: vbar(x, A - TH, A + TH, 172)
    hb = lambda x0, x1, y=A: hbar(x0, x1, y, SW)
    rel(0x22A2, stem(T0 + 86) | hb(T0, T1), TADV)
    rel(0x22A3, (stem(T0 + 86) | hb(T0, T1)).flipx(TADV / 2), TADV)
    tee = vbar(TADV / 2, A - TH, A + TH, 172) | hbar(T0 - 30, T1 + 30, A + TH - 83, SW)
    rel(0x22A4, tee, TADV)
    rel(0x22A5, tee.flipy(A), TADV)
    rel(0x27C2, tee.flipy(A), TADV)
    rel(0x22A6, stem(T0 + 86) | hb(T0, T0 + 520), T0 + 520 + 200)
    rel(0x22A7, stem(T0 + 86) | hb(T0, T0 + 520, A + EQ_OFF) | hb(T0, T0 + 520, A - EQ_OFF), T0 + 520 + 200)
    rel(0x22A8, stem(T0 + 86) | hb(T0, T1, A + EQ_OFF) | hb(T0, T1, A - EQ_OFF), TADV)
    rel(0x22A9, stem(T0 + 86) | stem(T0 + 86 + 330) | hb(T0 + 330, T1 + 130), TADV + 130)
    rel(0x22AA, stem(T0 + 86) | stem(T0 + 86 + 310) | stem(T0 + 86 + 620) | hb(T0 + 620, T1 + 330), TADV + 330)
    rel(0x22AB, stem(T0 + 86) | stem(T0 + 86 + 330) | hb(T0 + 330, T1 + 130, A + EQ_OFF) | hb(T0 + 330, T1 + 130, A - EQ_OFF), TADV + 130)
    for cp, base in ((0x22AC, 0x22A2), (0x22AD, 0x22A8), (0x22AE, 0x22A9), (0x22AF, 0x22AB)):
        g = B.glyph(B.uname(base))
        b = g.bounds
        rel(cp, g.shape | slash(A - 560, A + 560, (b[0] + b[2]) / 2 + 60, A), g.width)
    # divides, parallel (operator height, not delimiter height)
    VH = 620
    rel(0x2223, vbar(280, A - VH, A + VH, 160), 560)
    rel(0x2224, vbar(360, A - VH, A + VH, 160) | slash(A - 250, A + 250, 360, A, w=150, slope=1.15), 720)
    rel(0x2225, vbar(280, A - VH, A + VH, 160) | vbar(280 + 350, A - VH, A + VH, 160), 910)
    rel(0x2226, vbar(330, A - VH, A + VH, 160) | vbar(330 + 350, A - VH, A + VH, 160) | slash(A - 280, A + 280, 505, A, w=150, slope=1.25), 1010)
    rel(0x2AFD, slash(A - VH, A + VH, 420, A, w=165, slope=0.45) | slash(A - VH, A + VH, 760, A, w=165, slope=0.45), 1180)
    # between, pitchfork, multimap
    lens = arc(CX - 480, A, 760, 760, -38, 38, 150) | arc(CX + 480, A, 760, 760, 142, 218, 150)
    rel(0x226C, centre_on(lens, CX, A))
    rel(0x22D4, vbar(CX, A - 480, A + 480, SW) | cap(CX - 330, CX + 330, A - 480, A + 250), OPW) if False else None
    from .kit import cap as _cap
    rel(0x22D4, vbar(CX, A - 480, A + 480, SW) | _cap(CX - 330, CX + 330, A - 480, A + 300))
    rel(0x22B8, hbar(226, 1060, A, SW) | ring(1060 + 215, A, 215, None, 150), 1060 + 215 * 2 + 75 + 226)
    rel(0x27DC, (hbar(226, 1060, A, SW) | ring(1060 + 215, A, 215, None, 150)).flipx(900), 1800)
    rel(0x22B6, ring(226 + 250, A, 175, None, 150) | hbar(226 + 425, 1300, A, SW) | dot(1300 + 230, A, 250), 1300 + 480 + 226)
    rel(0x22B7, (ring(226 + 250, A, 175, None, 150) | hbar(226 + 425, 1300, A, SW) | dot(1300 + 230, A, 250)).flipx(1003), 2006)

    # --- dots --------------------------------------------------------------------
    R = 130
    def dots(cp, pts, width):
        sh = None
        for (x, y) in pts:
            d = dot(x, y, R)
            sh = d if sh is None else sh | d
        B.add(B.uname(cp), sh, width, cp)
    dots(0x2234, [(300, A - 300), (900, A - 300), (600, A + 300)], 1200)      # therefore
    dots(0x2235, [(300, A + 300), (900, A + 300), (600, A - 300)], 1200)      # because
    dots(0x2237, [(300, A - 300), (900, A - 300), (300, A + 300), (900, A + 300)], 1200)
    dots(0x22EE, [(300, A - 560), (300, A), (300, A + 560)], 600)             # vdots
    dots(0x22EF, [(300, A), (850, A), (1400, A)], 1700)                        # cdots
    dots(0x22F0, [(300, A - 500), (850, A), (1400, A + 500)], 1700)           # adots
    dots(0x22F1, [(300, A + 500), (850, A), (1400, A - 500)], 1700)           # ddots
    B.add("uni2239", hbar(226, 900, A, SW) | dot(1130, A + 300, R) | dot(1130, A - 300, R), 1486, 0x2239)
    B.add("uni223A", hbar(300, 900, A, SW) | dot(300 + R, A + 330, R) | dot(900 - R, A + 330, R) | dot(300 + R, A - 330, R) | dot(900 - R, A - 330, R), 1200, 0x223A)
    B.add("uni223B", tilde(A) | dot(CX, A + 380, R) | dot(CX, A - 380, R), OPW, 0x223B)
    B.add("uni2A6A", tilde(A) | dot(CX, A + 380, R), OPW, 0x2A6A)
    # math ratio: colon centred on the axis
    B.add("uni2236", dot(290, A + 330, 135) | dot(290, A - 330, 135), 580, 0x2236)
