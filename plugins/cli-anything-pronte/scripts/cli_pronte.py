#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Trova, verifica, installa ed esegue i programmi CLI-Anything raccolti nella skill cli-anything-pronte.

Uso:
  python cli_pronte.py elenco [--area AREA]
  python cli_pronte.py cerca PAROLE...
  python cli_pronte.py info ID
  python cli_pronte.py verifica ID [ID ...] | --installati
  python cli_pronte.py installa ID [ID ...] [--archivio FILE] [--rifai] [--versioni-libere] [--accetto-rischio]
  python cli_pronte.py esegui ID [--confermato] -- ARGOMENTI...
  python cli_pronte.py pulisci

Solo libreria standard, Python 3.10 o successivo. Scrive soltanto in ~/.cli-anything/pronte
(o nella cartella indicata da CLI_PRONTE_HOME). Il codice viene dal commit fissato in dati/programmi.json:
prima dell'installazione l'impronta di ogni file è confrontata con quella registrata.

Codici d'uscita: 0 riuscito; 1 errore; 2 uso errato; 3 serve la conferma dell'utente; 4 impronta diversa.
Con «esegui» il codice d'uscita è quello del programma.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, unicodedata, urllib.request, zipfile

QUI = os.path.dirname(os.path.abspath(__file__))
DATI = os.path.join(QUI, '..', 'dati')
CASA = os.path.abspath(os.path.expanduser(os.environ.get('CLI_PRONTE_HOME') or '~/.cli-anything/pronte'))
WINDOWS = os.name == 'nt'
VERBI = set('delete remove rm clear purge kill reset flush prune uninstall revoke stop restart shutdown send publish unpublish resend deploy transfer invite cancel abandon install restore overwrite trash empty schedule unschedule pause unblock inject disable'.split())


def esci(codice, testo):
    print(testo, file=sys.stderr)
    raise SystemExit(codice)


def carica():
    with open(os.path.join(DATI, 'programmi.json'), encoding='utf-8') as f:
        return json.load(f)


D = carica()
P = {p['id']: p for p in D['programmi']}
ALIAS = {**{p['comando']: p['id'] for p in D['programmi']}, **{p['comando'].replace('cli-anything-', ''): p['id'] for p in D['programmi']},
         **{p['cartella'].lower(): p['id'] for p in D['programmi']}}


def trova(nome):
    n = nome.strip().lower()
    n = n if n in P else ALIAS.get(n, n)
    if n not in P:
        vicini = [p['id'] for p in cerca([nome])][:5]
        esci(2, f'Programma sconosciuto: {nome}.' + (f" Forse: {', '.join(vicini)}." if vicini else " Vedi «elenco»."))
    return P[n]


def piano(t):
    return ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if unicodedata.category(c) != 'Mn')


def cerca(parole):
    """Ordina i programmi per numero di parole trovate; una parola vale anche per radice (prime 5 lettere)."""
    ris = []
    for p in D['programmi']:
        forte = piano(f"{p['id']} {p['nome']} {p['comando']}"); scopo, area = piano(p['scopo']), piano(D['aree'][p['area']])
        punti = 0
        for w in piano(' '.join(parole)).split():
            if len(w) < 3:
                continue
            radice = re.compile(r'\b' + re.escape(w[:5] if len(w) > 5 else w))
            punti += 3 * (w in forte) + 2 * bool(radice.search(scopo)) + bool(radice.search(area))
        if punti:
            ris.append((punti, p))
    return [p for _, p in sorted(ris, key=lambda x: -x[0])]


def riga(p):
    segno = {'pronto': ' ', 'conferma': '?', 'difettoso': 'x'}[p['stato']]
    inst = 'installato' if installato(p) else ''
    return f"{segno} {p['id']:<20} {p['nome']:<20} {p['scopo']}" + (f" [{p['piattaforme']}]" if p['piattaforme'] != 'tutte' else '') + (f' ({inst})' if inst else '')


def cartella(p):
    return os.path.join(CASA, p['id'])


