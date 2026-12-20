#set page(width: 17cm, height: auto, margin: 7mm)
#set text(font: "Inter", size: 9pt, fill: luma(90))
#show math.equation: set text(font: "Inter Math", fill: black, size: 15pt)
#let f = $ product_(k=1)^n (1 + x_k) quad product_(p "prime") 1/(1 - p^(-s)) = zeta(s) quad product.co_(i in I) X_i quad Pi = product_i pi_i $
#let g = $product_(k=1)^n a_k, quad product.co_i X_i, quad Pi$
#grid(columns: (3.4cm, 1fr), row-gutter: 12pt, align: horizon,
  [default], f, [ss13], text(stylistic-set: 13, f),
  [default, inline], g, [ss13, inline], text(stylistic-set: 13, g))
