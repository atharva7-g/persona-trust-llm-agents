// Architecture in four parts: people, memory, the daily scenario, and the village engine at the centre.
// Build: typst compile slides/fig/architecture4.typ slides/fig/architecture4.png --ppi 220  (also .pdf / .svg)
#import "@preview/cetz:0.3.4"

#set page(width: auto, height: auto, margin: 14pt, fill: white)
#set text(font: "Inter", size: 9pt, fill: rgb("#52514e"))

#let blue = rgb("#2a78d6")
#let orange = rgb("#eb6834")
#let aqua = rgb("#1baf7a")
#let violet = rgb("#4a3aa7")
#let muted = rgb("#8a8984")
#let soft = rgb("#f6f4fb")

#cetz.canvas(length: 1cm, {
  import cetz.draw: *

  let person(p, s: 1, c: blue) = {
    let (x, y) = p
    circle((x, y + 0.32 * s), radius: 0.17 * s, fill: c, stroke: none)
    arc((x + 0.3 * s, y - 0.3 * s), start: 0deg, stop: 180deg, radius: (0.3 * s, 0.42 * s), mode: "CLOSE", fill: c, stroke: none)
  }
  let notes(p, s: 1, c: aqua) = {
    let (x, y) = p
    for k in range(3) {
      rect((x - 0.32 * s + k * 0.08 * s, y - 0.3 * s + k * 0.1 * s), (x + 0.12 * s + k * 0.08 * s, y + 0.05 * s + k * 0.1 * s),
           radius: 0.04, fill: white, stroke: 1.2pt + c)
    }
  }
  let head(p, body, c) = content(p, text(size: 13pt, weight: "bold", fill: c)[#body])
  let note(p, body) = content(p, text(size: 9pt, fill: muted)[#body])
  let flow(a, b, c) = line(a, b, stroke: 1.6pt + c, mark: (end: ">", fill: c, size: .3))
  let tag(p, body, c, anchor: "center") = content(p, anchor: anchor, box(fill: white, inset: 2pt,
    text(size: 9pt, fill: c, style: "italic")[#body]))

  // 4. village engine, in the centre
  circle((0, 0), radius: 2.3, fill: soft, stroke: 1.8pt + violet)
  arc((calc.cos(-60deg) * 1.95, calc.sin(-60deg) * 1.95), start: -60deg, stop: 230deg, radius: 1.95, stroke: 2pt + violet, mark: (end: ">", fill: violet, size: .3))
  content((0, 0.15), text(size: 12pt, weight: "bold", fill: violet)[Village engine])
  content((0, -0.35), text(size: 8.5pt, fill: muted)[runs each day])

  // 1. people, left
  for r in range(3) {
    for c in range(3) { person((-8.2 + c * 0.75, 0.95 - r * 0.95), s: 0.7, c: blue) }
  }
  head((-7.45, 2.35), [People], blue)
  note((-7.45, -2.05), [WVS-7 India respondents])
  flow((-6.2, 0), (-2.4, 0), blue)
  tag((-4.3, 0.35), [personas], blue)

  // 2. memory, top
  notes((0, 4.6), s: 1.6)
  head((0, 5.75), [Memory], aqua)
  note((0, 3.55), [what each villager knows])
  flow((-0.45, 2.35), (-0.45, 3.3), aqua)
  flow((0.45, 3.3), (0.45, 2.35), aqua)
  tag((-0.6, 2.8), [writes], aqua, anchor: "east")
  tag((0.6, 2.8), [reads next day], aqua, anchor: "west")

  // 3. the daily scenario, bottom
  rect((-0.7, -5.55), (0.7, -3.55), radius: 0.12, fill: white, stroke: 1.4pt + orange)
  for k in range(4) { line((-0.45, -3.95 - k * 0.4), (0.45 - calc.rem(k, 2) * 0.3, -3.95 - k * 0.4), stroke: 1pt + muted) }
  head((0, -6.15), [Daily scenario], orange)
  note((0, -6.75), [the village, its rules, the treatment])
  flow((0, -3.45), (0, -2.4), orange)
  tag((0.15, -2.95), [rules], orange, anchor: "west")
})
