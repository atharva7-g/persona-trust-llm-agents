// Shared body styles for every template option (tables, code, captions).
#let common(accent, body) = {
  set smartquote(enabled: true)
  show raw.where(block: true): it => block(width: 100%, fill: accent.lighten(92%), inset: 8pt, radius: 4pt,
    stroke: (left: 2.5pt + accent), text(size: 7.6pt, it))
  show figure.caption: set text(size: 9pt)
  set table(stroke: (x, y) => if y == 0 { (bottom: 0.8pt + accent) } else { (bottom: 0.3pt + luma(225)) },
    fill: (x, y) => if y == 0 { accent.lighten(85%) }, inset: (x: 6pt, y: 4.5pt))
  show table.cell.where(y: 0): set text(weight: "bold")
  body
}
