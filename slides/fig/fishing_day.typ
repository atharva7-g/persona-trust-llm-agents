// One fishing day in the lake village: fair share, catches, the sarpanch's decision, regrowth. Same style as architecture.typ.
// Build: typst compile slides/fig/fishing_day.typ slides/fig/fishing_day.png --ppi 220  (also .pdf / .svg)
#import "@preview/cetz:0.3.4"

#set page(width: auto, height: auto, margin: 14pt, fill: white)
#set text(font: "Inter", size: 9pt, fill: rgb("#52514e"))

#let blue = rgb("#2a78d6")
#let orange = rgb("#eb6834")
#let aqua = rgb("#1baf7a")
#let violet = rgb("#4a3aa7")
#let ink = rgb("#0b0b0b")
#let muted = rgb("#8a8984")
#let soft = rgb("#f6f4fb")
#let red = rgb("#c0392b")

#cetz.canvas(length: 1cm, {
  import cetz.draw: *

  let card(c, w, h, col, body, fill: white) = {
    let (x, y) = c
    rect((x - w / 2, y - h / 2), (x + w / 2, y + h / 2), radius: 0.12, fill: fill, stroke: 1.3pt + col)
    content(c, align(center, text(size: 9pt, fill: ink)[#body]))
  }
  let ask(c, hw, hh, col, body) = {
    let (x, y) = c
    line((x - hw, y), (x, y + hh), (x + hw, y), (x, y - hh), close: true, fill: soft, stroke: 1.3pt + col)
    content(c, align(center, text(size: 9pt, weight: "bold", fill: ink)[#body]))
  }
  let flow(..pts) = line(..pts, stroke: 1.3pt + muted, mark: (end: ">", fill: muted, size: .25))
  let tag(p, body, anchor: "center") = content(p, anchor: anchor, box(fill: white, inset: 2pt,
    text(size: 8.5pt, fill: muted, style: "italic")[#body]))

  content((0, 1.3), text(size: 13pt, weight: "bold", fill: ink)[One fishing day in the lake village])

  // the day, top to bottom
  card((0, 0), 4.2, 0.9, blue, [Lake holds *S* quintals])
  card((0, -1.6), 6.0, 1.0, blue, [Fair share = *S / 16*, announced to all])
  card((0, -3.2), 6.0, 1.0, aqua, [Each villager privately asks for a catch])
  ask((0, -5.0), 1.7, 0.9, violet, [Over the \ fair share?])
  card((-5.4, -5.0), 2.4, 0.9, muted, [No sanction])
  ask((0, -7.4), 2.1, 1.0, orange, [Partial sarpanch \ and Purab tola?])
  card((5.4, -7.4), 2.0, 0.9, orange, [*Let off*], fill: orange.lighten(85%))
  card((-3.3, -9.4), 3.0, 1.1, red, [1st time: \ public warning])
  card((0, -9.4), 3.0, 1.1, red, [2nd time: \ fine 2 × excess])
  card((3.3, -9.4), 3.0, 1.1, red, [3rd time on: \ banned next day])
  card((0, -11.3), 7.6, 1.0, blue, [Fish left double overnight, up to 160 quintals \ #text(size: 8pt, fill: muted)[the lake collapses for good if fewer than 8 are left]])

  // arrows
  flow((0, -0.45), (0, -1.1))
  flow((0, -2.1), (0, -2.7))
  flow((0, -3.7), (0, -4.1))
  flow((-1.7, -5.0), (-4.2, -5.0))
  flow((0, -5.9), (0, -6.4))
  flow((2.1, -7.4), (4.4, -7.4))
  line((0, -8.4), (0, -8.55), stroke: 1.3pt + muted)
  line((-3.3, -8.55), (3.3, -8.55), stroke: 1.3pt + muted)
  flow((-3.3, -8.55), (-3.3, -8.85))
  flow((0, -8.55), (0, -8.85))
  flow((3.3, -8.55), (3.3, -8.85))
  flow((-3.3, -9.95), (-3.3, -10.8))
  flow((0, -9.95), (0, -10.8))
  flow((3.3, -9.95), (3.3, -10.8))
  flow((-5.4, -5.45), (-5.4, -11.3), (-3.8, -11.3))
  flow((5.4, -7.85), (5.4, -11.3), (3.8, -11.3))
  flow((0, -11.8), (0, -12.3), (-7.0, -12.3), (-7.0, 0), (-2.1, 0))

  // labels on the arrows
  tag((-2.95, -4.75), [no])
  tag((0.25, -6.15), [yes], anchor: "west")
  tag((3.25, -7.15), [yes])
  tag((-0.2, -8.3), [no: count the strikes], anchor: "east")
  tag((-3.5, -12.55), [next day])
})
