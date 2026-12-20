#!/bin/sh
# Re-render the images in docs/ from the built font in dist/. Run from the repository root.
set -e
t() { vendor/bin/typst compile --font-path dist --font-path vendor "tests/$1.typ" "docs/$1.png" --ppi "$2"; }
t hooked 170
t product 200
t lowercase 150
t inline-integrals 110
t symbols 200
mkdir -p build
lualatex -interaction=nonstopmode -halt-on-error -output-directory=build tests/sample.tex > build/sample.out
pdftoppm -r 150 -png -x 105 -y 115 -W 1040 -H 1370 -singlefile build/sample.pdf docs/sample
