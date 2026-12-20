"""Font model: source fonts, glyph store, and final assembly into an OpenType-CFF math font."""
import io
import os
from collections import OrderedDict, defaultdict

from fontTools import subset
from fontTools.misc.psCharStrings import T2CharString
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib import TTFont

from .geom import Shape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTER_DIR = os.path.join(ROOT, "vendor", "inter", "extras", "otf")
NOTO_MATH = os.path.join(ROOT, "vendor", "noto", "NotoSansMath-Regular.otf")
PAPER_MONO = {k: os.path.join(ROOT, "vendor", "paper-mono", "PaperMono-%s.otf" % v) for k, v in (("paper", "Regular"), ("paperm", "Medium"))}

# --- measurements taken from Inter Regular (2048 units per em) --------------
UPM = 2048
CAP = 1490
XH = 1118
ASC = 1490
AXIS = 583          # centre of the minus / plus / equals signs
SW = 166            # stroke of Inter's own =, arrows, sum
STEM = 180          # vertical stem of letters
OPW = 1355          # advance of Inter's + − × ÷ = < >
OPL, OPR = 226, 1130  # ink extent of '=' inside that advance
OPC = (OPL + OPR) / 2
SLANT = 339 / 2048  # tan of Inter Italic's 9.4 degree slant


class Source:
    """A static Inter cut (or another donor font) we can pull outlines from."""

    def __init__(self, path, scale=1.0):
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.cmap = self.tt.getBestCmap()
        self.scale = scale
        self._cache = {}
        self._width = {}            # advances of overridden / added outlines

    def override(self, name, ops, width):
        """Replace (or add) an outline; every later import of `name` from this cut gets it."""
        self._cache[name] = list(ops)
        self._width[name] = width

    def has(self, name):
        return name in self.gs or name in self._width

    def name(self, cp):
        return self.cmap.get(cp)

    def ops(self, name):
        if name not in self._cache:
            rp = RecordingPen()
            self.gs[name].draw(rp)
            self._cache[name] = rp.value
        return self._cache[name]

    def width(self, name):
        if name in self._width:
            return self._width[name]
        return self.gs[name].width * self.scale

    def shape(self, name):
        s = Shape.from_ops(self.ops(name))
        return s.scale(self.scale) if self.scale != 1.0 else s


class Glyph:
    __slots__ = ("name", "ops", "width", "klass")

    def __init__(self, name, ops, width, klass=1):
        self.name, self.ops, self.width, self.klass = name, ops, int(round(width)), klass

    @property
    def shape(self):
        return Shape.from_ops(self.ops)

    @property
    def bounds(self):
        bp = BoundsPen(None)
        rp = RecordingPen()
        rp.value = self.ops
        rp.replay(bp)
        return bp.bounds or (0, 0, 0, 0)


