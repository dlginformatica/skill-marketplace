#!/usr/bin/env python3
"""Pipeline parametrica per la ricerca di provvedimenti su giustizia-amministrativa.it.

Sottocomandi (eseguire nell'ordine, nella stessa cartella di lavoro, indicata con
--dir prima del sottocomando, per esempio: python ga.py --dir rassegna search ...):
  search    interroga il motore "Decisioni e pareri" e salva l'elenco dei risultati (list.json)
  fetch     scarica i testi integrali (PDF o XML/HTML) e ne estrae il testo (txt/NNNN.txt)
  classify  estrae epigrafe, oggetto, dispositivo, esito, date, sezione; classifica la rilevanza
            rispetto a un'entità (es. ANAC) e deduplica i ricorsi riuniti (rows.json)
  batches   prepara i lotti di estratti per la redazione degli abstract (batch/bNN.txt)
  build     assembla i deliverable (html, md, csv, xlsx, json) da rows.json + abstract

Esempio:
  python ga.py search --all ANAC --tipo Sentenza --anno 2026
  python ga.py fetch
  python ga.py classify --entity ANAC
  python ga.py batches --scope rilevanti --size 34
  (redazione abstract -> batch/aNN.json)
  python ga.py build --formats html,md,xlsx --title "Sentenze ANAC 2026"
"""
import argparse, glob, html as _html, io, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor

BASE = 'https://www.giustizia-amministrativa.it/web/guest/dcsnprr'
UA = 'Mozilla/5.0 (ricerca giurisprudenza amministrativa)'
HERE = os.path.dirname(os.path.abspath(__file__))

# Limiti per i testi scaricati (dal 1.0.0+gg.1 del catalogo).
MAX_BYTES = 50 * 1024 * 1024   # 50 MB per documento
MAX_PAGES = 2000               # pagine PDF lette per documento

_bopen = open


def open(file, mode='r', *args, **kw):  # noqa: A001 - UTF-8 esplicito anche su Windows
    if 'b' not in mode and not args and 'encoding' not in kw:
        kw['encoding'] = 'utf-8'
    return _bopen(file, mode, *args, **kw)

TIPI = {'': '', 'decreto': 'Decreto', 'ordinanza': 'Ordinanza', 'parere': 'Parere', 'sentenza': 'Sentenza',
        'adunanza plenaria': 'P', 'plenaria': 'P', 'adunanza generale': 'C'}
SEDI = ['Consiglio di Stato', 'C.G.A.R.S', 'Ancona', 'Aosta', 'Bari', 'Bologna', 'Bolzano', 'Brescia', 'Cagliari',
        'Campobasso', 'Catania', 'Catanzaro', 'Firenze', 'Genova', "L'Aquila", 'Latina', 'Lecce', 'Milano', 'Napoli',
        'Palermo', 'Parma', 'Perugia', 'Pescara', 'Potenza', 'Reggio Calabria', 'Roma', 'Salerno', 'Torino', 'Trento',
        'Trieste', 'Venezia']