def eseguibile(p):
    v = os.path.join(cartella(p), 'ambiente')
    return os.path.join(v, 'Scripts', p['comando'] + '.exe') if WINDOWS else os.path.join(v, 'bin', p['comando'])


def python_ambiente(p):
    v = os.path.join(cartella(p), 'ambiente')
    return os.path.join(v, 'Scripts', 'python.exe') if WINDOWS else os.path.join(v, 'bin', 'python')


def installato(p):
    try:
        with open(os.path.join(cartella(p), 'stato.json'), encoding='utf-8') as f:
            s = json.load(f)
    except (OSError, ValueError):
        return False
    return s.get('impronta') == p['impronta'] and os.path.exists(eseguibile(p))


def scarica():
    """Scarica una sola volta l'archivio del commit fissato; il controllo vero è l'impronta per programma."""
    os.makedirs(CASA, exist_ok=True)
    dest = os.path.join(CASA, f"origine-{D['commit'][:12]}.zip")
    if os.path.exists(dest):
        if zipfile.is_zipfile(dest):
            return dest
        os.remove(dest)
    print(f"Scarico {D['archivio']} (circa {D['archivio_byte'] / 1e6:.0f} MB, una sola volta)…", file=sys.stderr)
    tmp = dest + '.parte'
    try:
        with urllib.request.urlopen(D['archivio'], timeout=60) as r, open(tmp, 'wb') as f:
            shutil.copyfileobj(r, f, 1 << 20)
    except OSError as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        esci(1, f"Scarico non riuscito: {e}. Se la rete è chiusa, scarica l'archivio altrove e ripeti con --archivio FILE.")
    os.replace(tmp, dest)
    return dest


def leggi_sorgente(p, archivio):
    """Legge i file del programma dall'archivio e li restituisce solo se l'impronta coincide."""
    try:
        z = zipfile.ZipFile(archivio)
    except (OSError, zipfile.BadZipFile) as e:
        esci(1, f'Archivio non leggibile: {e}.')
    with z:
        nomi = [i.filename for i in z.infolist() if not i.is_dir()]
        radice = nomi[0].split('/')[0] if nomi else ''
        pre = f"{radice}/{p['cartella']}/agent-harness/"
        file, h = [], hashlib.sha256()
        for n in sorted(x for x in nomi if x.startswith(pre)):
            b = z.read(n); rel = n[len(pre):]
            h.update(rel.encode() + b'\0' + hashlib.sha256(b).digest()); file.append((rel, b))
    if h.hexdigest() != p['impronta']:
        esci(4, f"Impronta diversa per {p['id']}: attesa {p['impronta'][:16]}…, trovata {h.hexdigest()[:16]}… ({len(file)} file). Non installo nulla.")
    return file


def scrivi_sorgente(file, dest):
    base = os.path.realpath(dest)
    for rel, b in file:
        q = os.path.realpath(os.path.join(base, *rel.split('/')))
        if os.path.commonpath([base, q]) != base:
            esci(4, f'Percorso non ammesso nell\'archivio: {rel}')
        os.makedirs(os.path.dirname(q), exist_ok=True)
        with open(q, 'wb') as f:
            f.write(b)


def ver(t):
    return tuple(int(x) for x in t.split('.')[:2])


def interprete(p):
    """Un Python nell'intervallo ammesso: quello in uso, altrimenti uno installato."""
    lo, hi = ver(p['python_min']), ver(p['python_max']) if p['python_max'] else (3, 99)
    if lo <= sys.version_info[:2] <= hi:
        return [sys.executable]
    for m in range(min(hi[1], 14), lo[1] - 1, -1):
        for c in ([['py', f'-3.{m}']] if WINDOWS else []) + [[f'python3.{m}']]:
            if shutil.which(c[0]) and subprocess.run(c + ['-c', ''], capture_output=True).returncode == 0:
                return c
    return None


