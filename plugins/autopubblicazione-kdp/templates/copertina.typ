// copertina.typ — copertine KDP: ebook (solo fronte) e cartacee avvolgenti (retro + dorso + fronte).
// Popolato da scripts/kdp_lib/copertine.py tramite copertina.json; nessun dato del libro è scritto qui.
// Tutte le misure geometriche nel JSON sono in pollici; l'origine è l'angolo superiore sinistro.
// Struttura a due livelli: sfondi (estesi fino all'abbondanza) e contenuti (entro il rifilo e le zone sicure).

#let c = json("copertina.json")
#let g = c.geometria
#let pal = c.palette
#let st = c.stile
#let col(x) = rgb(x)
#let inch(x) = x * 1in

#set page(width: inch(g.larghezza), height: inch(g.altezza), margin: 0pt, fill: col(pal.sfondo))
#set text(lang: c.lingua, region: c.regione, hyphenate: false, fill: col(pal.testo))
#set par(justify: false)

#let font-titolo = if c.font_titolo != "" { c.font_titolo } else { st.font_titolo }
#let font-testo = st.font_testo

// Riduce il corpo finché il testo sta nel riquadro indicato; se non basta il corpo minimo,
// registra un marcatore <trabocco> che lo script trasforma in errore di verifica.
#let adatta(contenuto, larghezza, altezza, massimo, minimo: 7pt, passo: 0.93, nome: "testo") = context {
  let corpo = massimo
  let misura = measure(block(width: larghezza, text(size: corpo, contenuto)))
  while (misura.height > altezza) and (corpo > minimo) {
    corpo = calc.max(corpo * passo, minimo)
    misura = measure(block(width: larghezza, text(size: corpo, contenuto)))
  }
  if misura.height > altezza + 0.5pt { [#metadata(nome) <trabocco>] }
  block(width: larghezza, text(size: corpo, contenuto))
}

// ------------------------------------------------------------------ sfondi
#let motivo-geometrico(w, h) = {
  for f in c.motivo {
    if f.tipo == "cerchio" {
      place(top + left, dx: w * f.x - w * f.r, dy: h * f.y - w * f.r,
        circle(radius: w * f.r,
          fill: if f.pieno { col(f.colore).transparentize(f.trasparenza * 100%) } else { none },
          stroke: if f.pieno { none } else { (paint: col(f.colore), thickness: w * 0.004) }))
    } else if f.tipo == "linea" {
      place(top + left, line(start: (w * f.x1, h * f.y1), end: (w * f.x2, h * f.y2),
        stroke: (paint: col(f.colore).transparentize(f.trasparenza * 100%), thickness: w * f.spessore)))
    } else if f.tipo == "rettangolo" {
      place(top + left, dx: w * f.x, dy: h * f.y,
        rect(width: w * f.w, height: h * f.h, fill: col(f.colore).transparentize(f.trasparenza * 100%), stroke: none))
    }
  }
}

#let sfondo-fronte(w, h) = {
  if c.modello == "immagine" and c.immagine_fronte != "" {
    place(top + left, image(c.immagine_fronte, width: w, height: h, fit: "cover"))
    if st.velatura {
      place(top + left, rect(width: w, height: h * 0.5,
        fill: gradient.linear(col(pal.velatura).transparentize(20%), col(pal.velatura).transparentize(100%), angle: 90deg)))
      place(top + left, dy: h * 0.72, rect(width: w, height: h * 0.28,
        fill: gradient.linear(col(pal.velatura).transparentize(100%), col(pal.velatura).transparentize(25%), angle: 90deg)))
    }
  } else {
    place(top + left, rect(width: w, height: h, fill: col(pal.sfondo)))
    if c.modello == "geometrica" { motivo-geometrico(w, h) }
    if c.modello == "moderna" {
      place(top + left, dy: h * 0.64, rect(width: w, height: h * 0.36, fill: col(pal.accento)))
    }
  }
}

