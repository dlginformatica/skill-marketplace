#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Prepara una chiavetta con Claude Code e, sul computer, un OmniRoute protetto. Skill omniroute-usb-pronta.

Uso:
  python chiavetta.py crea --cartella DIR [--sistemi win32-x64,linux-x64] [--uso USO] [--indirizzo URL] [--modello NOME] [--contesto N]
  python chiavetta.py configura --cartella DIR [--uso USO] [--indirizzo URL] [--modello NOME] [--contesto N]
  python chiavetta.py verifica --cartella DIR
  python chiavetta.py pulisci --cartella DIR [--confermato]
  python chiavetta.py omniroute prepara [--con-node] | avvia [--porta N] | ferma
  python chiavetta.py omniroute controlla [--indirizzo URL]

USO: omniroute (predefinito), altro (altro servizio in formato Anthropic), anthropic (chiave API), account (accesso claude.ai).
CONTESTO: token di conversazione che il modello scelto accetta (predefinito 128000), solo con omniroute e altro.
Solo libreria standard, Python 3.10 o successivo. OmniRoute sta in ~/.omniroute-usb-pronta (o in OMNIROUTE_USB_HOME).
Claude Code si scarica da downloads.claude.ai e si confronta con le impronte di dati/claude-code.json; OmniRoute si installa
da npm nelle versioni di dati/package-lock.json. Lo script non chiede, non riceve e non mostra chiavi o password.

