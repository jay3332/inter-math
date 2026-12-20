"""Binary operators, sized and centred like Inter's own + − × ÷."""
from .core import AXIS, OPW, SW
from .geom import BIG, arc, dot, ellipse, hbar, line, poly, polyline, rect, ring, vbar
from .kit import (CX, DOT_R, boxed, cap, centre_on, circled, cup, diamond, sqcup, star, triangle, vee, wedge_sym)

A = AXIS


def build(B):
    def op(cp, shape, width=OPW, suffix=""):
        return B.add(B.uname(cp, suffix), shape, width, cp if not suffix else None)

    plus = B.shape("plus")
    minus = B.shape("minus")
    times = B.shape("multiply")

    # minus-plus: Inter's plus-minus turned over
    pm = B.shape("plusminus")
    b = pm.bounds
    op(0x2213, pm.flipy((b[1] + b[3]) / 2))
    # dot plus / dot minus
    op(0x2214, plus | dot(CX, A + 483 + 190, DOT_R))
    op(0x2238, minus | dot(CX, A + 340, DOT_R))
    op(0x2A2F, times)

    # small centred operators
    B.add("uni22C5", dot(295, A, 135), 590, 0x22C5)                       # dot operator
    B.add("uni2219", dot(380, A, 215), 760, 0x2219)                       # bullet operator
    B.add("uni2218", ring(430, A, 245, None, 150), 860, 0x2218)           # ring operator
    ast = centre_on(B.shape("asterisk"), 470, A)
    B.add("uni2217", ast.scale(1.12, origin=(470, A)), 940, 0x2217)       # asterisk operator
    B.add("uni22C6", star(500, A - 20, 440), 1000, 0x22C6)                 # star operator
    B.add("uni22C4", diamond(480, A, 350, 350, 150), 960, 0x22C4)         # diamond operator

    # slashes
    B.add("uni2216", poly([(250 - 82, A + 560), (250 + 82, A + 560), (770 + 82, A - 560), (770 - 82, A - 560)]), 1020, 0x2216)
    B.add("uni2215", poly([(250 - 82, A - 560), (250 + 82, A - 560), (770 + 82, A + 560), (770 - 82, A + 560)]), 1020, 0x2215)

    # wreath product: a tilde stood on end
    til = centre_on(B.shape("asciitilde"), 0, 0).rot(90)
    B.add("uni2240", til.t(280, A), 560, 0x2240)

    # circled operators
    R, cw, adv = 600, 150, 1500
    c = adv / 2
    arm = R + 10
    def circ(cp, inner):
        B.add(B.uname(cp), circled(inner, R, cw, c, A), adv, cp)
    circ(0x2295, hbar(c - arm, c + arm, A, cw) | vbar(c, A - arm, A + arm, cw))
    circ(0x2296, hbar(c - arm, c + arm, A, cw))
    circ(0x2297, (hbar(c - arm, c + arm, A, cw) | vbar(c, A - arm, A + arm, cw)).rot(45, (c, A)))
    circ(0x2298, vbar(c, A - arm, A + arm, cw).rot(-33, (c, A)))
    circ(0x2299, dot(c, A, 135))
    circ(0x229A, ring(c, A, 215, None, 130))
    circ(0x229B, centre_on(B.shape("asterisk"), c, A))
    circ(0x229C, hbar(c - 250, c + 250, A + 130, 130) | hbar(c - 250, c + 250, A - 130, 130))
    circ(0x229D, hbar(c - 250, c + 250, A, cw))
    circ(0x29B8, vbar(c, A - arm, A + arm, cw).rot(33, (c, A)))
    circ(0x29B6, vbar(c, A - arm, A + arm, cw))
    circ(0x25EF, rect(0, 0, 0, 0)) if False else None

    # boxed operators
    H, adv = 530, 1400
    c = adv / 2
    def box(cp, inner):
        B.add(B.uname(cp), boxed(inner, H, cw, c, A), adv, cp)
    box(0x229E, hbar(c - H, c + H, A, cw) | vbar(c, A - H, A + H, cw))
    box(0x229F, hbar(c - H, c + H, A, cw))
    box(0x22A0, line((c - H, A - H), (c + H, A + H), cw, "square") | line((c - H, A + H), (c + H, A - H), cw, "square"))
    box(0x22A1, dot(c, A, 135))

    # lattice / set operators
    x0, x1, y0, y1 = 228, 1128, A - 545, A + 545
    adv = x0 + x1
    op(0x2228, vee(x0, x1, y0, y1), adv)
    op(0x2227, wedge_sym(x0, x1, y0, y1), adv)
    op(0x222A, cup(x0, x1, y0, y1), adv)
    op(0x2229, cap(x0, x1, y0, y1), adv)
    op(0x2294, sqcup(x0, x1, y0, y1), adv)
    op(0x2293, sqcup(x0, x1, y0, y1).flipy(A), adv)
    cm = (x0 + x1) / 2
    op(0x228E, cup(x0, x1, y0, y1) | hbar(cm - 225, cm + 225, A + 100, 140) | vbar(cm, A + 100 - 225, A + 100 + 225, 140), adv)
    op(0x228D, cup(x0, x1, y0, y1) | dot(cm, A + 100, DOT_R), adv)
    # double cup / cap
    inner = cup(x0 + 290, x1 - 290, y0 + 290, y1, 150)
    op(0x22D3, cup(x0 - 40, x1 + 40, y0, y1, 150) | inner, adv)
    op(0x22D2, (cup(x0 - 40, x1 + 40, y0, y1, 150) | inner).flipy(A), adv)
    # xor, nand, nor
    ub = hbar(x0, x1, y0 + SW / 2 - 150, SW)
    ob = hbar(x0, x1, y1 - SW / 2 + 150, SW)
    op(0x22BB, vee(x0, x1, y0 + 170, y1 + 60) | ub, adv)
    op(0x22BC, wedge_sym(x0, x1, y0 - 60, y1 - 170) | ob, adv)
    op(0x22BD, vee(x0, x1, y0 - 60, y1 - 170) | ob, adv)
    # curly vee / wedge
    from .kit import prec
    cv = prec(0, 1090, 0, 450).rot(90).t(cm, y0)        # opens upward
    op(0x22CE, cv, adv)
    op(0x22CF, cv.flipy(A), adv)

    # semidirect products, bowtie, joins
    tb = times.bounds
    op(0x22C9, times | vbar(tb[0] + 60, tb[1] + 30, tb[3] - 30, 150))
    op(0x22CA, times | vbar(tb[2] - 60, tb[1] + 30, tb[3] - 30, 150))
    xl, xr, h = 230, 1125, 400
    bow = (line((xl + 75, A - h), (xr - 75, A + h), 150, "square") | line((xl + 75, A + h), (xr - 75, A - h), 150, "square")) & rect(xl, A - h - 75, xr, A + h + 75)
    op(0x22C8, bow | vbar(xl + 75, A - h - 75, A + h + 75, 150) | vbar(xr - 75, A - h - 75, A + h + 75, 150))
    lam = line((250, A + 420), (1105, A - 420), 160, "v") | (line((677.5, A), (250, A - 420), 160, "v") & rect(0, -BIG, 677.5, A))
    op(0x22CB, lam)
    op(0x22CC, lam.flipx(677.5))

    # amalgamation (small coproduct)
    op(0x2A3F, rect(250, A - 440, 1105, A - 440 + SW) | vbar(250 + 90, A - 440, A + 440, 172) | vbar(1105 - 90, A - 440, A + 440, 172))

    # triangles used as operators / relations
    tl = triangle(226, 1100, A - 470, A + 470, 150, "left")
    op(0x22B2, tl)
    op(0x22B3, tl.flipx(677.5 - 14.5 + 0.5 * 0))
    tls = triangle(226, 1100, A - 390 + 130, A + 390 + 130, 150, "left")
    ubar = hbar(226, 1100, A - 470 + 20, SW)
    op(0x22B4, tls | ubar)
    op(0x22B5, (tls | ubar).flipx(663))