def lancia(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', **k)
    return r.returncode, (r.stdout + r.stderr).strip()


def togli(d):
    """Cancella solo cartelle create da questo script, dentro CASA."""
    d = os.path.realpath(d); base = os.path.realpath(CASA)
    if os.path.commonpath([d, base]) != base or d == base:
        esci(1, f'Rifiuto di cancellare fuori da {base}: {d}')
    if os.path.isdir(d):
        shutil.rmtree(d)


def installa(p, a):
    if p['stato'] == 'difettoso':
        esci(1, f"{p['id']} non è utilizzabile: {p['avvertenze'][0]}.")
    if p['stato'] == 'conferma' and not a.accetto_rischio:
        esci(3, f"{p['id']}: {'; '.join(p['avvertenze'])}. Chiedi la conferma all'utente, poi ripeti con --accetto-rischio.")
    if installato(p) and not a.rifai:
        print(f"{p['id']}: già installato ({eseguibile(p)})")
        return
    py = interprete(p); uv = shutil.which('uv')
    if not py and not uv:
        esci(1, f"{p['id']} richiede Python da {p['python_min']}" + (f" a {p['python_max']}" if p['python_max'] else '') + ': installane uno e ripeti.')
    # prima il controllo, poi la sostituzione: un archivio alterato non tocca l'installazione esistente
    file = leggi_sorgente(p, a.archivio or scarica())
    dest = cartella(p); togli(dest)
    sorg = os.path.join(dest, 'sorgente'); amb = os.path.join(dest, 'ambiente')
    os.makedirs(sorg)
    scrivi_sorgente(file, sorg)
    # ensurepip manca in alcune distribuzioni Linux: in quel caso si usa uv, se presente
    con_uv = False
    cod, out = lancia(py + ['-m', 'venv', amb]) if py else (1, '')
    if cod:
        if not uv:
            togli(dest)
            esci(1, f'Creazione dell\'ambiente virtuale non riuscita: {out[-400:]}\nSu Debian o Ubuntu serve il pacchetto python3-venv.')
        if os.path.isdir(amb):
            togli(amb)
        cod, out = lancia([uv, 'venv', '--quiet', '--python', p['python_max'] or f'>={p["python_min"]}', amb])
        if cod:
            togli(dest); esci(1, f'Creazione dell\'ambiente virtuale non riuscita: {out[-400:]}')
        con_uv = True
    cmd = [uv, 'pip', 'install', '--quiet', '--python', python_ambiente(p)] if con_uv else \
          [python_ambiente(p), '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check']
    if not a.versioni_libere:
        with open(os.path.join(DATI, 'vincoli.json'), encoding='utf-8') as f:
            v = json.load(f)['vincoli'][p['id']]
        fv = os.path.join(dest, 'vincoli.txt')
        with open(fv, 'w', encoding='utf-8') as f:
            f.write('\n'.join(v) + '\n')
        cmd += ['--constraint', fv]
    cod, out = lancia(cmd + [sorg + (f"[{','.join(p['extra'])}]" if p['extra'] else ''), *p['aggiunte']])
    if cod:
        togli(dest)
        esci(1, f"Installazione di {p['id']} non riuscita:\n{out[-1500:]}" + ('' if a.versioni_libere else '\nSe manca una versione adatta al tuo Python, riprova con --versioni-libere.'))
    if not os.path.exists(eseguibile(p)):
        togli(dest)
        esci(1, f"Installazione di {p['id']} incompleta: manca il comando {p['comando']}.")
    with open(os.path.join(dest, 'stato.json'), 'w', encoding='utf-8') as f:
        json.dump({'id': p['id'], 'commit': D['commit'], 'impronta': p['impronta'], 'versioni_libere': a.versioni_libere}, f)
    print(f"{p['id']}: installato, {len(file)} file verificati. Serve inoltre: {p['requisito']}.")


def chiede_conferma(p, arg):
    """Riconosce i comandi che cancellano, inviano o cambiano dati reali. Prudente: può chiedere anche se non serve."""
    parole = [x for x in arg if re.fullmatch(r'[a-z][a-z0-9_-]*', x)]
    if not parole or '--help' in arg:
        return None
    for c in p['conferma']:
        if c == '*':
            return ' '.join(arg)
        resto = iter(parole)
        if all(w in resto for w in c.split()):
            return c
    if p['reale']:
        for w in parole:
            if VERBI & set(re.split('[-_]', w)) and not re.match('(list|get)-', w):
                return w
    return None


def esegui(p, arg, confermato):
    if not installato(p):
        esci(1, f"{p['id']} non è installato: esegui prima «installa {p['id']}».")
    c = chiede_conferma(p, arg)
    if c and not confermato:
        esci(3, f"«{c}» può cancellare, inviare o cambiare dati reali in {p['nome']}. Descrivi all'utente l'effetto, ottieni la conferma, poi ripeti con --confermato.")
    # UTF-8 anche sulla console di Windows: i programmi stampano caratteri di cornice
    return subprocess.run([eseguibile(p), *arg], env={**os.environ, 'PYTHONUTF8': '1', 'PYTHONIOENCODING': 'utf-8'}).returncode


def verifica(p):
    if not installato(p):
        return f"{p['id']}: non installato", False
    try:
        cod, out = lancia([eseguibile(p), '--help'], stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as e:
        return f"{p['id']}: non parte ({e})", False
    return f"{p['id']}: " + ('parte regolarmente' if cod == 0 else f'errore all\'avvio: {out[-300:]}') + f". Requisito da controllare a parte: {p['requisito']}", cod == 0


def principale(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8', errors='replace')
    resto = []
    if argv[:1] == ['esegui'] and '--' in argv:
        i = argv.index('--'); argv, resto = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description='Programmi CLI-Anything pronti all\'uso', formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest='azione', required=True)
    x = sub.add_parser('elenco'); x.add_argument('--area', choices=list(D['aree']))
    x = sub.add_parser('cerca'); x.add_argument('parole', nargs='+')
    x = sub.add_parser('info'); x.add_argument('id')
    x = sub.add_parser('verifica'); x.add_argument('id', nargs='*'); x.add_argument('--installati', action='store_true')
    x = sub.add_parser('installa'); x.add_argument('id', nargs='+'); x.add_argument('--archivio'); x.add_argument('--rifai', action='store_true')
    x.add_argument('--versioni-libere', action='store_true'); x.add_argument('--accetto-rischio', action='store_true')
    x = sub.add_parser('esegui'); x.add_argument('id'); x.add_argument('--confermato', action='store_true')
    sub.add_parser('pulisci')
    a = ap.parse_args(argv)
    if a.azione == 'elenco':
        for k, t in D['aree'].items():
            if a.area in (None, k):
                print(f'\n{t} [{k}]')
                for p in D['programmi']:
                    if p['area'] == k:
                        print(riga(p))
        print('\nSegni: ? chiede conferma per installare, x non utilizzabile')
    elif a.azione == 'cerca':
        r = cerca(a.parole)
        print('\n'.join(riga(p) for p in r[:12]) if r else 'Nessun programma trovato: vedi «elenco».')
        return 0 if r else 1
    elif a.azione == 'info':
        p = trova(a.id)
        print(json.dumps({**p, 'installato': installato(p), 'percorso': eseguibile(p), 'scheda': f"references/programmi/{p['id']}.md"}, ensure_ascii=False, indent=1))
    elif a.azione == 'verifica':
        ids = [trova(i) for i in a.id] or ([p for p in D['programmi'] if installato(p)] if a.installati else [])
        if not ids:
            esci(2, 'Nessun programma da verificare: indica un ID o usa --installati dopo un\'installazione.')
        esiti = [verifica(p) for p in ids]
        print('\n'.join(t for t, _ in esiti))
        return 0 if all(ok for _, ok in esiti) else 1
    elif a.azione == 'installa':
        for p in [trova(i) for i in a.id]:
            installa(p, a)
    elif a.azione == 'esegui':
        return esegui(trova(a.id), resto, a.confermato)
    elif a.azione == 'pulisci':
        f = os.path.join(CASA, f"origine-{D['commit'][:12]}.zip")
        if os.path.exists(f):
            os.remove(f); print(f'Rimosso {f}. I programmi installati restano.')
        else:
            print('Nessun archivio da rimuovere.')
    return 0


if __name__ == '__main__':
    raise SystemExit(principale(sys.argv[1:]))
