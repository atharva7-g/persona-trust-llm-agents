// The blog post as a paged PDF in a thyme-like style (monochrome scholarly look of @preview/thyme's blog preset:
// serif body, mono metadata, "01"-numbered sections, notes in the right margin), with real A4 pages, a running
// header, page numbers, and each main section on a new page.
// Build: typst compile --root blog/site blog/site/village.typ
#import "@preview/marge:0.1.0": sidenote

#let paper = oklch(96%, 0, 0deg)
#let ink = oklch(21%, 0, 0deg)
#let muted = oklch(47%, 0, 0deg)
#let surface = oklch(92%, 0, 0deg)
#let serif = ("Libertinus Serif",)  // thyme: STIX Two Text first; not installed here
#let mono = ("DejaVu Sans Mono",)  // thyme: CommitMono first
#let title = [AI agents simulating an Indian village]

#set document(title: title, author: "Atharva Gupta")
#set page(
  paper: "a4",
  margin: (left: 2.2cm, right: 6.4cm, top: 2.4cm, bottom: 2.4cm),
  fill: paper,
  header: context if here().page() > 1 {
    set text(font: mono, size: 7.5pt, fill: muted)
    grid(columns: (1fr, auto), [AI agents simulating an Indian village], [Atharva Gupta · 2026])
    v(-4pt)
    line(length: 100%, stroke: 0.4pt + muted)
  },
  footer: context {
    set text(font: mono, size: 7.5pt, fill: muted)
    align(left, counter(page).display("01"))
  },
)
#set text(font: serif, size: 10.8pt, fill: ink, lang: "en")
#set par(justify: true, leading: 0.62em, spacing: 1.05em)
#show link: it => underline(stroke: 0.4pt + muted, offset: 2pt, it)
#show raw: set text(font: mono, size: 0.84em)
// code and wide figures run into the margin, like thyme's wide blocks
#let wide = 100% + 3.8cm
#show raw.where(block: true): it => block(width: wide, fill: surface, inset: 8pt, radius: 2pt, breakable: false,
  text(size: 7.6pt, it))

// headings: "01" mono number, serif title, rule under level 1; sections 2+ start on a new page
#set heading(numbering: "1.1")
#show heading: set block(sticky: true)
#show heading.where(level: 1): it => {
  // the big sections start on a new page; the short opening sections run on
  let fresh = ("Architecture in detail", "Findings", "Limitations and next steps", "Prompts and settings")
  if fresh.contains(it.body.text) { pagebreak(weak: true) }
  block(above: 1.6em, below: 1em, width: 100%, {
    text(font: mono, size: 8.5pt, fill: muted, baseline: -1pt,
      if it.numbering == none { "" } else if it.numbering == "1.1" { numbering("01", counter(heading).get().first()) } else { "Appendix " + numbering(it.numbering, ..counter(heading).get()) })
    h(0.6em)
    text(size: 17pt, weight: "bold", it.body)
    v(-0.6em)
    line(length: 100%, stroke: 0.6pt + ink)
  })
}
#show heading.where(level: 2): it => block(above: 1.4em, below: 0.7em,
  text(size: 12.5pt, weight: "bold", it.body))
#show heading.where(level: 3): it => block(above: 1.2em, below: 0.6em,
  text(size: 11pt, style: "italic", it.body))

// footnotes go to the right margin, as in thyme
#show footnote: it => sidenote(numbering: "1", padding: (left: 1.2em, right: 1.4cm), format: n => {
  set text(size: 8.2pt, fill: muted)
  set par(justify: false, leading: 0.45em)
  n.default
}, it.body)

// figures and tables: monochrome, thin rules, never split across pages
#show figure: set block(breakable: false, above: 1.4em, below: 1.4em)
#show footnote.entry: none
#set footnote.entry(separator: none)
#show figure.caption: it => text(size: 8.8pt, fill: muted, it)
#set table(stroke: (x, y) => if y == 0 { (top: 0.8pt + ink, bottom: 0.5pt + ink) } else { none },
  inset: (x: 6pt, y: 4pt))
#show table: it => block(stroke: (bottom: 0.8pt + ink), it)
#show table.cell.where(y: 0): set text(weight: "bold")
#show table: set text(size: 9.4pt)
#set enum(indent: 0.3em)
#show bibliography: set text(size: 9.4pt)

// title block (thyme post header)
#block(par(justify: false, text(size: 26pt, weight: "bold", hyphenate: false, title)))
#v(-0.4em)
#text(size: 13pt, style: "italic", fill: muted)[A village of LLM agents built from real WVS-7 India respondents]
#v(0.3em)
#line(length: 100%, stroke: 0.6pt + ink)
#v(-0.3em)
#{
  set text(font: mono, size: 8pt)
  grid(columns: (6em, 1fr), row-gutter: 0.55em,
    text(fill: muted)[author], [Atharva Gupta],
  )
}
#v(-0.3em)
#line(length: 100%, stroke: 0.6pt + ink)
#v(0.4em)
#block(inset: (left: 1em), stroke: (left: 1.5pt + muted))[
  #set text(style: "italic")
  Recent advances in LLMs have enabled them to be integrated into complex agents. One such emerging application is
  applying agents to study societies. Artificial societies built from LLM agents are becoming a practical research
  tool in economics, political science, sociology, and computer science.
]

#include "posts/body.typ"