class Builder:
    STYLES = {
        "r": "Regular", "i": "Italic", "b": "Bold", "bi": "BoldItalic",
        "m": "Medium", "mi": "MediumItalic", "sb": "SemiBold", "sbi": "SemiBoldItalic",
        "xb": "ExtraBold", "xbi": "ExtraBoldItalic", "l": "Light", "t": "Thin", "xl": "ExtraLight",
    }

    def __init__(self):
        self._src = {}
        self.base = self._load_base()
        self.base_gs = self.base.getGlyphSet()
        self.base_order = list(self.base.getGlyphOrder())
        self.cmap = dict(self.base.getBestCmap())
        self.new = OrderedDict()          # name -> Glyph (new or overriding)
        self.italic = {}                  # MATH italics correction
        self.accent = {}                  # MATH top accent attachment
        self.vvar, self.hvar = {}, {}     # glyph -> [variant names]
        self.vasm, self.hasm = {}, {}     # glyph -> ([(name, isExt, startConn, endConn)], italCorr)
        self.extended = set()
        self.kerns = {}
        self.feat = defaultdict(OrderedDict)   # feature tag -> {glyph: alt | [alts]}
        self.feat_names = {}                    # ssXX -> UI name

    # -- sources ------------------------------------------------------------
    def _load_base(self):
        """Inter Regular minus `calt`/`dlig` (contextual text substitutions have no place in formulas)."""
        tt = TTFont(os.path.join(INTER_DIR, "Inter-Regular.otf"))
        opts = subset.Options()
        opts.layout_features = [t for t in sorted({fr.FeatureTag for fr in tt["GSUB"].table.FeatureList.FeatureRecord}
                                                  | {fr.FeatureTag for fr in tt["GPOS"].table.FeatureList.FeatureRecord})
                                if t not in ("calt", "dlig", "aalt")]
        opts.layout_scripts = ["*"]
        opts.glyph_names = True
        opts.notdef_outline = True
        opts.name_IDs = ["*"]
        opts.name_languages = ["*"]
        opts.name_legacy = True
        opts.prune_unicode_ranges = False
        opts.desubroutinize = True
        opts.hinting = True
        opts.legacy_cmap = True
        opts.symbol_cmap = True
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=list(tt.getBestCmap().keys()))
        sub.subset(tt)
        buf = io.BytesIO()
        tt.save(buf)
        buf.seek(0)
        return TTFont(buf)

    def src(self, key):
        if key not in self._src:
            if key == "noto":
                self._src[key] = Source(NOTO_MATH, scale=1.0)
            elif key in PAPER_MONO:
                self._src[key] = Source(PAPER_MONO[key], scale=1.0)
            else:
                self._src[key] = Source(os.path.join(INTER_DIR, "Inter-%s.otf" % self.STYLES[key]))
        return self._src[key]

    # -- glyph store --------------------------------------------------------
    def has(self, name):
        return name in self.new or name in self.base_gs

    def glyph(self, name):
        if name in self.new:
            return self.new[name]
        rp = RecordingPen()
        self.base_gs[name].draw(rp)
        return Glyph(name, rp.value, self.base_gs[name].width)

    def shape(self, name):
        return self.glyph(name).shape

    def width(self, name):
        return self.glyph(name).width

    def gname(self, ch):
        return self.cmap[ord(ch) if isinstance(ch, str) else ch]

    def add(self, name, shape, width, uni=None, klass=1):
        """Add (or override) a glyph.  shape: Shape or RecordingPen ops."""
        ops = shape.ops() if isinstance(shape, Shape) else list(shape)
        self.new[name] = Glyph(name, ops, width, klass)
        if uni is not None:
            for cp in ([uni] if isinstance(uni, int) else uni):
                self.cmap[cp] = name
        return name

    def map(self, cp, name):
        assert self.has(name), name
        self.cmap[cp] = name

    def imp(self, srckey, gname, newname, uni=None):
        """Import a glyph outline from one of the other Inter cuts."""
        s = self.src(srckey)
        self.new[newname] = Glyph(newname, s.ops(gname), s.width(gname))
        if uni is not None:
            self.cmap[uni] = newname
        return newname

    @staticmethod
    def uname(cp, suffix=""):
        return ("uni%04X" % cp if cp <= 0xFFFF else "u%05X" % cp) + suffix

    # -- final assembly -----------------------------------------------------
    def glyph_order(self):
        return self.base_order + [n for n in self.new if n not in self.base_gs]

    def assemble(self):
        tt = self.base
        order = self.glyph_order()
        cff = tt["CFF "].cff
        top = cff.topDictIndex[0]
        priv = top.Private
        cs = top.CharStrings
        nominal, default = priv.nominalWidthX, priv.defaultWidthX
        hmtx = tt["hmtx"]
        for name, g in self.new.items():
            w = g.width
            pen = T2CharStringPen(None if w == default else w - nominal, None)
            rp = RecordingPen()
            rp.value = g.ops
            rp.replay(pen)
            t2 = pen.getCharString(private=priv, globalSubrs=cff.GlobalSubrs)
            if name in cs.charStrings:
                idx = cs.charStrings[name]
                cs.charStringsIndex[idx] = t2
            else:
                cs.charStringsIndex.append(t2)
                cs.charStrings[name] = len(cs.charStringsIndex) - 1
            b = g.bounds
            hmtx.metrics[name] = (w, int(round(b[0])))
        # GDEF glyph classes for the new glyphs
        gdef = tt["GDEF"].table
        for name, g in self.new.items():
            gdef.GlyphClassDef.classDefs[name] = g.klass
        top.charset = list(order)
        tt.setGlyphOrder(order)
        cff.getGlyphOrder = lambda: order  # keep cffLib in sync
        tt["maxp"].numGlyphs = len(order)
        return tt
