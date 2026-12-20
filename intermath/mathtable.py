"""The OpenType MATH table: layout constants, per-glyph italic corrections / accent attachment, variants."""
from fontTools.otlLib.builder import buildMathTable

from .core import AXIS, CAP, SLANT, SW, UPM, XH
from .geom import BIG, rect

RULE = SW  # fraction bars, overbars and radical rules share Inter's operator stroke

CONSTANTS = {
    "ScriptPercentScaleDown": 70,
    "ScriptScriptPercentScaleDown": 55,
    "DelimitedSubFormulaMinHeight": 2660,
    "DisplayOperatorMinHeight": 2500,
    "MathLeading": 320,
    "AxisHeight": AXIS,
    "AccentBaseHeight": XH,
    "FlattenedAccentBaseHeight": CAP,
    "SubscriptShiftDown": 440,
    "SubscriptTopMax": 894,
    "SubscriptBaselineDropMin": 200,
    "SuperscriptShiftUp": 760,
    "SuperscriptShiftUpCramped": 600,
    "SuperscriptBottomMin": 280,
    "SuperscriptBaselineDropMax": 620,
    "SubSuperscriptGapMin": 330,
    "SuperscriptBottomMaxWithSubscript": 894,
    "SpaceAfterScript": 100,
    "UpperLimitGapMin": 270,
    "UpperLimitBaselineRiseMin": 300,
    "LowerLimitGapMin": 300,
    "LowerLimitBaselineDropMin": 1230,
    "StackTopShiftUp": 950,
    "StackTopDisplayStyleShiftUp": 1420,
    "StackBottomShiftDown": 780,
    "StackBottomDisplayStyleShiftDown": 1400,
    "StackGapMin": 300,
    "StackDisplayStyleGapMin": 570,
    "StretchStackTopShiftUp": 300,
    "StretchStackBottomShiftDown": 1230,
    "StretchStackGapAboveMin": 270,
    "StretchStackGapBelowMin": 300,
    "FractionNumeratorShiftUp": 950,
    "FractionNumeratorDisplayStyleShiftUp": 1420,
    "FractionDenominatorShiftDown": 780,
    "FractionDenominatorDisplayStyleShiftDown": 1400,
    "FractionNumeratorGapMin": RULE,
    "FractionNumDisplayStyleGapMin": 300,
    "FractionRuleThickness": RULE,
    "FractionDenominatorGapMin": RULE,
    "FractionDenomDisplayStyleGapMin": 300,
    "SkewedFractionHorizontalGap": 720,
    "SkewedFractionVerticalGap": 200,
    "OverbarVerticalGap": 250,
    "OverbarRuleThickness": RULE,
    "OverbarExtraAscender": 80,
    "UnderbarVerticalGap": 250,
    "UnderbarRuleThickness": RULE,
    "UnderbarExtraDescender": 80,
    "RadicalVerticalGap": 200,
    "RadicalDisplayStyleVerticalGap": 450,
    "RadicalRuleThickness": RULE,
    "RadicalExtraAscender": 100,
    "RadicalKernBeforeDegree": 300,
    "RadicalKernAfterDegree": -780,
    "RadicalDegreeBottomRaisePercent": 60,
}
MIN_OVERLAP = 100


def letter_info(B, name, slanted):
    """(italic correction, top accent x) from the outline."""
    g = B.glyph(name)
    sh = g.shape
    b = g.bounds
    if b[3] <= b[1]:
        return 0, g.width / 2
    tan = SLANT if slanted else 0
    up = sh.skew(-tan) if slanted else sh
    ub = up.bounds
    top = ub[3]
    band = up.xspan_at(top - max(120, 0.12 * (top - ub[1])), top + 1)
    cx_u = (ub[0] + ub[2]) / 2
    cx_t = (band[0] + band[1]) / 2 if band else cx_u
    acc = 0.5 * cx_u + 0.5 * cx_t + tan * top
    ic = 0
    if slanted:
        zone = sh.xspan_at(max(700, b[3] - 600), b[3] + 1)
        if zone:
            ic = max(0, zone[1] + 60 - g.width)
    return int(round(ic)), int(round(acc))


def compute_glyph_info(B):
    seen = set()
    for cp, name in B.cmap.items():
        if name in seen or name in B.accent:
            continue
        is_math_alpha = 0x1D400 <= cp <= 0x1D7FF or 0x2100 <= cp <= 0x214F
        is_letter = (0x41 <= cp <= 0x5A) or (0x61 <= cp <= 0x7A) or (0x391 <= cp <= 0x3F5) or cp in (0x131, 0x237, 0x2202, 0x2207)
        if not (is_math_alpha or is_letter):
            continue
        seen.add(name)
        ic, acc = letter_info(B, name, name in B.slanted)
        B.accent[name] = acc
        if ic:
            B.italic[name] = ic
    for name in list(B.new):
        if name in B.accent:
            continue
        if name in getattr(B, "style_of", {}):
            ic, acc = letter_info(B, name, name in B.slanted)
            B.accent[name] = acc
            if ic:
                B.italic[name] = ic


def _extent(B, name, vertical):
    b = B.glyph(name).bounds
    return (b[3] - b[1]) if vertical else max(b[2] - b[0], 1)


def write(B, tt):
    def variants(d, vertical):
        return {g: [(v, _extent(B, v, vertical)) for v in vs] for g, vs in d.items()}

    def assemblies(d, vertical):
        out = {}
        for g, (parts, ic) in d.items():
            out[g] = ([(n, 1 if ext else 0, sc, ec, _extent(B, n, vertical)) for (n, ext, sc, ec) in parts], ic)
        return out

    buildMathTable(
        tt,
        constants=CONSTANTS,
        italicsCorrections=B.italic,
        topAccentAttachments=B.accent,
        extendedShapes=B.extended,
        mathKerns=B.kerns,
        minConnectorOverlap=MIN_OVERLAP,
        vertGlyphVariants=variants(B.vvar, True),
        horizGlyphVariants=variants(B.hvar, False),
        vertGlyphAssembly=assemblies(B.vasm, True),
        horizGlyphAssembly=assemblies(B.hasm, False),
    )
