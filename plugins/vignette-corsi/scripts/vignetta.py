# vignetta.py - genera una vignetta o una striscia didattica in SVG da una specifica JSON.
# Uso: python3 vignetta.py <specifica.json> <uscita.svg>
# Personaggi originali disegnati in SVG (nessun personaggio di terzi), testo vivo nei fumetti,
# titolo e descrizione accessibili, animazione leggera solo con prefers-reduced-motion: no-preference.
# Solo libreria standard di Python 3.8 o successivo.
import html
import json
import sys

FONT = "'Atkinson Hyperlegible',system-ui,sans-serif"
MONO = "'JetBrains Mono',ui-monospace,monospace"
PALETTE = {"sfondo": "#fff6e9", "tratto": "#18233a", "carta": "#ffffff",
           "accento": "#c2352b", "secondario": "#13305e", "mascotte": "#ffc145", "pavimento": "#e2e7f1"}
ESPRESSIONI = ("neutro", "felice", "dubbio", "sorpreso", "pensoso")
CORPO, RIGA, MAX_CAR = 17, 22, 24


def x(s):
    return html.escape(str(s), quote=True)


def luminanza(c):
    c = c.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contrasto(a, b):
    la, lb = sorted((luminanza(a), luminanza(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def a_capo(testo, massimo=MAX_CAR):
    if isinstance(testo, list):
        return testo
    righe, cor = [], ""
    for p in testo.split():
        if cor and len(cor) + 1 + len(p) > massimo:
            righe.append(cor); cor = p
        else:
            cor = (cor + " " + p).strip()
    if cor:
        righe.append(cor)
    return righe


def bocca(cx, cy, e, P):
    t = P["tratto"]
    if e == "felice":
        return f'<path d="M{cx-9} {cy} Q{cx} {cy+9} {cx+9} {cy}" stroke="{t}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
    if e == "sorpreso":
        return f'<circle cx="{cx}" cy="{cy+3}" r="4.5" fill="{t}"/>'
    if e == "dubbio":
        return f'<path d="M{cx-8} {cy+3} Q{cx} {cy-2} {cx+8} {cy+3}" stroke="{t}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
    if e == "pensoso":
        return f'<path d="M{cx-7} {cy+2} H{cx+7}" stroke="{t}" stroke-width="2.5" stroke-linecap="round"/>'
    return f'<path d="M{cx-8} {cy+1} Q{cx} {cy+5} {cx+8} {cy+1}" stroke="{t}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'


def segno(cx, cy, e, P):
    if e == "dubbio":
        return f'<text x="{cx}" y="{cy}" font-family="{FONT}" font-size="28" font-weight="700" fill="{P["accento"]}">?</text>'
    if e == "sorpreso":
        return f'<text x="{cx}" y="{cy}" font-family="{FONT}" font-size="28" font-weight="700" fill="{P["accento"]}">!</text>'
    if e == "pensoso":
        return (f'<circle cx="{cx}" cy="{cy-6}" r="4" fill="none" stroke="{P["tratto"]}" stroke-width="2"/>'
                f'<circle cx="{cx+10}" cy="{cy-18}" r="6" fill="none" stroke="{P["tratto"]}" stroke-width="2"/>')
    return ""


def figura(cx, base, e, P, capelli=True, occhiali=False, cravatta=False):
    """Figura umana stilizzata alta 170: testa a cy=base-130; nessun tratto riconoscibile."""
    t = P["tratto"]; cy = base - 130
    s = [f'<g stroke="{t}" stroke-width="3" stroke-linecap="round" fill="none">',
         f'<circle cx="{cx}" cy="{cy}" r="30" fill="{P["carta"]}"/>']
    if capelli:
        s.append(f'<path d="M{cx-26} {cy-12} Q{cx} {cy-42} {cx+26} {cy-12}" fill="{P["secondario"]}" stroke="{P["secondario"]}"/>')
    s += [f'<path d="M{cx} {cy+30} V{base-40}"/>', f'<path d="M{cx} {cy+45} L{cx-32} {cy+75}"/>',
          f'<path d="M{cx} {cy+45} L{cx+34} {cy+28}"/>', f'<path d="M{cx} {base-40} L{cx-20} {base}"/>',
          f'<path d="M{cx} {base-40} L{cx+20} {base}"/>']
    if occhiali:
        s.append(f'<circle cx="{cx-10}" cy="{cy+2}" r="8"/><circle cx="{cx+10}" cy="{cy+2}" r="8"/><path d="M{cx-2} {cy+2} H{cx+2}"/>')
    s.append("</g>")
    if cravatta:
        s.append(f'<path d="M{cx} {cy+32} L{cx-6} {cy+42} L{cx} {cy+62} L{cx+6} {cy+42} Z" fill="{P["accento"]}"/>')
    s.append(f'<circle cx="{cx-10}" cy="{cy+2}" r="3" fill="{t}"/><circle cx="{cx+10}" cy="{cy+2}" r="3" fill="{t}"/>')
    s.append(bocca(cx, cy + 16, e, P))
    s.append(segno(cx + 36, cy + 16, e, P))
    return "".join(s), cy - 40


def cartella(cx, base, e, P, etichetta="SKILL.md"):
    t = P["tratto"]; l, a = 204, 134; x0, y0 = cx - l / 2, base - a
    s = [f'<g class="galleggia"><path d="M{x0} {y0} H{x0+62} L{x0+78} {y0+16} H{x0+l-12} Q{x0+l} {y0+16} {x0+l} {y0+28} '
         f'V{y0+a-12} Q{x0+l} {y0+a} {x0+l-12} {y0+a} H{x0+12} Q{x0} {y0+a} {x0} {y0+a-12} Z" fill="{P["mascotte"]}" '
         f'stroke="{t}" stroke-width="3" stroke-linejoin="round"/>',
         f'<circle cx="{cx-30}" cy="{y0+54}" r="7" fill="{t}"/><circle cx="{cx+30}" cy="{y0+54}" r="7" fill="{t}"/>',
         bocca(cx, y0 + 76, e, P)]
    if etichetta:
        s.append(f'<rect x="{cx-70}" y="{y0+a-42}" width="140" height="26" rx="6" fill="{P["accento"]}"/>'
                 f'<text x="{cx}" y="{y0+a-24}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="#ffffff">{x(etichetta)}</text>')
    s.append(segno(x0 + l + 4, y0 + 40, e, P) + "</g>")
    return "".join(s), y0


def robot(cx, base, e, P, etichetta=""):
    t = P["tratto"]; y0 = base - 170
    s = [f'<g stroke="{t}" stroke-width="3" stroke-linejoin="round">',
         f'<path d="M{cx} {y0} V{y0+16}" fill="none"/><circle cx="{cx}" cy="{y0}" r="5" fill="{P["accento"]}"/>',
         f'<rect x="{cx-38}" y="{y0+16}" width="76" height="58" rx="12" fill="{P["carta"]}"/>',
         f'<rect x="{cx-30}" y="{y0+84}" width="60" height="56" rx="8" fill="{P["secondario"]}"/>',
         f'<path d="M{cx-14} {y0+140} V{base}" fill="none"/><path d="M{cx+14} {y0+140} V{base}" fill="none"/>',
         f'<path d="M{cx-30} {y0+96} L{cx-54} {y0+122}" fill="none"/><path d="M{cx+30} {y0+96} L{cx+54} {y0+80}" fill="none"/></g>',
         f'<rect x="{cx-22}" y="{y0+34}" width="12" height="10" rx="2" fill="{t}"/><rect x="{cx+10}" y="{y0+34}" width="12" height="10" rx="2" fill="{t}"/>',
         bocca(cx, y0 + 56, e, P), segno(cx + 44, y0 + 40, e, P)]
    if etichetta:
        s.append(f'<text x="{cx}" y="{y0+118}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="#ffffff">{x(etichetta)}</text>')
    return "".join(s), y0


def schermo(cx, base, e, P, etichetta=""):
    t = P["tratto"]; y0 = base - 150
    s = [f'<rect x="{cx-70}" y="{y0}" width="140" height="100" rx="10" fill="{P["carta"]}" stroke="{t}" stroke-width="3"/>',
         f'<path d="M{cx} {y0+100} V{base-12} M{cx-36} {base-6} H{cx+36}" stroke="{t}" stroke-width="5" stroke-linecap="round"/>',
         f'<circle cx="{cx-22}" cy="{y0+40}" r="6" fill="{t}"/><circle cx="{cx+22}" cy="{y0+40}" r="6" fill="{t}"/>',
         bocca(cx, y0 + 62, e, P), segno(cx + 78, y0 + 30, e, P)]
    if etichetta:
        s.append(f'<text x="{cx}" y="{y0+90}" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="{P["secondario"]}">{x(etichetta)}</text>')
    return "".join(s), y0


def server(cx, base, e, P, etichetta=""):
    t = P["tratto"]; y0 = base - 160
    s = [f'<rect x="{cx-50}" y="{y0}" width="100" height="160" rx="8" fill="{P["secondario"]}" stroke="{t}" stroke-width="3"/>']
    for k in range(3):
        yy = y0 + 18 + k * 30
        s.append(f'<rect x="{cx-38}" y="{yy}" width="76" height="20" rx="4" fill="{P["carta"]}"/><circle cx="{cx+28}" cy="{yy+10}" r="4" fill="{P["accento"]}"/>')
    s += [f'<circle cx="{cx-16}" cy="{y0+120}" r="5" fill="#ffffff"/><circle cx="{cx+16}" cy="{y0+120}" r="5" fill="#ffffff"/>',
          segno(cx + 56, y0 + 30, e, P)]
    if etichetta:
        s.append(f'<text x="{cx}" y="{base+0}" dy="-6" text-anchor="middle" font-family="{MONO}" font-size="14" font-weight="700" fill="#ffffff">{x(etichetta)}</text>')
    return "".join(s), y0


TIPI = {
    "studente": lambda cx, b, e, P, et: figura(cx, b, e, P, capelli=True),
    "docente": lambda cx, b, e, P, et: figura(cx, b, e, P, capelli=False, occhiali=True, cravatta=True),
    "collega": lambda cx, b, e, P, et: figura(cx, b, e, P, capelli=True, occhiali=True),
    "cartella": lambda cx, b, e, P, et: cartella(cx, b, e, P, et if et is not None else "SKILL.md"),
    "robot": lambda cx, b, e, P, et: robot(cx, b, e, P, et or ""),
    "schermo": lambda cx, b, e, P, et: schermo(cx, b, e, P, et or ""),
    "server": lambda cx, b, e, P, et: server(cx, b, e, P, et or ""),
}


def fumetto(xc, ytesta, righe, P, sinistra, destra, alto):
    larg = max(len(r) for r in righe) * CORPO * 0.56 + 36
    alt = len(righe) * RIGA + 22
    x0 = max(min(max(xc - larg / 2, sinistra + 10), destra - 10 - larg), sinistra + 10)
    y0 = alto
    yb = y0 + alt
    punta = min(max(xc, x0 + 30), x0 + larg - 30)
    d = (f'M{x0+14} {y0} H{x0+larg-14} Q{x0+larg} {y0} {x0+larg} {y0+14} V{yb-14} Q{x0+larg} {yb} {x0+larg-14} {yb} '
         f'H{punta+10} L{xc} {max(ytesta, yb+12)} L{punta-8} {yb} H{x0+14} Q{x0} {yb} {x0} {yb-14} V{y0+14} Q{x0} {y0} {x0+14} {y0} Z')
    s = [f'<path d="{d:s}" fill="{P["carta"]}" stroke="{P["tratto"]}" stroke-width="2.5" stroke-linejoin="round"/>']
    for i, r in enumerate(righe):
        s.append(f'<text x="{x0+18:.1f}" y="{y0+16+CORPO+i*RIGA:.1f}" font-family="{FONT}" font-size="{CORPO}" fill="{P["tratto"]}">{x(r)}</text>')
    return "".join(s), yb


def genera(spec):
    P = dict(PALETTE, **spec.get("palette", {}))
    err = []
    if contrasto(P["tratto"], P["carta"]) < 4.5:
        err.append(f"contrasto tratto/carta {contrasto(P['tratto'], P['carta']):.2f} < 4.5")
    if contrasto(P["tratto"], P["sfondo"]) < 4.5:
        err.append(f"contrasto tratto/sfondo {contrasto(P['tratto'], P['sfondo']):.2f} < 4.5")
    if contrasto("#ffffff", P["accento"]) < 4.5:
        err.append(f"contrasto bianco/accento {contrasto('#ffffff', P['accento']):.2f} < 4.5 (etichette)")
    riq = spec["riquadri"]
    if not 1 <= len(riq) <= 4:
        err.append("da 1 a 4 riquadri")
    if not spec.get("titolo") or not spec.get("descrizione"):
        err.append("titolo e descrizione obbligatori (accessibilità)")
    if err:
        raise SystemExit("ERRORE " + "; ".join(err))
    lr = spec.get("larghezza_riquadro", 760 if len(riq) == 1 else 400)
    H = spec.get("altezza", 360)
    W = lr * len(riq) + 16 * (len(riq) + 1)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="vt vd">',
           f'<title id="vt">{x(spec["titolo"])}</title><desc id="vd">{x(spec["descrizione"])}</desc>',
           '<style>@media (prefers-reduced-motion:no-preference){.galleggia{animation:gal 4s ease-in-out infinite}}'
           '@keyframes gal{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}</style>']
    for k, r in enumerate(riq):
        x0 = 16 + k * (lr + 16); base = H - 60 if r.get("didascalia") else H - 40
        out.append(f'<rect x="{x0}" y="8" width="{lr}" height="{H-16}" rx="16" fill="{P["sfondo"]}" stroke="{P["tratto"]}" stroke-width="3"/>')
        out.append(f'<path d="M{x0} {base} H{x0+lr}" stroke="{P["pavimento"]}" stroke-width="2"/>')
        pers = r.get("personaggi", [])
        if len(pers) > 3:
            raise SystemExit("ERRORE al massimo 3 personaggi per riquadro")
        teste = []
        for i, p in enumerate(pers):
            if p["tipo"] not in TIPI:
                raise SystemExit(f"ERRORE personaggio sconosciuto: {p['tipo']} (ammessi: {', '.join(TIPI)})")
            e = p.get("espressione", "neutro")
            if e not in ESPRESSIONI:
                raise SystemExit(f"ERRORE espressione sconosciuta: {e}")
            cx = x0 + p.get("x", (i + 1) * lr / (len(pers) + 1))
            g, testa = TIPI[p["tipo"]](cx, base, e, P, p.get("etichetta"))
            out.append(g); teste.append((cx, testa))
        fum = r.get("fumetti", [])
        if len(fum) > 2:
            raise SystemExit("ERRORE al massimo 2 fumetti per riquadro")
        blocchi = []
        for f in fum:
            righe = a_capo(f["testo"])
            parole = sum(len(t.split()) for t in righe)
            if parole > 25:
                raise SystemExit(f"ERRORE fumetto di {parole} parole (massimo 25): {' '.join(righe)[:40]}…")
            if not 0 <= f["di"] < len(teste):
                raise SystemExit(f"ERRORE il fumetto indica il personaggio {f['di']}, che non esiste")
            blocchi.append((righe, teste[f["di"]]))
        larghe = [max(len(r) for r in b[0]) * CORPO * 0.56 + 36 for b in blocchi]
        if len(blocchi) == 1:
            righe, (cx, testa) = blocchi[0]
            out.append(fumetto(cx, testa, righe, P, x0, x0 + lr, 22)[0])
        elif len(blocchi) == 2 and sum(larghe) + 30 <= lr:
            (r1, (c1, t1)), (r2, (c2, t2)) = blocchi
            out.append(fumetto(c1, t1, r1, P, x0, x0 + larghe[0] + 20, 22)[0])
            out.append(fumetto(c2, t2, r2, P, x0 + lr - larghe[1] - 20, x0 + lr, 22)[0])
        elif blocchi:
            (r1, (c1, t1)), (r2, (c2, t2)) = blocchi
            r1, r2 = a_capo(" ".join(r1), 20), a_capo(" ".join(r2), 20)
            g, fondo = fumetto(c1, t1, r1, P, x0, x0 + lr * 0.62, 22)
            out.append(g)
            g2, fondo2 = fumetto(c2, t2, r2, P, x0 + lr * 0.38, x0 + lr, fondo + 12)
            out.append(g2)
            if fondo > t1 - 10 or fondo2 > t2 - 10:
                print(f"AVVISO riquadro {k+1}: fumetti alti, possibile sovrapposizione con i personaggi; accorciare il testo", file=sys.stderr)
        if r.get("didascalia"):
            out.append(f'<text x="{x0+lr/2}" y="{H-24}" text-anchor="middle" font-family="{FONT}" font-size="16" font-style="italic" fill="{P["tratto"]}">{x(r["didascalia"])}</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    svg = genera(spec)
    open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(svg)
    print(f"scritto {sys.argv[2]} ({len(svg.encode('utf-8'))} byte)")
    if spec.get("lezione"):
        import os
        voce = {"lezione": spec["lezione"], "file": "contorno/" + os.path.basename(sys.argv[2]),
                "alt": spec["descrizione"], "credito": spec.get("credito", "Vignetta originale del corso, personaggi propri"),
                "licenza": spec.get("licenza", "propria"), "revisione": "[DA COMPILARE dopo la revisione umana]",
                "minima": spec.get("minima", 6)}
        print("voce per contorno.vignette:")
        print(json.dumps(voce, ensure_ascii=False, indent=2))
