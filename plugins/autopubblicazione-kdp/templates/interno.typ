// interno.typ — modello di impaginazione degli interni per KDP (copertina flessibile e rigida)
// Generato e popolato da scripts/kdp_lib/interno.py: non contiene dati del libro.
// Tutti i parametri arrivano da meta.json (geometria in pollici, stile, testi di servizio).

#let meta = json("meta.json")
#let g = meta.geometria
#let s = meta.stile
#let t = meta.testi

// ---------- funzioni di servizio richieste dal writer Typst di Pandoc ----------
#let horizontalrule = align(center, block(above: 1.4em, below: 1.4em, text(tracking: 0.6em)[\*\*\*]))
#let blockquote(body) = pad(left: 1.6em, right: 1.6em, block(above: 1em, below: 1em, text(size: 0.94em, body)))
#let endnote(num, contents) = [#num. #contents]

// ---------- rilevamento delle pagine bianche di servizio ----------
// Una pagina è "bianca" se cade fra la fine di un capitolo (marcatore <fine-sezione>)
// e l'apertura del capitolo successivo: su tali pagine non si stampano testatina né folio.
#let sel-aperture = selector.or(heading.where(level: 1), <apertura>)
#let pagina-bianca(p) = {
  if query(<fine-libro>).any(f => f.location().page() < p) { return true }
  query(<fine-sezione>).any(f => {
    let fp = f.location().page()
    if fp >= p { return false }
    let succ = query(sel-aperture.after(f.location()))
    succ.len() > 0 and p < succ.first().location().page()
  })
}
#let apertura-capitolo(p) = query(sel-aperture).any(h => h.location().page() == p)
#let in-corpo(p) = {
  let inizio = query(<inizio-corpo>)
  inizio.len() > 0 and p >= inizio.first().location().page()
}

// ---------- pagina ----------
#set document(title: meta.titolo, author: meta.autore_documento, keywords: meta.parole_chiave)
#set page(
  width: g.pagina_larghezza * 1in,
  height: g.pagina_altezza * 1in,
  margin: (
    inside: g.margine_interno * 1in,
    outside: g.margine_esterno * 1in,
    top: g.margine_alto * 1in,
    bottom: g.margine_basso * 1in,
  ),
  binding: left,
  header-ascent: 40%,
  footer-descent: 35%,
  header: context {
    let p = here().page()
    if s.testatine and in-corpo(p) and not apertura-capitolo(p) and not pagina-bianca(p) {
      set text(size: 0.78em, tracking: 0.08em)
      if calc.even(p) {
        align(left, smallcaps(meta.testatina_pari))
      } else {
        let prec = query(heading.where(level: 1).before(here()))
        let tit = if s.testatina_dispari == "capitolo" and prec.len() > 0 { prec.last().body } else { meta.titolo }
        align(right, smallcaps(tit))
      }
    }
  },
  footer: context {
    let p = here().page()
    if in-corpo(p) and not pagina-bianca(p) {
      set text(size: 0.85em, number-type: "lining")
      align(center, counter(page).display("1"))
    }
  },
)

// ---------- testo ----------
#set text(
  font: (s.font_testo, "Libertinus Serif"),
  size: s.corpo_pt * 1pt,
  lang: meta.lingua,
  region: meta.regione,
  hyphenate: true,
  number-type: "old-style",
)
#set par(
  justify: true,
  leading: s.interlinea_em * 1em,
  spacing: s.interlinea_em * 1em,
  first-line-indent: (amount: s.rientro_em * 1em, all: s.rientro_primo_paragrafo),
)
#set smartquote(
  enabled: s.virgolette != "originali",
  quotes: if s.virgolette == "caporali" { (double: ("«", "»"), single: ("‘", "’")) }
          else { (double: ("“", "”"), single: ("‘", "’")) },
)
#set footnote.entry(separator: line(length: 25%, stroke: 0.4pt), gap: 0.5em)
#show footnote.entry: set text(size: 0.82em)
#show quote.where(block: true): it => blockquote(it.body)
#show figure: set block(breakable: false)
#show figure.caption: set text(size: 0.85em, style: "italic")
#show image: it => align(center, it)
#show raw: set text(font: ("DejaVu Sans Mono",), size: 0.85em)
#show link: it => it.body

// ---------- titoli ----------
#let numero-capitolo(n) = {
  let modo = s.numerazione_capitoli
  if modo == "romani" { numbering("I", n) }
  else if modo == "parole" {
    let parole = t.numeri_in_lettere
    if n <= parole.len() { parole.at(n - 1) } else { str(n) }
  }
  else { str(n) }
}
#let contatore-capitoli = counter("capitoli")

