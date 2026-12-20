#set page(width: 24cm, height: auto, margin: 7mm)
#set text(font: "Inter", size: 9pt, fill: luma(90))
#show math.equation: set text(font: "Inter Math", fill: black)
#let big(b) = text(size: 40pt, b)
#let s = $i u q x v w z$
#let sb = $bold(i u q x v w z)$
#grid(columns: (4.6cm, 1fr, 1fr), row-gutter: 16pt, align: (left + horizon, center, center),
  [default], big(s), big(sb),
  [ss10 · Hooked math italics\ (i u q x)], text(stylistic-set: 10, big(s)), text(stylistic-set: 10, big(sb)),
  [ss14 · Hooked v and w], text(stylistic-set: 14, big(s)), text(stylistic-set: 14, big(sb)),
  [ss12 · Swash z], text(stylistic-set: 12, big(s)), text(stylistic-set: 12, big(sb)),
  [ss11 · Wavy z], text(stylistic-set: 11, big(s)), text(stylistic-set: 11, big(sb)),
  [ss10 + ss14 + ss12], text(stylistic-set: (10, 14, 12), big(s)), text(stylistic-set: (10, 14, 12), big(sb)))
#v(6pt)
#show math.equation: set text(size: 15pt)
#let f = $t u v w x y z, quad f(z) = a z^2 + b z + c, quad u_x + u_(x x) = 0, quad v_i^2 + z_(u v) + w^q$
#grid(columns: (4.6cm, 1fr), row-gutter: 9pt, align: horizon,
  [default], f,
  [ss10], text(stylistic-set: 10, f),
  [ss10 + ss14], text(stylistic-set: (10, 14), f),
  [ss10 + ss14 + ss12], text(stylistic-set: (10, 14, 12), f),
  [ss10 + ss14 + ss11], text(stylistic-set: (10, 14, 11), f))
