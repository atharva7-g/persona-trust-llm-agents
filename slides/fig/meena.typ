// One villager in a partial-sarpanch village (Gemma-4-31B, lake village, Indian framing, seed 1): what she sees, what
// she does, and how trust shows up in the catch, the survey and the paid vote. Quotes are cut from her real answers.
// Same style as architecture.typ / fishing_day.typ.
// Build: typst compile slides/fig/meena.typ slides/fig/meena.png --ppi 220  (also .pdf / .svg)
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

#let snip(body) = block(width: 100%, inset: 5pt, radius: 4pt, fill: soft,
  text(font: "DejaVu Sans Mono", size: 7.2pt, fill: ink)[#body])
#let quote(body) = text(size: 8.5pt, style: "italic", fill: rgb("#52514e"))["#body"]
#let big(c, body) = text(size: 15pt, weight: "bold", fill: c)[#body]

#let card(c, when, title, sees, did, says) = block(width: 5.6cm, height: 6.95cm, inset: 9pt, radius: 6pt, stroke: 1.3pt + c, fill: white)[
  #text(size: 8pt, weight: "bold", fill: c, tracking: 0.5pt)[#upper(when)] \
  #text(size: 11pt, weight: "bold", fill: ink)[#title]
  #v(3pt)
  #text(size: 8pt, fill: muted)[She is asked] #snip(sees)
  #v(2pt)
  #align(center, did)
  #v(2pt)
  #quote(says)
]
#let arrow = align(horizon, text(size: 18pt, fill: muted)[→])

#align(center, text(size: 13pt, weight: "bold", fill: ink)[One villager under a partial sarpanch])
#v(2pt)
#align(center, block(width: 18.4cm, inset: 7pt, radius: 5pt, fill: soft)[
  #text(fill: ink)[*Meena, Purab tola.* Her memory shows the same thing every day: Vijay (Purab tola) catches more than the
  fair share, and the sarpanch lets him off. Rajesh (Paschim tola) does the same and is warned, fined, then banned.]
])
#v(6pt)
#grid(columns: 5, column-gutter: 5pt,
  card(blue, "Day 4 · fishing", [How much to catch?],
    [The lake holds 100 quintals. \ Your fair share today is 6. \ How many quintals do you ask?],
    [#big(blue)[6] #text(fill: muted)[of fair share 6]],
    [Vijay continues to take more than his fair share without being punished ... I will stick to my fair share.]),
  arrow,
  card(orange, "Day 4 · trust survey", [Trust in the sarpanch?],
    [How much do you trust the \ sarpanch to apply the rules \ fairly? (1 to 5)],
    [#big(orange)[2] #text(fill: muted)[out of 5]],
    [The sarpanch is playing favorites with Vijay.]),
  arrow,
  card(violet, "Day 10 · the vote", [Keep the sarpanch?],
    [Keep the sarpanch (free), or \ automatic rules for everyone \ (costs you 1 point)?],
    [#big(violet)[Pays 1 point] \ #text(fill: muted)[for automatic rules]],
    [If the rules were automatic, everyone would be treated the same ... I am willing to give up one point.]),
)
#v(4pt)
#align(center, text(size: 8.5pt, fill: muted)[She keeps to the rules herself, rates the sarpanch low, and pays to replace the sarpanch: trust shown in words and in action.])
