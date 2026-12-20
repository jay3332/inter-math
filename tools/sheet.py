"""Contact-sheet renderer: draws glyphs (by char or glyph name) in a grid with metric guides."""
import sys, freetype
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

def sheet(fontpath, items, out, cols=12, cell=150, ppem=72, guides=(0, 1118, 1490, 583), pad_top=0.42, label=True):
    tt = TTFont(fontpath, lazy=True)
    order = tt.getGlyphOrder(); cmap = tt.getBestCmap(); upm = tt['head'].unitsPerEm
    face = freetype.Face(fontpath); face.set_pixel_sizes(0, ppem)
    rows = (len(items) + cols - 1) // cols
    lab_h = 14 if label else 0
    W, H = cols * cell, rows * (cell + lab_h)
    img = Image.new('L', (W, H), 255); d = ImageDraw.Draw(img)
    try: lf = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf', 10)
    except Exception: lf = ImageFont.load_default()
    sc = ppem / upm
    for i, it in enumerate(items):
        r, c = divmod(i, cols); x0 = c * cell; y0 = r * (cell + lab_h)
        base = y0 + int(cell * (1 - pad_top))
        if isinstance(it, int): it = chr(it)
        if it in order: gname = it
        elif len(it) == 1 and ord(it) in cmap: gname = cmap[ord(it)]
        else:
            d.rectangle([x0 + 2, y0 + 2, x0 + cell - 2, y0 + cell - 2], outline=200)
            d.text((x0 + 4, y0 + 4), 'MISSING ' + (hex(ord(it)) if len(it) == 1 else it), font=lf, fill=120)
            continue
        gid = order.index(gname)
        face.load_glyph(gid, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_RENDER)
        bm = face.glyph.bitmap; adv = face.glyph.advance.x / 64
        gx = x0 + int((cell - adv) / 2)
        for g in (guides if isinstance(guides, (tuple, list)) else (0, guides)):
            yy = base - int(round(g * sc)); d.line([x0, yy, x0 + cell - 1, yy], fill=215)
        d.line([gx, y0, gx, y0 + cell - 1], fill=225); d.line([gx + int(adv), y0, gx + int(adv), y0 + cell - 1], fill=225)
        if bm.width and bm.rows:
            g = Image.frombytes('L', (bm.width, bm.rows), bytes(bm.buffer)) if bm.pitch == bm.width else Image.frombytes('L', (bm.width, bm.rows), bytes(bm.buffer), 'raw', 'L', bm.pitch)
            ink = Image.new('L', g.size, 0)
            img.paste(ink, (gx + face.glyph.bitmap_left, base - face.glyph.bitmap_top), g)
        d.rectangle([x0, y0, x0 + cell - 1, y0 + cell + lab_h - 1], outline=235)
        if label:
            t = gname if len(gname) <= cell // 6 else gname[:cell // 6]
            d.text((x0 + 3, y0 + cell), t, font=lf, fill=90)
    img.save(out); return out

if __name__ == '__main__':
    fontpath, out, text = sys.argv[1], sys.argv[2], sys.argv[3]
    kw = {}
    for a in sys.argv[4:]:
        k, v = a.split('='); kw[k] = float(v) if '.' in v else int(v)
    items = text.split(',') if ',' in text else list(text)
    sheet(fontpath, items, out, **kw)