Codici d'uscita: 0 riuscito; 1 errore o verifica non superata; 2 uso errato; 3 serve la conferma dell'utente.
"""
import argparse, hashlib, json, os, platform, re, secrets, shutil, signal, socket, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
DATI, MODELLI = os.path.join(QUI, '..', 'dati'), os.path.join(QUI, '..', 'assets', 'chiavetta')
CASA = os.path.abspath(os.path.expanduser(os.environ.get('OMNIROUTE_USB_HOME') or '~/.omniroute-usb-pronta'))
PROG, ISTANZA, NODO = (os.path.join(CASA, x) for x in ('programma', 'dati', 'node'))
STATO, REGISTRO, PASSWORD = (os.path.join(CASA, x) for x in ('stato.json', 'server.log', 'password-iniziale.txt'))
PACCHETTO = os.path.join(PROG, 'node_modules', 'omniroute')
WINDOWS, NODE_NPM = os.name == 'nt', '24.24.0'
SEGNO = 'omniroute-usb-pronta.json'
USI = ('omniroute', 'altro', 'anthropic', 'account')
LANCIATORI = ('AVVIA.bat', 'avvia.ps1', 'avvia.sh')


def leggi_json(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


CLAUDE = leggi_json(os.path.join(DATI, 'claude-code.json'))
OMNI = leggi_json(os.path.join(DATI, 'package.json'))['dependencies']['omniroute']


def esci(codice, testo):
    print(testo, file=sys.stderr)
    raise SystemExit(codice)


def stampa(d):
    print(json.dumps(d, ensure_ascii=False, indent=1))


# --- chiavetta ---------------------------------------------------------------

def sistema_qui():
    s = {'Windows': 'win32', 'Linux': 'linux', 'Darwin': 'darwin'}.get(platform.system())
    a = {'x86_64': 'x64', 'amd64': 'x64', 'arm64': 'arm64', 'aarch64': 'arm64'}.get(platform.machine().lower())
    musl = s == 'linux' and os.path.isdir('/lib') and any(x.startswith('ld-musl-') for x in os.listdir('/lib'))
    return f'{s}-{a}' + ('-musl' if musl else '')


def impronta(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def controlla_valori(uso, indirizzo, modello):
    """Restituisce (indirizzo, modello) normalizzati, oppure termina. I valori finiscono in un file letto dai lanciatori."""
    if uso in ('account', 'anthropic'):
        if indirizzo:
            esci(2, f'Con --uso {uso} non si indica un indirizzo.')
    else:
        indirizzo = (indirizzo or ('http://127.0.0.1:20128' if uso == 'omniroute' else '')).rstrip('/')
        indirizzo = re.sub(r'/v1$', '', indirizzo)
        if not re.fullmatch(r'https?://[A-Za-z0-9.\-\[\]:]+(/[A-Za-z0-9._~/\-]*)?', indirizzo):
            esci(2, 'Indirizzo mancante o non valido: serve la forma http(s)://nome[:porta][/percorso], senza /v1 finale.')
        u = urllib.parse.urlsplit(indirizzo)
        if u.scheme == 'http' and u.hostname not in ('127.0.0.1', 'localhost', '::1'):
            esci(2, 'Con http la chiave viaggerebbe in chiaro nella rete: usa https, oppure un servizio su questo computer.')
        modello = modello or ('auto/best-coding' if uso == 'omniroute' else '')
        if not modello:
            esci(2, 'Con --uso altro serve anche --modello.')
    if modello and not re.fullmatch(r'[A-Za-z0-9._:/@+\-\[\]]{1,200}', modello):
        esci(2, 'Nome del modello non valido.')
    return indirizzo or '', modello or ''


def leggi_conf(d):
    c = {}
    with open(os.path.join(d, 'dati', 'avvio.conf'), encoding='utf-8') as f:
        for r in f:
            if '=' in r and not r.startswith('#'):
                k, _, v = r.strip().partition('=')
                c[k] = v
    return c


def scrivi_conf(d, uso, indirizzo, modello, contesto):
    indirizzo, modello = controlla_valori(uso, indirizzo, modello)
    # senza questo valore Claude Code presume un milione di token per i modelli che non conosce e non compatta in tempo
    contesto = '' if uso in ('account', 'anthropic') else contesto or 128000
    with open(os.path.join(d, 'dati', 'avvio.conf'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'USO={uso}\nINDIRIZZO={indirizzo}\nMODELLO={modello}\nCONTESTO={contesto}\n')


def cartella_nostra(d):
    d = os.path.abspath(os.path.expanduser(d))
    if not os.path.isfile(os.path.join(d, SEGNO)):
        esci(1, f'{d} non è una chiavetta preparata con questa skill (manca {SEGNO}).')
    return d


def scarica(url, dest, atteso, byte):
    parte = dest + '.parte'
    h, n, avviso = hashlib.sha256(), 0, 0
    try:
        with urllib.request.urlopen(url, timeout=60) as r, open(parte, 'wb') as f:
            while b := r.read(1 << 20):
                f.write(b); h.update(b); n += len(b)
                if n * 4 // byte > avviso:
                    avviso = n * 4 // byte
                    print(f'  {avviso * 25}%', file=sys.stderr)
        if h.hexdigest() != atteso:
            esci(1, f'Impronta diversa da quella attesa per {url}: file scartato. Non usarlo.')
        os.replace(parte, dest)
    except OSError as x:
        esci(1, f'Scaricamento non riuscito ({url}): {x}')
    finally:
        if os.path.exists(parte):
            os.remove(parte)


def crea(a):
    d = os.path.abspath(os.path.expanduser(a.cartella))
    sistemi = [x.strip() for x in a.sistemi.split(',')] if a.sistemi else [sistema_qui()]
    ignoti = [x for x in sistemi if x not in CLAUDE['sistemi']]
    if ignoti:
        esci(2, f"Sistemi non previsti: {', '.join(ignoti)}. Ammessi: {', '.join(CLAUDE['sistemi'])}.")
    nostra = os.path.isfile(os.path.join(d, SEGNO))
    if os.path.isdir(d) and os.listdir(d) and not nostra:
        esci(1, f'{d} contiene già altri file. Indica una sottocartella nuova: non sovrascrivo e non formatto nulla.')
    conf = None
    if nostra and not (a.uso or a.indirizzo or a.modello or a.contesto):
        conf = leggi_conf(d)
    elif nostra:
        esci(2, 'Chiavetta già preparata: per cambiare servizio o modello usa «configura».')
    else:
        controlla_valori(a.uso or 'omniroute', a.indirizzo, a.modello)  # prima di scaricare
    da_fare = []
    for s in sistemi:
        v = CLAUDE['sistemi'][s]
        p = os.path.join(d, 'programmi', s, v['file'])
        if not (os.path.isfile(p) and os.path.getsize(p) == v['byte'] and impronta(p) == v['sha256']):
            da_fare.append((s, p, v))
    su = d
    while not os.path.isdir(su):
        su = os.path.dirname(su)
    serve, libero = sum(v['byte'] for _, _, v in da_fare) + 200_000_000, shutil.disk_usage(su).free
    if libero < serve:
        esci(1, f'Servono {serve / 1e9:.1f} GB liberi, disponibili {libero / 1e9:.1f}.')
    for x in ('programmi', 'dati', 'lavoro'):
        os.makedirs(os.path.join(d, x), exist_ok=True)
    segno = leggi_json(os.path.join(d, SEGNO)) if nostra else {'sistemi': {}}
    segno['skill'] = 'omniroute-usb-pronta'
    with open(os.path.join(d, SEGNO), 'w', encoding='utf-8') as f:
        json.dump(segno, f, indent=1)
    for n in LANCIATORI:
        shutil.copyfile(os.path.join(MODELLI, n), os.path.join(d, n))
    os.chmod(os.path.join(d, 'avvia.sh'), 0o755)
    if not conf:
        scrivi_conf(d, a.uso or 'omniroute', a.indirizzo, a.modello, a.contesto)
    for s, p, v in da_fare:
        print(f"Scarico Claude Code {CLAUDE['versione']} per {s} ({v['byte'] / 1e6:.0f} MB)…", file=sys.stderr)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        scarica(f"{CLAUDE['origine']}/{CLAUDE['versione']}/{s}/{v['file']}", p, v['sha256'], v['byte'])
        os.chmod(p, 0o755)
    for s in sistemi:
        segno['sistemi'][s] = CLAUDE['versione']
    with open(os.path.join(d, SEGNO), 'w', encoding='utf-8') as f:
        json.dump(segno, f, indent=1)
    print(f'Chiavetta pronta in {d}')
    verifica(argparse.Namespace(cartella=d))


def configura(a):
    d = cartella_nostra(a.cartella)
    c = leggi_conf(d)
    uso = a.uso or c['USO']
    uguale = uso == c['USO']
    scrivi_conf(d, uso, a.indirizzo or (c['INDIRIZZO'] if uguale else None), a.modello or (c['MODELLO'] if uguale else None),
                a.contesto or (c.get('CONTESTO') if uguale and not a.modello else None))
    stampa(leggi_conf(d))


def verifica(a):
    d = cartella_nostra(a.cartella)
    segno, problemi, avvisi, prog = leggi_json(os.path.join(d, SEGNO)), [], [], {}
    for s, ver in segno['sistemi'].items():
        v = CLAUDE['sistemi'].get(s)
        p = v and os.path.join(d, 'programmi', s, v['file'])
        if not p or not os.path.isfile(p):
            problemi.append(f'{s}: programma mancante')
        elif impronta(p) != v['sha256']:
            problemi.append(f'{s}: impronta diversa' + ('' if ver == CLAUDE['versione'] else f' (versione {ver}, attesa {CLAUDE["versione"]}: ripeti «crea»)'))
        else:
            prog[s] = CLAUDE['versione']
    if not segno['sistemi']:
        problemi.append('nessun programma: preparazione interrotta, ripeti «crea»')
    for n in LANCIATORI:
        p = os.path.join(d, n)
        if not os.path.isfile(p) or impronta(p) != impronta(os.path.join(MODELLI, n)):
            problemi.append(f'{n}: mancante o modificato')
    c = leggi_conf(d)
    if c.get('USO') not in USI:
        problemi.append('avvio.conf: uso non previsto')
    if os.path.exists(os.path.join(d, 'dati', 'chiave.txt')):
        avvisi.append('dati/chiave.txt contiene una chiave leggibile da chi trova la chiavetta')
    if os.path.exists(os.path.join(d, 'dati', 'claude', '.credentials.json')):
        avvisi.append('la chiavetta contiene un accesso claude.ai attivo')
    if os.path.isdir(os.path.join(d, 'dati', 'claude', 'projects')):
        avvisi.append('la chiavetta contiene la cronologia delle conversazioni')
    stampa({'cartella': d, 'integra': not problemi, 'programmi': prog, 'avvio': c, 'problemi': problemi, 'avvisi': avvisi})
    if problemi:
        raise SystemExit(1)


def pulisci(a):
    d = cartella_nostra(a.cartella)
    voci = [p for p in (os.path.join(d, 'dati', 'claude'), os.path.join(d, 'dati', 'chiave.txt')) if os.path.lexists(p)]
    if not voci:
        print('Niente da cancellare.')
        return
    if not a.confermato:
        esci(3, 'Verranno cancellati per sempre cronologia, impostazioni e credenziali:\n  ' + '\n  '.join(voci)
             + "\nLa cartella «lavoro» resta. Ottieni il sì dell'utente, poi ripeti con --confermato.")
    for p in voci:
        if os.path.islink(p) or os.path.isfile(p):
            os.remove(p)
        else:
            shutil.rmtree(p)
    print('Cancellati: ' + ', '.join(os.path.basename(p) for p in voci) + '. Su una memoria USB i dati cancellati possono essere '
          'recuperabili: revoca anche le chiavi usate.')


# --- OmniRoute ---------------------------------------------------------------

def pacchetto_node():
    # il pacchetto «node» si completa con uno script d'installazione, che qui non si esegue: si prende quello del sistema
    s = sistema_qui().replace('win32', 'win')
    return ('node-bin-' if s == 'darwin-arm64' else 'node-') + s


def nodo():
    privato = os.path.join(NODO, 'node_modules', pacchetto_node(), 'bin', 'node.exe' if WINDOWS else 'node')
    for c in (privato, shutil.which('node')):
        if c and os.path.exists(c):
            r = subprocess.run([c, '--version'], capture_output=True, text=True)
            try:
                v = tuple(int(x) for x in r.stdout.strip().lstrip('v').split('.')[:3])
            except ValueError:
                continue
            if (22, 22, 2) <= v < (23,) or (24,) <= v < (27,):
                return c
    return None


def ambiente():
    e = {k: v for k, v in os.environ.items() if not k.startswith(('OMNIROUTE_', 'ANTHROPIC_', 'OPENAI_')) or k == 'OMNIROUTE_USB_HOME'}
    e.update(DATA_DIR=ISTANZA, OMNIROUTE_SERVER_HOST='127.0.0.1', REQUIRE_API_KEY='true', NO_COLOR='1')
    n = nodo()
    if n:
        e['PATH'] = os.path.dirname(n) + os.pathsep + e.get('PATH', '')
    return e


def npm(argomenti, dove):
    c = shutil.which('npm')
    if not c:
        esci(1, 'npm non trovato: installa Node.js 24 da nodejs.org e ripeti.')
    r = subprocess.run([c, *argomenti, '--ignore-scripts', '--no-fund', '--no-audit', '--registry=https://registry.npmjs.org/'],
                       cwd=dove, env=ambiente(), capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        esci(1, f'npm non riuscito:\n{(r.stdout + r.stderr)[-1500:]}')


def installato():
    try:
        return leggi_json(os.path.join(PACCHETTO, 'package.json'))['version'] == OMNI and os.path.exists(os.path.join(PROG, 'completa'))
    except (OSError, ValueError, KeyError):
        return False


def leggi_stato():
    try:
        return leggi_json(STATO)
    except (OSError, ValueError):
        return {}


def scrivi_stato(s):
    with open(STATO, 'w', encoding='utf-8') as f:
        json.dump(s, f)


def risposta(url, percorso, tempo=5):
    """Codice HTTP senza credenziali, 0 se nessuno risponde."""
    try:
        with urllib.request.urlopen(url + percorso, timeout=tempo) as r:
            return r.status
    except urllib.error.HTTPError as x:
        return x.code
    except (OSError, ValueError):
        return 0


def prepara(a):
    if not nodo():
        if not a.con_node:
            esci(1, 'Serve Node.js 22.22.2 o successivo della serie 22, oppure 24-26. Installalo da nodejs.org oppure, se npm è già '
                    f'presente, ripeti con --con-node: scarica Node.js {NODE_NPM} nella sola cartella {NODO}.')
        os.makedirs(NODO, exist_ok=True)
        with open(os.path.join(NODO, 'package.json'), 'w', encoding='utf-8') as f:
            json.dump({'name': 'node-privato', 'private': True}, f)
        npm(['install', f'{pacchetto_node()}@{NODE_NPM}', '--save-exact'], NODO)
        if not nodo():
            esci(1, 'Node.js privato non utilizzabile su questo sistema: installa Node.js 24 da nodejs.org.')
    if installato():
        print(f'OmniRoute {OMNI}: già installato in {PROG}')
        return
    if leggi_stato().get('pid'):
        esci(1, 'OmniRoute risulta avviato: esegui prima «omniroute ferma».')
    os.makedirs(PROG, exist_ok=True)
    libero = shutil.disk_usage(PROG).free / 1e9
    if libero < 5:
        esci(1, f'Servono circa 5 GB liberi, disponibili {libero:.1f}.')
    print(f'Installo OmniRoute {OMNI} (circa 3 GB, alcuni minuti)…', file=sys.stderr)
    for n in ('package.json', 'package-lock.json'):
        shutil.copyfile(os.path.join(DATI, n), os.path.join(PROG, n))
    npm(['ci'], PROG)
    open(os.path.join(PROG, 'completa'), 'w').close()
    print(f'OmniRoute {OMNI}: installato in {PROG}')


def protezione(url):
    """Prove senza credenziali: un server protetto le rifiuta tutte e non risponde sulla rete."""
    u = urllib.parse.urlsplit(url)
    r = {'indirizzo': url, 'attivo': risposta(url, '/api/health') == 200}
    if not r['attivo']:
        return {**r, 'protetto': None}
    r['modelli_senza_chiave'] = risposta(url, '/v1/models') == 200
    r['impostazioni_senza_accesso'] = risposta(url, '/api/settings') == 200
    r['raggiungibile_dalla_rete'] = None
    if u.hostname in ('127.0.0.1', 'localhost'):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(('192.0.2.1', 9))  # non invia nulla: serve a conoscere l'indirizzo di rete di questo computer
                ip = s.getsockname()[0]
            if not ip.startswith('127.'):
                with socket.socket() as s:
                    s.settimeout(3)
                    r['raggiungibile_dalla_rete'] = s.connect_ex((ip, u.port or 80)) == 0
        except OSError:
            pass
    r['protetto'] = not (r['modelli_senza_chiave'] or r['impostazioni_senza_accesso'] or r['raggiungibile_dalla_rete'])
    return r


def avvia(a):
    s, url = leggi_stato(), f'http://127.0.0.1:{a.porta}'
    if s.get('url') and risposta(s['url'], '/api/health') == 200:
        stampa(protezione(s['url']))
        return
    if not installato() or not nodo():
        esci(1, 'OmniRoute o Node.js non sono installati: esegui prima «omniroute prepara».')
    with socket.socket() as c:
        if c.connect_ex(('127.0.0.1', a.porta)) == 0:
            esci(1, f'La porta {a.porta} è già usata, forse da un altro OmniRoute: controllalo con «omniroute controlla» o scegli --porta.')
    os.makedirs(ISTANZA, mode=0o700, exist_ok=True)
    e = ambiente()
    if not os.path.exists(os.path.join(ISTANZA, 'storage.sqlite')):
        # la password esiste prima del primo avvio: senza, chiunque raggiunga il pannello ne diventa amministratore
        with os.fdopen(os.open(PASSWORD, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as f:
            f.write(secrets.token_urlsafe(18) + '\n')
    if os.path.exists(PASSWORD):
        with open(PASSWORD) as f:
            e['INITIAL_PASSWORD'] = f.read().strip()
    cmd = [nodo(), os.path.join(PACCHETTO, 'bin', 'omniroute.mjs'), 'serve', '--no-open', '--port', str(a.porta)]
    gruppo = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {'start_new_session': True}
    with open(REGISTRO, 'w', encoding='utf-8') as log:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=e, cwd=CASA, **gruppo)
    scrivi_stato({'pid': p.pid, 'url': url})
    for _ in range(90):
        if risposta(url, '/api/health', 2) == 200:
            r = protezione(url)
            stampa(r)
            if not r['protetto']:
                ferma(None)
                esci(1, 'OmniRoute risultava accessibile senza credenziali: fermato.')
            if os.path.exists(PASSWORD):
                print(f"Pannello: {url}. La password iniziale è nel file {PASSWORD}: la apre l'utente, la cambia nel pannello e cancella il file.")
            return
        if p.poll() is not None:
            break
        time.sleep(1)
    if p.poll() is None:
        ferma(None)
    scrivi_stato({})
    with open(REGISTRO, encoding='utf-8', errors='replace') as f:
        esci(1, f'Avvio non riuscito. Fine del registro {REGISTRO}:\n{f.read()[-1500:]}')


def ferma(a):
    s = leggi_stato()
    if not s.get('pid'):
        print('Nessun OmniRoute avviato da questo script.')
        return
    # il numero di processo può essere stato riusato: si ferma solo se il server risponde o se è appena partito
    if a is not None and risposta(s['url'], '/api/health') != 200:
        scrivi_stato({})
        print('OmniRoute non risponde più: nessun processo fermato.')
        return
    try:
        if WINDOWS:
            subprocess.run(['taskkill', '/PID', str(s['pid']), '/T', '/F'], capture_output=True)
        else:
            os.killpg(s['pid'], signal.SIGTERM)
    except ProcessLookupError:
        pass
    for _ in range(30):
        if not risposta(s['url'], '/api/health', 2):
            scrivi_stato({})
            print('OmniRoute fermato. Impostazioni e chiavi restano in ' + ISTANZA)
            return
        time.sleep(1)
    esci(1, f"OmniRoute non si è chiuso entro 30 secondi ({s['url']}).")


def controlla(a):
    url = (a.indirizzo or leggi_stato().get('url') or 'http://127.0.0.1:20128').rstrip('/')
    r = {'installato': OMNI if installato() else None, 'node': nodo(), **protezione(url)}
    reg = os.path.join(ISTANZA, 'call_logs')
    r['conversazioni_registrate'] = sum(len(f) for _, _, f in os.walk(reg))  # testo in chiaro: capitolo 04
    stampa(r)
    if r['protetto'] is False:
        raise SystemExit(1)


def principale(argv):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__)
    sub = ap.add_subparsers(dest='azione', required=True)
    for n, f in (('crea', crea), ('configura', configura), ('verifica', verifica), ('pulisci', pulisci)):
        x = sub.add_parser(n); x.set_defaults(f=f); x.add_argument('--cartella', required=True)
        if n in ('crea', 'configura'):
            x.add_argument('--uso', choices=USI); x.add_argument('--indirizzo'); x.add_argument('--modello')
            x.add_argument('--contesto', type=int, metavar='N')
        if n == 'crea':
            x.add_argument('--sistemi')
        if n == 'pulisci':
            x.add_argument('--confermato', action='store_true')
    o = sub.add_parser('omniroute').add_subparsers(dest='passo', required=True)
    x = o.add_parser('prepara'); x.set_defaults(f=prepara); x.add_argument('--con-node', action='store_true')
    x = o.add_parser('avvia'); x.set_defaults(f=avvia); x.add_argument('--porta', type=int, default=20128)
    x = o.add_parser('ferma'); x.set_defaults(f=ferma)
    x = o.add_parser('controlla'); x.set_defaults(f=controlla); x.add_argument('--indirizzo')
    a = ap.parse_args(argv)
    if getattr(a, 'contesto', None) is not None and not 16000 <= a.contesto <= 2000000:
        esci(2, '--contesto va da 16000 a 2000000 token.')
    a.f(a)
    return 0


if __name__ == '__main__':
    raise SystemExit(principale(sys.argv[1:]))