// ------------------------------------------------------------------ contenuto del fronte (entro il rifilo)
#let contenuto-fronte(w, h, m, bordo) = {
  let utile = w - 2 * m
  let allin = if st.allineamento == "sinistra" { left } else { center }
  if c.modello == "classica" {
    place(top + left, dx: bordo, dy: bordo,
      rect(width: w - 2 * bordo, height: h - 2 * bordo, stroke: (paint: col(pal.accento), thickness: w * 0.0035)))
    place(top + left, dx: bordo + w * 0.012, dy: bordo + w * 0.012,
      rect(width: w - 2 * bordo - w * 0.024, height: h - 2 * bordo - w * 0.024, stroke: (paint: col(pal.accento), thickness: w * 0.0012)))
  }
  let x0 = calc.max(m, bordo) + w * 0.05
  let largh = w - 2 * x0
  if c.serie != "" {
    place(top + left, dx: x0, dy: h * 0.075, block(width: largh, align(allin,
      text(font: font-testo, size: w * 0.03, tracking: 0.12em, fill: col(pal.testo), smallcaps(c.serie)))))
  }
  let y-titolo = if c.modello == "moderna" { h * 0.15 } else if c.modello == "minimale" { h * 0.34 } else { h * 0.2 }
  let h-titolo = if c.modello == "minimale" { h * 0.2 } else { h * 0.3 }
  if c.modello in ("classica", "minimale") {
    place(top + left, dx: (w - w * 0.16) / 2, dy: y-titolo - h * 0.04,
      line(length: w * 0.16, stroke: (paint: col(pal.accento), thickness: w * 0.003)))
  }
  let titolo = {
    set par(leading: 0.25em)
    text(font: font-titolo, weight: st.peso_titolo, tracking: st.spaziatura_titolo * 1em, fill: col(pal.testo),
      if st.titolo_maiuscolo { upper(c.titolo) } else { c.titolo })
  }
  place(top + left, dx: x0, dy: y-titolo, block(width: largh, align(allin, {
    adatta(titolo, largh, h-titolo, w * st.corpo_titolo, minimo: 9pt, nome: "titolo in copertina")
    if c.sottotitolo != "" {
      v(h * 0.025)
      adatta(text(font: font-testo, style: "italic", fill: col(pal.testo), c.sottotitolo), largh, h * 0.1, w * 0.05, nome: "sottotitolo")
    }
  })))
  if c.modello == "classica" {
    // ornamento centrale: rombo fra due filetti
    let yo = h * 0.6
    let lato = w * 0.022
    place(top + left, dx: w / 2 - w * 0.14, dy: yo, line(length: w * 0.1, stroke: (paint: col(pal.accento), thickness: w * 0.0018)))
    place(top + left, dx: w / 2 + w * 0.04, dy: yo, line(length: w * 0.1, stroke: (paint: col(pal.accento), thickness: w * 0.0018)))
    place(top + left, dx: w / 2 - lato / 2, dy: yo - lato / 2, rotate(45deg, square(size: lato, fill: col(pal.accento))))
  }
  let y-autore = if c.modello == "moderna" { h * 0.76 } else { h * 0.83 }
  let colore-autore = if c.modello == "moderna" { col(pal.testo_su_accento) } else { col(pal.testo) }
  place(top + left, dx: x0, dy: y-autore, block(width: largh, align(allin,
    adatta(text(font: font-testo, fill: colore-autore, tracking: 0.12em,
      if st.autore_maiuscolo { upper(c.autore) } else { smallcaps(c.autore) }), largh, h * 0.08, w * st.corpo_autore, nome: "nome dell'autore"))))
}

// ------------------------------------------------------------------ contenuto del retro (quarta)
#let contenuto-retro(w, h, m, barcode) = {
  let largh = w - 2 * m - w * 0.1
  let x0 = (w - largh) / 2
  let y0 = h * 0.1
  let disponibile = barcode.y - y0 - h * 0.05
  set text(font: font-testo, fill: col(pal.testo_retro))
  set par(justify: true, leading: 0.55em, spacing: 0.8em)
  let quota-quarta = if c.biografia != "" { 0.7 } else { 0.95 }
  place(top + left, dx: x0, dy: y0, block(width: largh, {
    if c.quarta != "" { adatta(c.quarta, largh, disponibile * quota-quarta, w * 0.036, minimo: 7.5pt, nome: "quarta di copertina") }
    if c.biografia != "" {
      v(1.1em)
      line(length: 18%, stroke: (paint: col(pal.accento_retro), thickness: 0.6pt))
      v(0.5em)
      adatta(text(style: "italic", c.biografia), largh, disponibile * 0.25, w * 0.028, nome: "biografia in quarta")
    }
  }))
  if c.guide {
    place(top + left, dx: barcode.x, dy: barcode.y,
      rect(width: barcode.w, height: barcode.h, fill: white, stroke: (paint: red, thickness: 0.8pt, dash: "dashed")))
    place(top + left, dx: barcode.x, dy: barcode.y + barcode.h / 2 - 4pt,
      block(width: barcode.w, align(center, text(size: 6pt, fill: red, font: "Fira Sans")[area codice a barre KDP])))
  }
}

