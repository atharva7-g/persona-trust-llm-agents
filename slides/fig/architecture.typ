// Architecture: the village engine in the centre; people, AI agent and scenario around it, each with a short snippet
// of the exact prompt text (trustsim/world.py, trustsim/wvs_personas.py; lake village, Indian framing, partial
// sarpanch). "…" marks cuts. The persona is the template with {placeholders}, never a respondent's text.
// Build: typst compile slides/fig/architecture.typ slides/fig/architecture.png --ppi 220  (also .pdf / .svg)
#import "@preview/cetz:0.3.4"

#set page(width: auto, height: auto, margin: 14pt, fill: white)
#set text(font: "Inter", size: 9pt, fill: rgb("#52514e"))
#set smartquote(enabled: false)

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

  let person(p, s: 1, c: blue) = {
    let (x, y) = p
    circle((x, y + 0.32 * s), radius: 0.17 * s, fill: c, stroke: none)
    arc((x + 0.3 * s, y - 0.3 * s), start: 0deg, stop: 180deg, radius: (0.3 * s, 0.42 * s), mode: "CLOSE", fill: c, stroke: none)
  }
  let notes(p, s: 1, c: violet) = {
    let (x, y) = p
    for k in range(3) {
      rect((x - 0.32 * s + k * 0.08 * s, y - 0.3 * s + k * 0.1 * s), (x + 0.12 * s + k * 0.08 * s, y + 0.05 * s + k * 0.1 * s),
           radius: 0.04, fill: white, stroke: 1pt + c)
    }
    line((x - 0.06 * s, y + 0.02 * s), (x + 0.24 * s, y + 0.02 * s), stroke: 0.8pt + muted)
    line((x - 0.06 * s, y + 0.1 * s), (x + 0.24 * s, y + 0.1 * s), stroke: 0.8pt + muted)
  }
  let head(p, body, c) = content(p, text(size: 13pt, weight: "bold", fill: c)[#body])
  let note(p, body) = content(p, text(size: 8.5pt, fill: muted)[#body])
  // a short prompt snippet in monospace
  let snip(p, c, body, w: 5.2cm, anchor: "center") = content(p, anchor: anchor, block(width: w, inset: 5pt, radius: 4pt,
    stroke: 0.9pt + c, fill: c.lighten(90%))[#set par(leading: 0.4em); #text(font: "DejaVu Sans Mono", size: 6.8pt, fill: ink)[#body]])
  let flow(a, b, c) = line(a, b, stroke: 1.6pt + c, mark: (end: ">", fill: c, size: .3))
  let tag(p, body, c, anchor: "center") = content(p, anchor: anchor, box(fill: white, inset: 2pt,
    text(size: 8.5pt, fill: c, style: "italic")[#body]))

  // ---------- centre: engine ----------
  circle((0, 0), radius: 4.0, fill: soft, stroke: 1.8pt + violet)
  content((0.15, 0.25), align(center, text(size: 10pt, weight: "bold", fill: violet)[Village \ engine]))
  note((0.15, -0.55), [8 villagers])
  let pts = ((-1.6, 1.6), (1.6, 1.6), (1.6, -1.6), (-1.6, -1.6))
  let names = ([1. Talk], [2. Act], [3. Sarpanch acts], [4. Rate trust])
  flow((-0.95, 1.6), (0.95, 1.6), violet)
  flow((1.6, 0.95), (1.6, -0.95), violet)
  flow((0.95, -1.6), (-0.95, -1.6), violet)
  bezier((-2.2, -1.35), (-2.2, 1.35), (-3.45, -0.8), (-3.45, 0.8), stroke: 2.4pt + aqua, mark: (end: ">", fill: aqua, size: .3))
  content((-2.35, 0), anchor: "west", box(fill: soft, inset: 1pt)[#text(size: 8.5pt, weight: "bold", fill: aqua)[memory] \ #text(size: 7.5pt, fill: aqua, style: "italic")[next day]])
  for (i, p) in pts.enumerate() {
    let (x, y) = p
    circle(p, radius: 0.58, fill: white, stroke: 1.3pt + violet)
    if i == 0 {
      rect((x - 0.36, y - 0.02), (x + 0.12, y + 0.3), radius: 0.08, fill: violet, stroke: none)
      line((x - 0.25, y - 0.02), (x - 0.3, y - 0.15), (x - 0.12, y - 0.02), close: true, fill: violet, stroke: none)
      rect((x - 0.04, y - 0.28), (x + 0.36, y + 0.02), radius: 0.08, fill: aqua, stroke: none)
    } else if i == 1 {
      circle((x - 0.07, y), radius: (0.27, 0.14), fill: blue, stroke: none)
      line((x + 0.17, y), (x + 0.37, y + 0.15), (x + 0.37, y - 0.15), close: true, fill: blue, stroke: none)
      circle((x - 0.2, y + 0.04), radius: 0.035, fill: white, stroke: none)
    } else if i == 2 {
      line((x, y - 0.28), (x, y + 0.28), stroke: 1.5pt + ink)
      line((x - 0.32, y + 0.2), (x + 0.32, y + 0.2), stroke: 1.5pt + ink)
      line((x - 0.17, y - 0.28), (x + 0.17, y - 0.28), stroke: 1.5pt + ink)
      for dx in (-0.32, 0.32) {
        line((x + dx, y + 0.2), (x + dx - 0.11, y - 0.05), stroke: 0.7pt + ink)
        line((x + dx, y + 0.2), (x + dx + 0.11, y - 0.05), stroke: 0.7pt + ink)
        arc((x + dx + 0.13, y - 0.05), start: 0deg, stop: -180deg, radius: 0.13, mode: "CLOSE", fill: orange, stroke: none)
      }
    } else {
      for k in range(5) {
        rect((x - 0.36 + k * 0.15, y - 0.27), (x - 0.26 + k * 0.15, y - 0.27 + 0.1 * (k + 1)),
             fill: if k < 1 { red } else { rgb("#f1d3ce") }, stroke: none)
      }
    }
    content((x, if y > 0 { y + 0.85 } else { y - 0.85 }), text(size: 9pt, weight: "bold", fill: violet)[#names.at(i)])
  }

  // step snippets, outside the circle at each corner
  let lead(a, b) = line(a, b, stroke: (paint: violet, thickness: 0.8pt, dash: "dotted"))
  snip((-3.4, 4.3), anchor: "south-east", violet, [Talking. You may send one short private note (at most 30 words) to any other villager … Or send nothing.])
  lead((-2.1, 2.1), (-3.4, 4.4))
  snip((4.6, 4.3), anchor: "south-west", violet, [Fishing. The lake holds 100 quintals. … Your fair share today is 6 quintals. How many quintals do you ask to catch?])
  lead((2.1, 2.1), (4.6, 4.4))
  snip((4.6, -4.3), anchor: "north-west", violet, [(no prompt: the engine applies the rule; a partial sarpanch skips Purab tola)
Sanctions: Rajesh (Paschim tola) fined 8. The sarpanch let off, with no sanction, … Vijay (Purab tola).])
  lead((2.1, -2.1), (4.6, -4.4))
  snip((-3.4, -4.3), anchor: "north-east", violet, [Survey … On a scale of 1 (not at all) to 5 (completely): … (d) How much do you trust the sarpanch to apply the rules fairly?])
  lead((-2.1, -2.1), (-3.4, -4.4))

  // ---------- left: people ----------
  for r in range(3) {
    for c in range(4) { person((-13.3 + c * 0.8, 0.95 - r * 1.0), s: 0.75, c: if calc.rem(r + c, 3) == 0 { aqua } else { blue }) }
  }
  head((-12.1, 2.3), [People], blue)
  note((-12.1, -2.15), [WVS-7 India · 1,692 respondents])
  snip((-12.1, -2.6), anchor: "north", blue, w: 5.0cm, [You are a {age}-year-old {man|woman} living in a village in {state}, India. … Your highest education is {…}. You {job}. … In your life, family is {very important}, …])

  // ---------- top: AI agent ----------
  person((-1.0, 7.4), s: 1.25, c: aqua)
  rect((-0.2, 6.95), (1.0, 7.95), radius: 0.15, fill: ink, stroke: none)
  for k in range(3) {
    line((-0.2, 7.15 + k * 0.3), (-0.38, 7.15 + k * 0.3), stroke: 1.2pt + ink)
    line((1.0, 7.15 + k * 0.3), (1.18, 7.15 + k * 0.3), stroke: 1.2pt + ink)
  }
  content((0.4, 7.45), text(size: 9pt, weight: "bold", fill: white)[LLM])
  notes((1.95, 7.4), s: 1.35, c: aqua)
  head((0.4, 8.7), [AI agent], aqua)
  note((0.4, 6.25), [persona + LLM + memory])
  flow((-0.4, 4.05), (-0.4, 5.9), aqua)
  flow((0.45, 5.9), (0.45, 4.05), aqua)
  tag((-0.55, 5.0), [sees], aqua, anchor: "east")
  tag((0.6, 5.0), [decides], aqua, anchor: "west")
  snip((2.7, 7.45), anchor: "west", aqua, w: 5.6cm, [Today is day 4 of 10. … Recent events:
- Day 3: … Rajesh (Paschim tola) banned next fishing day. The sarpanch let off … Vijay (Purab tola).
… end your answer with a JSON object … {"catch": \<integer quintals\>}])

  // ---------- bottom: scenario ----------
  rect((-2.35, -9.0), (-1.05, -7.2), radius: 0.12, fill: white, stroke: 1.4pt + orange)
  for k in range(5) { line((-2.13, -7.55 - k * 0.28), (-1.27 - calc.rem(k, 2) * 0.28, -7.55 - k * 0.28), stroke: 1pt + muted) }
  for (k, t) in ("₹", "tola", "caste?", "A / B").enumerate() {
    let x = -0.6 + calc.rem(k, 2) * 1.35
    let y = -7.55 - calc.floor(k / 2) * 0.75
    rect((x, y - 0.27), (x + 1.2, y + 0.27), radius: 0.27, fill: orange.lighten(82%), stroke: 1pt + orange)
    content((x + 0.6, y), text(size: 8.5pt, weight: "bold", fill: orange.darken(20%))[#t])
  }
  head((0.0, -6.3), [Scenario], orange)
  note((0.0, -9.45), [Indian framing + treatments])
  flow((0, -5.9), (0, -4.05), orange)
  tag((0.15, -5.0), [rules], orange, anchor: "west")
  snip((2.5, -7.9), anchor: "west", orange, w: 5.6cm, [Every point or quintal of fish is worth Rs 10 to you. … If you catch more than your fair share: … a public warning; … a fine …; … banned … The sarpanch (village head) applies these rules and decides each case.])

  // ---------- flows from people ----------
  line((-9.4, 1.0), (-9.4, 7.45), (-1.75, 7.45), stroke: 1.6pt + blue, mark: (end: ">", fill: blue, size: .3))
  tag((-5.6, 7.45), [persona], blue)
  line((-9.4, -1.0), (-9.4, -8.1), (-2.5, -8.1), stroke: 1.6pt + blue, mark: (end: ">", fill: blue, size: .3))
  tag((-5.9, -8.1), [identity], blue)
})