#show heading.where(level: 1): it => {
  [#metadata("fine") <fine-sezione>]
  if s.capitoli_a_destra { pagebreak(to: "odd", weak: true) } else { pagebreak(weak: true) }
  v(g.discesa_capitolo * 1in)
  let numerato = it.numbering != none and s.numerazione_capitoli != "nessuna"
  set par(first-line-indent: 0pt, justify: false)
  if numerato {
    contatore-capitoli.step()
    align(center, text(size: 0.9em, tracking: 0.18em, smallcaps[#t.etichetta_capitolo #context numero-capitolo(contatore-capitoli.get().first())]))
    v(0.9em)
  }
  align(center, text(size: 1.55em, weight: "regular", hyphenate: false, it.body))
  v(2.6em)
}
#show heading.where(level: 2): it => {
  set par(first-line-indent: 0pt, justify: false)
  block(above: 1.8em, below: 1em, sticky: true, text(size: 1.08em, style: "italic", hyphenate: false, it.body))
}
#show heading.where(level: 3): it => {
  set par(first-line-indent: 0pt)
  block(above: 1.4em, below: 0.8em, sticky: true, smallcaps(it.body))
}
#set heading(numbering: "1")

// ---------- pagine preliminari ----------
#let pagina-vuota() = { pagebreak(); [#box()] }

#let occhietto() = {
  set par(justify: false, first-line-indent: 0pt)
  v(28%)
  align(center, text(size: 1.25em, tracking: 0.12em, hyphenate: false, upper(meta.titolo)))
}

#let frontespizio() = {
  set par(first-line-indent: 0pt, justify: false)
  v(16%)
  align(center, text(size: 1.15em, tracking: 0.1em, smallcaps(meta.autore)))
  v(2.5em)
  align(center, text(size: 2.1em, hyphenate: false, meta.titolo))
  if meta.sottotitolo != "" {
    v(0.8em)
    align(center, text(size: 1.15em, style: "italic", hyphenate: false, meta.sottotitolo))
  }
  if meta.serie != "" {
    v(1.2em)
    align(center, text(size: 0.9em, smallcaps(meta.serie)))
  }
  v(1fr)
  if meta.marchio != "" { align(center, text(size: 0.9em, tracking: 0.1em, smallcaps(meta.marchio))) }
  v(4%)
}

#let colophon() = {
  set par(first-line-indent: 0pt, justify: false, spacing: 0.75em)
  set text(size: 0.8em)
  v(1fr)
  for riga in meta.colophon { block(riga) }
}

#let dedica() = {
  v(22%)
  align(right, block(width: 70%, align(right, text(style: "italic", meta.dedica))))
}

#let epigrafe() = {
  v(22%)
  align(right, block(width: 72%, {
    set par(first-line-indent: 0pt, justify: false)
    align(left, text(style: "italic", meta.epigrafe.testo))
    if meta.epigrafe.fonte != "" { v(0.6em); align(right, text(size: 0.9em, [— #meta.epigrafe.fonte])) }
  }))
}

#let indice() = {
  set par(first-line-indent: 0pt)
  [#metadata("indice") <apertura>]
  align(center, text(size: 1.3em, t.titolo_indice))
  v(2em)
  set text(number-type: "lining")
  show outline.entry: it => block(above: 0.75em, link(it.element.location(), it.indented(none, it.inner())))
  outline(title: none, depth: 1, indent: 0pt)
}

// ---------- composizione ----------
#occhietto()
#pagina-vuota()
#pagebreak()
#frontespizio()
#pagebreak()
#colophon()
#if meta.dedica != "" { pagebreak(to: "odd"); dedica() }
#if meta.epigrafe.testo != "" { pagebreak(to: "odd"); epigrafe() }
#if s.indice == "inizio" { pagebreak(to: "odd"); indice() }

#pagebreak(to: "odd")
#counter(page).update(1)
#[#metadata("inizio") <inizio-corpo>]
#eval(read("corpo.typ"), mode: "markup", scope: (horizontalrule: horizontalrule, blockquote: blockquote, endnote: endnote))

#if s.indice == "fine" {
  [#metadata("fine") <fine-sezione>]
  pagebreak(to: "odd")
  indice()
}

// Chiusura: numero di pagine pari, richiesto per la segnatura di stampa.
#context {
  [#metadata("fine") <fine-libro>]
  if calc.odd(here().page()) {
    pagebreak()
    box()
  }
}