# alias noti per la classificazione di rilevanza; per altre entità usare --entity-regex
ENTITY_ALIASES = {
    'anac': r"\bA\.?N\.?A\.?C\.?\b|Autorit[aà]\s+Nazionale\s+Anti[- ]?corruzione|Anticorruzione",
    'agcm': r"\bAGCM\b|Autorit[aà]\s+Garante\s+della\s+Concorrenza",
    'consip': r"\bCONSIP\b|Consip\s+S\.?p\.?A",
    'garante privacy': r"Garante\s+per\s+la\s+protezione\s+dei\s+dati|\bGPDP\b",
    'arera': r"\bARERA\b|Autorit[aà]\s+di\s+Regolazione\s+per\s+Energia",
    'agcom': r"\bAGCOM\b|Autorit[aà]\s+per\s+le\s+Garanzie\s+nelle\s+Comunicazioni",
}
REG = {'ROMA': 'Lazio, Roma', 'LATINA': 'Lazio, Latina', 'NAPOLI': 'Campania, Napoli', 'SALERNO': 'Campania, Salerno',
       'MILANO': 'Lombardia, Milano', 'BRESCIA': 'Lombardia, Brescia', 'TORINO': 'Piemonte', 'VENEZIA': 'Veneto',
       'BOLOGNA': 'Emilia-Romagna, Bologna', 'PARMA': 'Emilia-Romagna, Parma', 'FIRENZE': 'Toscana', 'GENOVA': 'Liguria',
       'ANCONA': 'Marche', 'PERUGIA': 'Umbria', "L'AQUILA": "Abruzzo, L'Aquila", 'PESCARA': 'Abruzzo, Pescara',
       'CAMPOBASSO': 'Molise', 'BARI': 'Puglia, Bari', 'LECCE': 'Puglia, Lecce', 'POTENZA': 'Basilicata',
       'CATANZARO': 'Calabria, Catanzaro', 'REGGIO CALABRIA': 'Calabria, Reggio Calabria', 'PALERMO': 'Sicilia, Palermo',
       'CATANIA': 'Sicilia, Catania', 'CAGLIARI': 'Sardegna', 'TRIESTE': 'Friuli Venezia Giulia', 'AOSTA': "Valle d'Aosta"}


def session():
    import requests
    s = requests.Session()
    s.headers['User-Agent'] = UA
    return s


# ----------------------------------------------------------------------------- search
def _parse_results(h):
    from bs4 import BeautifulSoup
    s = BeautifulSoup(h, 'html.parser')
    out = []
    for it in s.select('.ricerca--item__footer'):
        links = it.select('a[href*="visualizza"]')
        if not links:
            continue
        txt = it.get_text(' ', strip=True)
        m = re.search(r'([A-Z][A-Z ]+?)\s+sede di\s+(.+?),\s*sezione\s+(.+?),\s*numero provv\.:\s*(\d+)', txt)
        sn = it.select_one('.snippet')
        out.append(dict(url=links[0]['href'], tipo=(m.group(1).strip() if m else ''), sede=(m.group(2).strip() if m else ''),
                        sezione=(m.group(3).strip() if m else ''), numero=(m.group(4) if m else ''),
                        nrg=(re.search(r'Numero ricorso:\s*(\d+)', txt) or [None, None])[1],
                        ecli=(re.search(r'ECLI:\S+', txt) or [None])[0],
                        snippet=sn.get_text(' ', strip=True) if sn else ''))
    return out