// ------------------------------------------------------------------ dorso
#let contenuto-dorso(w, alt) = context {
  if c.testo_dorso {
    let lungh = alt - 2 * inch(g.dorso_margine_verticale)
    let spessore-utile = w - 2 * inch(g.dorso_margine_testo)
    let corpo = calc.min(spessore-utile * 0.9, 13pt)
    // bordi «bounds»: la riga misura l'ingombro reale dei glifi (ascendenti e discendenti compresi),
    // così la centratura è simmetrica e nessun discendente entra nella fascia di rispetto del dorso
    let riga(corpo) = text(size: corpo, fill: col(pal.testo_dorso), top-edge: "bounds", bottom-edge: "bounds", {
      text(font: font-titolo, weight: st.peso_titolo, c.titolo_dorso)
      h(1.5em)
      text(font: font-testo, tracking: 0.08em, smallcaps(c.autore))
    })
    // una sola riga: se è più lunga o più alta dello spazio utile il corpo si riduce in proporzione
    let m = measure(riga(corpo))
    let fattore = calc.min(1.0, lungh / m.width, spessore-utile / m.height)
    if fattore < 1.0 { corpo = corpo * fattore * 0.98 }
    if corpo < 7pt { [#metadata("testo sul dorso (sotto 7 pt)") <trabocco>] }
    let contenuto = box(width: lungh, height: spessore-utile, clip: true, align(center + horizon, riga(corpo)))
    let angolo = if c.dorso_direzione == "dal_basso" { -90deg } else { 90deg }
    place(center + horizon, rotate(angolo, reflow: true, contenuto))
  }
}

// ------------------------------------------------------------------ composizione
#if c.modo == "ebook" {
  let w = inch(g.larghezza)
  let h = inch(g.altezza)
  sfondo-fronte(w, h)
  contenuto-fronte(w, h, inch(g.sicurezza), inch(g.bordi))
} else {
  let b = inch(g.esterno)            // abbondanza (bleed) o risvolto (wrap) sul perimetro
  let tw = inch(g.rifilo_larghezza)
  let th = inch(g.rifilo_altezza)
  let sp = inch(g.dorso)
  let cer = inch(g.cerniera)         // zona cerniera (solo copertina rigida; 0 per la flessibile)
  let sic = inch(g.sicurezza)
  let W = inch(g.larghezza)
  let H = inch(g.altezza)
  let x-dorso = b + tw + cer
  let x-fronte = x-dorso + sp + cer
  let barcode = (x: inch(g.barcode.x) - b, y: inch(g.barcode.y) - b, w: inch(g.barcode.w), h: inch(g.barcode.h))
  // sfondi
  place(top + left, rect(width: x-dorso, height: H, fill: col(pal.sfondo_retro)))
  place(top + left, dx: x-dorso, rect(width: sp, height: H, fill: col(pal.sfondo_dorso)))
  place(top + left, dx: x-dorso + sp, block(width: W - x-dorso - sp, height: H, clip: true, sfondo-fronte(W - x-dorso - sp, H)))
  // contenuti
  place(top + left, dx: b, dy: b, block(width: tw, height: th, contenuto-retro(tw, th, sic, barcode)))
  place(top + left, dx: x-dorso, block(width: sp, height: H, contenuto-dorso(sp, H)))
  place(top + left, dx: x-fronte, dy: b, block(width: tw, height: th, contenuto-fronte(tw, th, sic, inch(g.bordi))))
  if c.guide {
    let rosso = (paint: red, thickness: 0.6pt, dash: "dashed")
    let blu = (paint: blue, thickness: 0.5pt, dash: "dotted")
    place(top + left, dx: b, dy: b, rect(width: W - 2 * b, height: H - 2 * b, stroke: rosso))
    for x in (x-dorso, x-dorso + sp) { place(top + left, dx: x, line(length: H, angle: 90deg, stroke: rosso)) }
    let zc = inch(g.at("zona_cerniera", default: 0))
    if zc > 0pt {
      for x in (x-dorso - zc, x-dorso + sp + zc) { place(top + left, dx: x, line(length: H, angle: 90deg, stroke: blu)) }
    }
    place(top + left, dx: b + sic, dy: b + sic, rect(width: tw - 2 * sic, height: th - 2 * sic, stroke: blu))
    place(top + left, dx: x-fronte + sic, dy: b + sic, rect(width: tw - 2 * sic, height: th - 2 * sic, stroke: blu))
    if c.testo_dorso {
      place(top + left, dx: x-dorso + inch(g.dorso_margine_testo), dy: inch(g.dorso_margine_verticale),
        rect(width: sp - 2 * inch(g.dorso_margine_testo), height: H - 2 * inch(g.dorso_margine_verticale), stroke: blu))
    }
  }
}
