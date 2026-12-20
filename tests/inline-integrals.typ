#set page(width: 30cm, height: auto, margin: 8mm)
#set text(font: "Inter", size: 56pt)
#set par(leading: 1.1em)
#show math.equation: set text(font: "Inter Math")
$integral_0^1 f$ #h(6mm) $integral_a^b f$ #h(6mm) $integral.cont_gamma f$ #h(6mm) $integral.double_D g$ #h(6mm) $sum_(k=1)^n k$

#text(stylistic-set: 9)[$integral_0^1 f$ #h(6mm) $integral_a^b f$ #h(6mm) $integral.cont_gamma f$ #h(6mm) $integral.double_D g$]

#set text(size: 14pt)
#set par(leading: 0.65em)
Inline at text size: the integral $integral_0^1 f(x) dif x$, the contour $integral.cont_gamma f(z) dif z$, $integral_a^b x^2 dif x = (b^3 - a^3)/3$ and the sum $sum_(k=1)^n k^2$ sit in a line of running text, and so does $integral.double_D g dif A$ on the next line of the same paragraph, to see the line spacing.