def cmd_search(a):
    from bs4 import BeautifulSoup
    from urllib.parse import urlencode
    tipo = TIPI.get((a.tipo or '').lower(), a.tipo)
    sede = ''
    if a.sede:
        cand = [x for x in SEDI if x.lower() == a.sede.lower()]
        if not cand:
            sys.exit('Sede non riconosciuta. Valori ammessi: ' + ', '.join(SEDI))
        sede = cand[0]
    anni = [x.strip() for x in str(a.anno or '').split(',')] if a.anno else ['']
    allitems, totals = [], {}
    for anno in anni:
        S = session()
        r = S.get(BASE, timeout=60)
        soup = BeautifulSoup(r.text, 'html.parser')
        form = soup.find('form', id=re.compile('provvedimentiForm$'))
        if not form:
            sys.exit('Struttura della pagina cambiata: modulo di ricerca non trovato (vedi references/sito.md).')
        P = re.search(r'(_decisioni_pareri_web_DecisioniPareriWebPortlet_INSTANCE_[A-Za-z0-9]+_)', form['id']).group(1)
        pauth = re.search(r'p_auth=([A-Za-z0-9]+)', form['action']).group(1)
        params = {'p_p_id': P.strip('_'), 'p_p_lifecycle': '1', 'p_p_state': 'normal', 'p_p_mode': 'view',
                  P + 'javax.portlet.action': 'search', P + 'searchtextProvvedimenti': a.testo or '',
                  P + 'searchAllWords': a.all or '', P + 'searchAnyWords': a.any or '', P + 'searchNotWords': a.none or '',
                  P + 'searchPhrase': a.frase or '', P + 'pageSize': '60', P + 'TipoProvvedimentoItem': tipo,
                  P + 'sedeProvvedimenti': sede, P + 'changePage': 'true',
                  P + 'asSearchMode': 'nrg' if a.nrg_anno or a.nrg_numero else 'provv',
                  P + 'DataYearItem': anno, P + 'numeroProvvedimenti': a.numero or '',
                  P + 'DataNrgItem': a.nrg_anno or '', P + 'numeroNrg': a.nrg_numero or '',
                  P + 'cur': '1', P + 'delta': '60', 'p_auth': pauth}
        items = []
        for c in range(1, a.max_pages + 1):
            params[P + 'cur'] = str(c)
            h = S.get(BASE + '?' + urlencode(params), timeout=120).text
            if c == 1:
                m = re.search(r'Trovati\s+([\d\.]+)\s+risultat', re.sub(r'<[^>]+>', ' ', h))
                totals[anno or 'tutti'] = m.group(1) if m else ('0' if re.search(r'Nessun\w* risultat', h) else 'n.d.')
            p = _parse_results(h)
            if not p:
                break
            items += p
            if len(p) < 60:
                break
            time.sleep(a.pausa)
        for x in items:
            x['anno_ricerca'] = anno
        allitems += items
    seen, uniq = set(), []
    for x in allitems:
        if x['url'] not in seen:
            seen.add(x['url']); uniq.append(x)
    if a.limit:
        uniq = uniq[:a.limit]
    meta = dict(parametri={k: v for k, v in vars(a).items() if k not in ('func',)}, totali_motore=totals,
                risultati_raccolti=len(allitems), file_distinti=len(uniq),
                data_interrogazione=time.strftime('%Y-%m-%d %H:%M'))
    json.dump(uniq, open('list.json', 'w'), ensure_ascii=False, indent=1)
    json.dump(meta, open('meta.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))
    if len(uniq) >= 60 * a.max_pages:
        print('ATTENZIONE: raggiunto il limite di pagine; aumentare --max-pages o restringere la ricerca.')


# ----------------------------------------------------------------------------- fetch
def cmd_fetch(a):
    from pypdf import PdfReader
    from bs4 import BeautifulSoup
    items = json.load(open('list.json'))
    os.makedirs('txt', exist_ok=True)
    S = session()

    def get(i):
        fn = 'txt/%04d.txt' % i
        if os.path.exists(fn) and os.path.getsize(fn) > 300:
            return 'cached'
        err = ''
        for _ in range(3):
            try:
                r = S.get(items[i]['url'], timeout=90)
                if len(r.content) > MAX_BYTES:
                    return 'ERR documento oltre %d MB, non elaborato' % (MAX_BYTES // 1048576)
                if r.content[:4] == b'%PDF':
                    pages = PdfReader(io.BytesIO(r.content)).pages
                    if len(pages) > MAX_PAGES:
                        err = 'PDF di %d pagine: lette le prime %d' % (len(pages), MAX_PAGES)
                    t = '\n'.join((pages[k].extract_text() or '') for k in range(min(len(pages), MAX_PAGES)))
                else:
                    b = BeautifulSoup(r.content, 'xml')
                    t = b.get_text('\n')
                if len(t.strip()) < 200:
                    err = (err + '; ' if err else '') + 'testo vuoto (PDF scansionato?)'
                open(fn, 'w').write(t)
                return 'ok' if not err else err
            except Exception as e:
                err = str(e)
                time.sleep(2)
        return 'ERR ' + err

    with ThreadPoolExecutor(a.workers) as ex:
        res = list(ex.map(get, range(len(items))))
    bad = [(i, r) for i, r in enumerate(res) if r not in ('ok', 'cached')]
    print(f'scaricati {len(res)}, problemi {len(bad)}', bad[:10])


# ----------------------------------------------------------------------------- classify
END_EPI = re.compile(r"Visti? (?:il|i) ricors|Visto l['’]atto di appello|Visti gli atti di appello|Visto il ricorso in appello|\bFATTO\b|Visti tutti gli atti|Visto l['’]appello|Vista la richiesta di parere|Vista la relazione", re.I)
OBJ = re.compile(r"(per l['’]annullamento|per la riforma|per l['’]accertamento|per l['’]ottemperanza|per l['’]esecuzione|per la declaratoria|per la revocazione|per il risarcimento|avverso|Oggetto:)", re.I)


def norm(t):
    t = t.replace('\r', '')
    t = re.sub(r'N\. \d+/\d{4} REG\.RIC\.\s*', ' ', t)
    return re.sub(r'[ \t]+', ' ', t)


def epigrafe(t):
    m = END_EPI.search(t)
    return (t[:m.start()] if m else t[:5000])[:8000]


def oggetto(e):
    m = OBJ.search(e)
    if not m:
        return ''
    s = re.split(r"\bsul ricorso\b|Visti? ", e[m.start():])[0]
    return re.sub(r'\s+', ' ', s).strip()


def pqm(t):
    m = None
    for m in re.finditer(r'P\.\s?Q\.\s?M\.?', t):
        pass
    if not m:
        return ''
    s = re.split(r'Così deciso|Cosi deciso', t[m.end():m.end() + 1500])[0]
    return re.sub(r'\s+', ' ', s).strip()


def esito(p):
    p2 = p.lower(); out = []
    if re.search(r'accogli|accoglie', p2): out.append('accoglie')
    if re.search(r'respin|rigett', p2): out.append('respinge')
    if 'improcedibil' in p2 or 'cessata materia' in p2: out.append('improcedibile/cessata materia')
    if 'inammissibil' in p2: out.append('inammissibile')
    if 'irricevibil' in p2: out.append('irricevibile')
    if 'estinto' in p2 or 'estinzione' in p2: out.append('estinzione')
    if 'difetto di giurisdizione' in p2: out.append('difetto di giurisdizione')
    if 'incompeten' in p2: out.append('incompetenza')
    if ('in parte' in p2 or 'parzialmente' in p2) and 'accoglie' in out:
        out = ['accoglie in parte'] + [x for x in out if x != 'accoglie']
    return ', '.join(dict.fromkeys(out)) or 'da verificare'


def ruolo(e, ENT):
    segs = re.findall(r"(?:\bcontro\b|nei confronti d\w*|con l['’]intervento d\w*|proposto da)(.{0,900}?)(?=per l['’]annullamento|per la riforma|per l['’]accertamento|per l['’]ottemperanza|\bcontro\b|nei confronti|Visti? |$)", e, re.S | re.I)
    for s in segs:
        for m in ENT.finditer(s):
            after = s[m.end(): m.end() + 140].lower()
            before = s[max(0, m.start() - 30): m.start()].lower()
            if re.search(r"in persona|rappresentat|costituit|intimat|avvocatura|difes|domicili", after) or re.search(r"[;:]\s*$|contro\s*$", before) or m.start() < 15:
                return 'parte'
    for m in ENT.finditer(e):
        if re.search(r"in persona del|rappresentat[ao] e dif|non costituit|intimat|costituit[ao] in giudizio|avvocatura generale", e[m.end(): m.end() + 100].lower()):
            return 'parte'
    return 'epigrafe' if ENT.search(e) else 'motivazione'


def organo(sede, sez_lista, testo):
    s = (sede or '').strip().upper()
    m = re.search(r"\(\s*Sezione\s+([A-Za-zàèéìòù ]+?)\s*\)", testo[:4000])
    if m:
        sez = 'Sez. ' + ' '.join(w.lower() if w.lower() in ('bis', 'ter', 'quater', 'quinquies', 'stralcio') else w.capitalize() for w in m.group(1).split())
    else:
        sez = (sez_lista or '').strip().replace('SEZIONE', 'Sez.').strip()
    if s == 'CONSIGLIO DI STATO': org = 'Consiglio di Stato'
    elif s == 'C.G.A.R.S': org = 'C.G.A. Regione Siciliana'
    elif s in ('TRENTO', 'BOLZANO'): org = 'TRGA ' + s.title()
    else: org = 'TAR ' + REG.get(s, s.title())
    return org, sez


def dates(t):
    pub = re.search(r'Pubblicat[oa] il (\d{2}/\d{2}/\d{4})', t)
    if pub:
        p = pub.group(1)
    else:
        m = re.search(r'\d{2}/\d{2}/\d{4} \d{2}:\d{2}:\d{2}\s*(\d{2}/\d{2}/\d{4})', t[:1500])
        p = m.group(1) if m else ''
    dec = re.findall(r'(?:Così|Cosi) deciso in .{0,80}? (?:del giorno|giorno|nell[ae] (?:udienza|camera di consiglio|adunanza) del) (\d{1,2}\s+\w+\s+\d{4}|\d{1,2}/\d{1,2}/\d{4})', t)
    return p, (dec[-1] if dec else '')


def fmt_num(n):
    return f"{int(n[4:])}/{n[:4]}" if n and len(n) > 4 and n.isdigit() else (n or '')


def cmd_classify(a):
    items = json.load(open('list.json'))
    if a.entity_regex:
        rx = a.entity_regex
    elif a.entity:
        rx = ENTITY_ALIASES.get(a.entity.lower(), re.escape(a.entity))
    else:
        rx = None
    ENT = re.compile(rx, re.I) if rx else None
    rows = []
    for i, x in enumerate(items):
        fn = 'txt/%04d.txt' % i
        t = norm(open(fn).read()) if os.path.exists(fn) else ''
        e = epigrafe(t)
        org, sez = organo(x['sede'], x['sezione'], t)
        pub, dec = dates(t)
        p = pqm(t)
        r = dict(i=i, url=x['url'], fmt='PDF' if '.pdf' in x['url'].lower() else 'HTML', org=org, sez=sez,
                 tipo=x['tipo'].strip().capitalize(), num=fmt_num(x['numero']), nrg=fmt_num(x['nrg'] or ''),
                 ecli=x['ecli'] or '', pub=pub, dec=dec, oggetto=oggetto(e)[:1500], pqm=p[:1200], esito=esito(p),
                 snippet=re.sub(r'\s+', ' ', x.get('snippet', '')).strip(' .')[:300], testo_ok=len(t) > 300)
        if ENT:
            r['ruolo'] = ruolo(e, ENT)
            r['occorrenze'] = len(ENT.findall(t))
        else:
            r['ruolo'] = 'n.a.'
        rows.append(r)
    # dedup: stessa sentenza su più registri (ricorsi riuniti) -> una riga, NRG accorpati
    seen, out = {}, []
    for r in rows:
        k = (r['org'], r['num'], r['tipo'])
        if r['num'] and k in seen:
            if r['nrg'] and r['nrg'] not in seen[k]['nrg']:
                seen[k]['nrg'] += ', ' + r['nrg']
            continue
        seen[k] = r; out.append(r)

    def key(d):
        try:
            n, y = d['num'].split('/'); return (-int(y), -int(n))
        except Exception:
            return (0, 0)
    out.sort(key=key)
    json.dump(out, open('rows.json', 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(json.dumps(dict(sentenze_distinte=len(out), doppioni_eliminati=len(rows) - len(out),
                          ruolo=Counter(r['ruolo'] for r in out), organi=Counter(r['org'] for r in out).most_common(6),
                          testi_mancanti=sum(1 for r in out if not r['testo_ok'])), ensure_ascii=False))


# ----------------------------------------------------------------------------- batches
def select(rows, scope):
    if scope == 'tutte': return rows
    if scope == 'parte': return [r for r in rows if r['ruolo'] == 'parte']
    if scope == 'rilevanti': return [r for r in rows if r['ruolo'] in ('parte', 'epigrafe', 'n.a.')]
    sys.exit('scope non valido: tutte | rilevanti | parte')


def cmd_batches(a):
    rows = select(json.load(open('rows.json')), a.scope)
    os.makedirs('batch', exist_ok=True)
    for f in glob.glob('batch/b*.txt'):
        os.remove(f)
    n = 0
    for b in range(0, len(rows), a.size):
        chunk = rows[b:b + a.size]; out = []
        for r in chunk:
            t = norm(open('txt/%04d.txt' % r['i']).read())
            m = None
            for m in re.finditer(r'P\.\s?Q\.\s?M\.?', t):
                pass
            end = m.start() if m else len(t)
            body = re.sub(r'\s+', ' ', t[max(0, end - a.chars):end])
            out.append(f"### ID {r['i']} | {r['tipo']} {r['org']} {r['sez']} n. {r['num']} | ruolo entità: {r['ruolo']}\n"
                       f"OGGETTO (epigrafe): {r['oggetto'][:1300]}\nESTRATTO MOTIVAZIONE (parte finale):\n{body}\n"
                       f"DISPOSITIVO: {r['pqm'][:900]}\n")
        open('batch/b%02d.txt' % n, 'w').write('\n'.join(out)); n += 1
    print(f'{len(rows)} provvedimenti in {n} lotti: batch/b00.txt ... batch/b{n-1:02d}.txt')
    print('Per ogni lotto scrivere batch/aNN.json nel formato {"<ID>": {"materia": "...", "abstract": "..."}} '
          '(istruzioni in references/abstract.md).')


# ----------------------------------------------------------------------------- build
CLEAN = [(r"\bscheda\b", 'sentenza'), (r"\bestratto\b", 'testo esaminato')]

LABEL = {'parte': '{E} parte del giudizio', 'epigrafe': 'Atto o attività di {E} in epigrafe ({E} non parte)',
         'motivazione': 'Menzione nella motivazione', 'n.a.': ''}


def cmd_build(a):
    rows = json.load(open('rows.json'))
    meta = json.load(open('meta.json')) if os.path.exists('meta.json') else {}
    E = a.entity or ''
    abst = {}
    for f in sorted(glob.glob('batch/a*.json')):
        abst.update({str(k): v for k, v in json.load(open(f)).items()})
    for r in rows:
        v = abst.get(str(r['i']), {})
        ab = v.get('abstract', '')
        for rx, rep in CLEAN:
            ab = re.sub(rx, rep, ab)
        r['abstract'] = ab; r['materia'] = v.get('materia', '')
        r['ruolo_label'] = LABEL.get(r['ruolo'], r['ruolo']).format(E=E or 'entità')
    main = select(rows, a.scope)
    mk = {r['i'] for r in main}
    rest = [r for r in rows if r['i'] not in mk] if a.appendice else []
    fmts = [x.strip().lower() for x in a.formats.split(',') if x.strip()]
    title = a.title or 'Ricerca giustizia amministrativa'
    os.makedirs('out', exist_ok=True)
    slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')[:60] or 'ricerca'
    p = meta.get('parametri', {})
    crit = '; '.join(f"{k}: {v}" for k, v in [('tutte le parole', p.get('all')), ('almeno una', p.get('any')),
                                                 ('escluse', p.get('none')), ('frase', p.get('frase')), ('testo', p.get('testo')),
                                                 ('tipo', p.get('tipo')), ('sede', p.get('sede') or 'tutte'),
                                                 ('anno', p.get('anno'))] if v)
    nota = (f"Fonte: motore «Decisioni e pareri» di giustizia-amministrativa.it ({crit}); interrogazione del "
            f"{meta.get('data_interrogazione', 'n.d.')}. Risultati del motore: {', '.join(f'{k}: {v}' for k, v in meta.get('totali_motore', {}).items()) or 'n.d.'}; "
            f"file distinti {meta.get('file_distinti', 'n.d.')}; provvedimenti distinti dopo deduplicazione {len(rows)}.")
    done = []
    if 'json' in fmts:
        fn = f'out/{slug}.json'; json.dump({'meta': meta, 'principali': main, 'appendice': rest}, open(fn, 'w'), ensure_ascii=False, indent=1); done.append(fn)
    cols = ['org', 'sez', 'tipo', 'num', 'nrg', 'pub', 'dec', 'ecli', 'ruolo_label', 'materia', 'esito', 'abstract', 'fmt', 'url']
    head = ['Organo', 'Sezione', 'Tipo', 'Numero', 'R.G.', 'Pubblicazione', 'Decisione', 'ECLI', 'Ruolo entità', 'Materia', 'Esito', 'Abstract', 'Formato', 'Link']
    if 'csv' in fmts:
        import csv
        fn = f'out/{slug}.csv'
        with open(fn, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f, delimiter=';'); w.writerow(head + ['Sezione elenco'])
            for r in main: w.writerow([r.get(c, '') for c in cols] + ['principale'])
            for r in rest: w.writerow([r.get(c, '') for c in cols[:-4]] + ['', r['esito'], r['snippet'], r['fmt'], r['url'], 'appendice'])
        done.append(fn)
    if 'xlsx' in fmts:
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        wb = Workbook(); ws = wb.active; ws.title = 'Principali'
        def sheet(ws, data, snippet=False):
            hh = head if not snippet else head[:-3] + ['Contesto citazione', 'Formato', 'Link']
            ws.append(hh)
            for c in ws[1]:
                c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1D5C63')
            for r in data:
                vals = [r.get(c, '') for c in cols]
                if snippet: vals = vals[:-3] + [r['snippet'], r['fmt'], r['url']]
                ws.append(vals)
                ws.cell(ws.max_row, len(hh)).hyperlink = r['url']
            widths = [24, 16, 10, 12, 16, 13, 16, 30, 26, 28, 18, 90, 8, 40]
            for k, wdt in enumerate(widths[:len(hh)]):
                ws.column_dimensions[chr(65 + k)].width = wdt
            for row in ws.iter_rows(min_row=2):
                for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
            ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
        sheet(ws, main)
        if rest: sheet(wb.create_sheet('Appendice'), rest, snippet=True)
        wn = wb.create_sheet('Metodo'); wn.append(['Nota']); wn.append([nota]); wn.column_dimensions['A'].width = 140
        fn = f'out/{slug}.xlsx'; wb.save(fn); done.append(fn)
    if 'md' in fmts:
        L = [f'# {title}\n', f"Data: {time.strftime('%d/%m/%Y')} — Classificazione: PUBBLICO (fonti pubbliche)\n", nota + '\n',
             'Gli abstract sono redatti su oggetto, parte finale della motivazione e dispositivo: verificarli sul testo ufficiale prima di ogni uso esterno.\n',
             f'## Parte I — Provvedimenti principali ({len(main)})\n']
        for k, d in enumerate(main, 1):
            L.append(f"### {k}. {d['org']}, {d['sez']}, {d['tipo'].lower()} n. {d['num']}\n")
            meta_l = [f"R.G. {d['nrg']}" if d['nrg'] else '', f"pubblicata il {d['pub']}" if d['pub'] else '', f"decisa il {d['dec']}" if d['dec'] else '', d['ecli']]
            L.append('- ' + ' · '.join(x for x in meta_l if x))
            if d['ruolo_label']: L.append(f"- Ruolo: {d['ruolo_label']}")
            if d['materia']: L.append(f"- Materia: {d['materia']}")
            L.append(f"- Esito (dal dispositivo): {d['esito']}")
            L.append(f"- Testo ufficiale ({d['fmt']}): {d['url']}\n")
            L.append((d['abstract'] or '[Abstract non redatto]') + '\n')
        if rest:
            L.append(f'## Parte II — Appendice ({len(rest)})\n')
            L.append('| N. | Organo | Provvedimento | Contesto | Testo |\n|---|---|---|---|---|')
            for k, d in enumerate(rest, 1):
                L.append(f"| {k} | {d['org']} {d['sez']} | n. {d['num']} | …{d['snippet'].replace('|', '/')}… | [{d['fmt']}]({d['url']}) |")
        L.append('\nSources:\n- [Giustizia amministrativa — Decisioni e pareri](https://www.giustizia-amministrativa.it/web/guest/dcsnprr)')
        fn = f'out/{slug}.md'; open(fn, 'w', newline='\r\n').write('\n'.join(L) + '\n'); done.append(fn)
    if 'html' in fmts:
        tpl = open(os.path.join(HERE, '..', 'assets', 'page.tpl.html')).read()
        def slim(r, men=False):
            d = {k: r.get(k, '') for k in ('org', 'sez', 'tipo', 'num', 'nrg', 'pub', 'dec', 'ecli', 'url', 'fmt', 'esito', 'materia', 'abstract', 'ruolo', 'ruolo_label', 'snippet')}
            return d
        data = json.dumps({'rel': [slim(r) for r in main], 'men': [slim(r) for r in rest]}, ensure_ascii=False).replace('</', '<\\/')
        page = (tpl.replace('__TITLE__', _html.escape(title)).replace('__LEDE__', _html.escape(a.lede or nota))
                   .replace('__EYEBROW__', _html.escape(a.eyebrow or 'Giustizia amministrativa')).replace('__NOTA__', _html.escape(nota))
                   .replace('__ENTITY__', _html.escape(E or 'entità')).replace('__DATA__', data))
        fn = f'out/{slug}.html'; open(fn, 'w').write(page); done.append(fn)
    print('creati:', ', '.join(done))
    print(f'principali {len(main)}, appendice {len(rest)}, abstract presenti {sum(1 for r in main if r["abstract"])}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--dir', default='.', help='cartella di lavoro della rassegna (creata se manca); tutti i file vi sono letti e scritti')
    sp = ap.add_subparsers(required=True)
    s = sp.add_parser('search', help='interroga il motore')
    s.add_argument('--all', help='che contenga tutte le parole'); s.add_argument('--any', help='almeno una delle parole')
    s.add_argument('--none', help='che non contenga le parole'); s.add_argument('--frase', help='frase esatta')
    s.add_argument('--testo', help='ricerca libera (campo base)')
    s.add_argument('--tipo', default='', help='Sentenza | Ordinanza | Decreto | Parere | Adunanza Plenaria | Adunanza Generale | vuoto=tutti')
    s.add_argument('--sede', default='', help='es. "Consiglio di Stato", Roma, Milano; vuoto=tutte')
    s.add_argument('--anno', default='', help='anno del provvedimento; più anni separati da virgola')
    s.add_argument('--numero', default='', help='numero provvedimento (con --anno)')
    s.add_argument('--nrg-anno', default='', help='anno del ricorso (ricerca per R.G.)'); s.add_argument('--nrg-numero', default='')
    s.add_argument('--max-pages', type=int, default=40, help='pagine da 60 risultati (default 40 = 2400)')
    s.add_argument('--limit', type=int, default=0, help='tronca ai primi N risultati (prove)')
    s.add_argument('--pausa', type=float, default=0.5); s.set_defaults(func=cmd_search)
    f = sp.add_parser('fetch', help='scarica i testi'); f.add_argument('--workers', type=int, default=6); f.set_defaults(func=cmd_fetch)
    c = sp.add_parser('classify', help='estrae e classifica'); c.add_argument('--entity', default='', help='es. ANAC, AGCM, Consip')
    c.add_argument('--entity-regex', default='', help='regex personalizzata per l\'entità'); c.set_defaults(func=cmd_classify)
    b = sp.add_parser('batches', help='lotti per gli abstract'); b.add_argument('--scope', default='rilevanti')
    b.add_argument('--size', type=int, default=34); b.add_argument('--chars', type=int, default=7000); b.set_defaults(func=cmd_batches)
    d = sp.add_parser('build', help='deliverable'); d.add_argument('--formats', default='html,md')
    d.add_argument('--scope', default='rilevanti', help='tutte | rilevanti | parte'); d.add_argument('--appendice', action=argparse.BooleanOptionalAction, default=True)
    d.add_argument('--entity', default=''); d.add_argument('--title', default=''); d.add_argument('--lede', default='')
    d.add_argument('--eyebrow', default=''); d.set_defaults(func=cmd_build)
    a = ap.parse_args()
    os.makedirs(a.dir, exist_ok=True)
    os.chdir(a.dir)
    print('cartella di lavoro:', os.getcwd())
    a.func(a)


if __name__ == '__main__':
    main()
