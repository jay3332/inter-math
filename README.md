# Inter Math

An OpenType math font for the [Inter](https://github.com/rsms/inter) typeface, in the way Fira Math
accompanies Fira Sans: math alphabets, operators, relations, arrows, extensible delimiters, big
operators and a full `MATH` table, drawn to Inter's metrics and stroke weights.

![Sample set with LuaLaTeX](docs/sample.png)

The built fonts are in [`dist/`](dist): `InterMath-Regular.otf` for TeX, Typst and desktop use,
`InterMath-Regular.woff2` for the web.

## Using it

**LaTeX** (LuaLaTeX or XeLaTeX, `unicode-math`)

```latex
\usepackage{unicode-math}
\setmainfont{Inter}
\setmathfont{InterMath-Regular.otf}
% options: \setmathfont{InterMath-Regular.otf}[StylisticSet={9,10,12}]
```

**Typst**

```typst
#set text(font: "Inter")
#show math.equation: set text(font: "Inter Math")
// options: #show math.equation: set text(font: "Inter Math", stylistic-set: (9, 10, 12))
```

**Web (MathML)**

```css
@font-face { font-family: "Inter Math"; src: url("InterMath-Regular.woff2") format("woff2"); }
math { font-family: "Inter Math"; }
/* options: math { font-feature-settings: "ss09", "ss10", "ss12"; } */
```

## What is in it

| | |
|---|---|
| Math alphabets | Every Mathematical Alphanumeric Symbol (U+1D400–1D7FF) and the Letterlike Symbols they refer to: bold, italic, bold italic, sans-serif, script, bold script, Fraktur, double-struck, monospace; Latin, Greek and digits |
| Symbols | Every symbol that LaTeX's `unicode-math` defines, 2,446 in all, apart from two stretchy Arabic operators: the Mathematical Operators and Supplemental Mathematical Operators blocks, Miscellaneous Mathematical Symbols A and B, the arrow blocks, geometric shapes, technical and letterlike symbols |
| Delimiters | Parentheses, brackets, braces, bars, double and triple bars, floors, ceilings, angle and white brackets, slashes: five drawn sizes each (1.2 to 3 em), then, for all but the angle brackets, white brackets and slashes, an assembly of any height |
| More fences | Z-notation and white brackets, bags, tortoise-shell brackets, moustaches, wiggly fences and the rest of the Unicode fences: five drawn sizes each |
| Radicals | Five sizes and an assembly, cube and fourth roots |
| Big operators | Text and display sizes of ∑ ∏ ∐ ⋃ ⋂ ⨆ ⨅ ⋁ ⋀ ⨄ ⨃ ⨁ ⨂ ⨀ ⨉ ⨇ ⨈ ⨊ ⨝ ⨞ ⨟ ⨠ ⨡ ⫼ ⫿ ⟘ ⟙ and of every integral in Unicode, from ∫ ∬ ∭ ⨌ ∮ ∯ ∰ to ⨍ ⨎ ⨏ ⨑ ⨖ ⨛ ⨜ |
| Accents | Positioned with top-accent attachment; wide hats, tildes, carons, bars and arrows; over/under braces, brackets and parentheses of any width |
| Script sizes | `ssty` variants for letters, digits and primes, taken from heavier cuts so that sub- and superscripts keep the weight of the text around them |

### Options (OpenType features)

| Feature | Effect |
|---|---|
| `ss09` Upright integrals | The default integrals lean about 12°, as in most English-language textbooks. This set switches to upright integrals, which also stretch to any height. |
| `ss10` Hooked math italics | Exit hooks on italic *i u q* and hooks at both ends of *x*, for a more cursive math italic. (Inter's *t* already ends in a hook; *v w* and *z* have their own sets below.) |
| `ss11` Wavy z | A fully cursive *z*: a wavy top stroke that starts with a small hook, and the same wave as its foot, on the baseline. |
| `ss12` Swash z | A *z* with Inter's straight top bar and a foot that leaves the corner, sweeps below the baseline and flicks up. If `ss11` is on as well, the wavy *z* is used. |
| `ss13` Product sign with overhanging bar | The bar of ∏ reaches a little past the legs on both sides, as in serif math fonts; ∐ does the same at the bottom. Greek Π is not affected. |
| `ss14` Hooked v and w | An entry hook at the top left of italic *v* and *w*. |
| `dtls` | Dotless *i* and *j* under accents (engines apply it themselves) |
| `ssty` | Script-size forms (engines apply it themselves) |

`ss10`, `ss11`, `ss12` and `ss14` carry through to sub- and superscripts and to bold italic, and
can be combined freely.

![The letter options](docs/hooked.png)

![Product sign, default and ss13](docs/product.png)

Inter's own features (`ss01`–`ss08`, `cv01`–`cv14`, `tnum`, `zero`, …) are still present for the
upright letters and digits.

## Alphabets

![Lowercase math alphabets](docs/lowercase.png)

## Design notes

Inter is a text face; a formula asks different things of its letters. Where the two disagree, the
math font follows the formula.

- **Variables that must not be confused.** Math italic *l* has a tail and math italic *I* has serifs,
  so that *l*, *I*, 1 and | are four different shapes. ν is redrawn with a plain left arm and a right
  arm that bows outward and closes in at the top (Inter's ν is a *v* with a small flag); υ gains an
  entry flag so that it is not a stemless *u*. ℓ is set on the italic angle. The sans-serif alphabet
  slots keep Inter's plain forms.
- **One stroke for all symbols.** Operators, relations and arrows are drawn on the axis of Inter's
  own + − = (583 units) with their stroke (166 units), so new symbols sit in line with the ones Inter
  already has. Inter's arrows and vertical bar are text-sized and were redrawn to math proportions.
- **Sizes of signs.** + − × = < > are Inter's own, about an x-height tall, as in other sans-serif
  math fonts. Set and logic signs (∈ ⊂ ∪ ∩ ∧ ∨ ⊢ ⊥) are larger, four fifths of the cap height.
  A stacked relation keeps the sign at full size and adds the bar or tilde underneath, so ≤ ⊆ ≲ ⪯
  are taller than < ⊂ ≺: the convention of math fonts, where Inter's text glyphs shrink the sign
  to keep the height.
- **Primes** are tapered strokes that lean 21°, about twice Inter's italic angle, so that *f*′ cannot be
  read as *f* with an apostrophe.
- **Accents.** The bar accent is 640 units long, the width of the circumflex; Inter's text macron
  (554) is short over math letters. `\bar` and `\hat` have one size in TeX, as in any font. Where an
  engine widens accents (Typst over wide letters, TeX for `\widehat`, `\widetilde`, `\wideoverbar`),
  bars, hats, tildes and arrows grow in small steps; bars and arrows then extend to any width.
- **Geometric shapes** come in the size classes their math names carry (large, medium, small, very
  small). Shapes a cap height tall stand on the baseline; smaller ones are centred on the math axis;
  ◁ ▷ are the size of ⊲ ⊳.

  ![Symbol sizes, stacked relations, primes and shapes](docs/symbols.png)

- **Growing without getting heavier.** Text-size ∑ ∏ ⋃ ⋂ and the other big operators are 1.36 cap
  heights tall (about 1 em), clearly larger than the binary ∪ ∩ and a little taller than the
  parentheses; Inter's own ∑ and ∏ are 1.18. Their display-size forms are drawn two
  cap heights tall (about 1.5 em) and wider than their text-size forms, so that they hold their own
  above a tall formula; large delimiters and radicals are redrawn at each size. All of them keep
  a stroke close to that of the text rather than the stroke of a magnified glyph.
- **Slanted integrals** are drawn natively (a sheared upright integral has pinched hooks). Advance
  widths and italic corrections place the upper limit after the top hook and tuck the lower limit in
  beside the stem.
- **Calligraphic** (script) capitals and lowercase, regular and bold, are drawn for this font: a
  monoline, slanted hand with Inter's stroke and terminals.
- **Double-struck** letters, digits and ℼ ℽ ℾ ℿ ⅀ ⅅ ⅆ ⅇ ⅈ ⅉ are built from Inter's own outlines at
  Inter's widths: straight stems and diagonals become two thin lines, round letters get one thin
  line inside the bowl, so that ℝ ℕ ℤ ℚ ℂ stay open at text size.
- **Monospace** letters and digits come from [Paper Mono](https://github.com/paper-design/paper-mono),
  scaled to Inter's cap height. **Fraktur**, the Hebrew letterlike symbols, card suits, music signs,
  the Maltese cross and seven pictorial symbols (☡ ☻ ✽ ➛ ⌑ ⍼ ⏧) come from
  [Noto Sans Math](https://github.com/notofonts/math).

## Building

```bash
pip install -r requirements.txt
```

```bash
python3 build.py
```

This writes `dist/InterMath-Regular.otf` and `.woff2`. `python3 build.py --draft` skips
subroutinisation and the web font. The sources it reads are vendored in `vendor/` (Inter 4.1 static
cuts, Noto Sans Math, Paper Mono).

| Path | |
|---|---|
| `build.py` | Assembles the font: glyphs, `cmap`, `GSUB`, `MATH`, names |
| `intermath/geom.py` | Shapes, boolean operations, stroking of lines and curves |
| `intermath/core.py` | Constants measured from Inter, source cuts, the glyph builder |
| `intermath/alphabets.py`, `redesign.py`, `script.py`, `bb.py` | Math alphabets and redrawn letters |
| `intermath/operators.py`, `relations.py`, `arrows.py`, `misc.py` | The core symbols |
| `intermath/supops.py`, `miscmath.py`, `arrows2.py`, `shapes.py`, `extras.py` | The rest of the Unicode math blocks |
| `intermath/kit.py` | Shared sizes and building blocks of the symbols |
| `intermath/delimiters.py`, `bigops.py`, `accents.py` | Everything that grows |
| `intermath/ssty.py`, `features.py`, `mathtable.py` | Script-size variants, `GSUB`, `MATH` |
| `tests/` | `check.py` (coverage and table checks), LaTeX, Typst and MathML test documents |
| `tools/sheet.py` | Contact sheets of glyphs for proofing |
| `tools/docs.sh` | Re-renders the images in `docs/` from the built font (needs LuaLaTeX and `pdftocairo`) |

```bash
python3 tests/check.py
```

## Status

Version 1.000, one weight (Regular). Tested with LuaLaTeX and XeLaTeX (`unicode-math`), Typst 0.15
and Chromium's MathML. Not tested in Microsoft Word or Firefox. The font is unhinted.

Known limits:

- Chromium picks display-size operators before it applies font features, so with `ss09` it sets
  upright integrals in text style but keeps the slanted ones in display style, and with `ss13` the
  display-size ∏ ∐ keep the plain bar. LuaLaTeX, XeLaTeX and Typst apply both sets at every size.
- The fences outside the core set (white brackets, bags, moustaches and the like) have five drawn
  sizes up to 3 em and no extender; ( ) [ ] { } | ‖ ⌊ ⌋ ⌈ ⌉ grow without limit. Of the
  arrows, the basic ones stretch (`\xrightarrow`, `\overrightarrow`); the supplemental arrow blocks
  have one size.
- U+1EEF0 and U+1EEF1, the stretched Arabic operators, are not in the font.
- In `unicode-math`, `\mathtt`, `\mathsf` and `\mathrm` take their letters from the text fonts by
  default; `\symtt` (or the package option `mathtt=sym`) uses the font's own monospace alphabet.

## License

[SIL Open Font License 1.1](OFL.txt).

Inter Math is a modified version of Inter, © 2016 The Inter Project Authors. It also contains glyphs
from Noto Sans Math, © 2022 The Noto Project Authors, and Paper Mono, © 2025 The Paper Mono Project
Authors, both under the same license. Their license files are kept in `vendor/`.
