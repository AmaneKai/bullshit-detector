#let todo(body) = text(fill: rgb("#b00020"), [\[TODO: #body\]])

// Change marks, used only by main-tracked.typ: added text is green, deleted text is red and struck through.
#let add(body) = text(fill: rgb("#1a7f37"), body)
#let del(body) = text(fill: rgb("#cf222e"), strike(body))
