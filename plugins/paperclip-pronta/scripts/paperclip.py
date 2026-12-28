#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Installa, avvia e comanda Paperclip per la skill paperclip-pronta.

Uso:
  python paperclip.py prepara [--con-node]
  python paperclip.py avvia [--porta N] [--azienda NOME]
  python paperclip.py stato
  python paperclip.py cli [--confermato] -- ARGOMENTI...
  python paperclip.py ferma

Solo libreria standard, Python 3.10 o successivo. Scrive in ~/.paperclip-pronta (o in PAPERCLIP_PRONTA_HOME).
Installa la versione e le dipendenze fissate in dati/package-lock.json: npm confronta l'impronta di ogni pacchetto.
La telemetria di Paperclip è spenta. Il server ascolta solo su questo computer.
Se PAPERCLIP_API_URL è impostata, «cli» usa quel server invece di quello locale.

Codici d'uscita: 0 riuscito; 1 errore; 2 uso errato; 3 serve la conferma dell'utente.
Con «cli» il codice d'uscita è quello di Paperclip, salvo il 3 dato dallo script prima di eseguire.
"""
import argparse, json, os, shutil, signal, subprocess, sys, time, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
DATI = os.path.join(QUI, '..', 'dati')
CASA = os.path.abspath(os.path.expanduser(os.environ.get('PAPERCLIP_PRONTA_HOME') or '~/.paperclip-pronta'))
PROG, ISTANZA = os.path.join(CASA, 'programma'), os.path.join(CASA, 'dati')
NODO, STATO, REGISTRO = os.path.join(CASA, 'node'), os.path.join(CASA, 'stato.json'), os.path.join(CASA, 'server.log')
INGRESSO = os.path.join(PROG, 'node_modules', 'paperclipai', 'dist', 'index.js')
WINDOWS = os.name == 'nt'
NODE_MIN, NODE_NPM = (24, 11), '24.24.0'
with open(os.path.join(DATI, 'package.json'), encoding='utf-8') as _f:
    VERSIONE = json.load(_f)['dependencies']['paperclipai']

# Comandi che leggono soltanto (o copiano la base dati): passano senza conferma. Tutto il resto si ferma.
LETTURE = set('''list get current stats show browse search inspect preview file check audit summary overview whoami health
 comments comment:get documents document:get document:revisions work-products interactions approvals attachments runs live-runs
 active-run heartbeat-context tree-state tree-preview tree-holds tree-hold:get label:list recovery-actions configuration
 config-revisions config-revision:get runtime-state task-sessions skills instructions-bundle instructions-file:get revisions
 by-agent by-agent-model by-provider by-biller by-project window-spend quota-windows issue live events log issues
 export:preview import:preview interaction-permissions'''.split())
GRUPPI = set('''company issue agent project goal approval activity dashboard cost budget org agent-config routine run skills
 teams workspace environment available-skill adapter inbox llm'''.split())
LETTURE_SINGOLE = {'whoami', 'health', 'openapi', 'read', 'db:backup'}
# Gruppi che, chiamati senza sottocomando, elencano; con altri sottocomandi scrivono.
CODE = {'channels', 'tasks', 'schemas', 'schedules'}
# Scritture locali e reversibili che non avviano agenti e non spendono.
PREPARATIVI = {('goal', 'create'), ('goal', 'update'), ('project', 'create'), ('project', 'update'),
               ('issue', 'create'), ('issue', 'document:put'), ('company', 'export'), ('org', 'svg'), ('org', 'png')}
# Opzioni che trasformano un preparativo in qualcosa di più.
OPZIONI_DELICATE = ('--assignee-agent-id', '--lead-agent-id', '--owner-agent-id', '--force', '--channel', '--env-json', '--execution-workspace-policy-json')

# Opzioni che indirizzano il comando a un altro server o a un'altra identità.
ALTRO_SERVER = ('--api-base', '--paperclip-url', '--api-key', '--profile', '--context', '--config', '-c', '--data-dir', '-d', '--as')


def esci(codice, testo):
    print(testo, file=sys.stderr)
    raise SystemExit(codice)


def ambiente():
    e = {**os.environ, 'PAPERCLIP_TELEMETRY_DISABLED': '1', 'DO_NOT_TRACK': '1', 'PAPERCLIP_NO_BROWSER': '1',
         'PAPERCLIP_HOME': ISTANZA, 'NO_COLOR': '1'}
    n = nodo()
    if n:
        e['PATH'] = os.path.dirname(n) + os.pathsep + e.get('PATH', '')
    return e


def nodo():
    """Node.js nella versione richiesta: prima quello privato, poi quello del sistema."""
    privato = os.path.join(NODO, 'node_modules', 'node', 'bin', 'node.exe' if WINDOWS else 'node')
    for c in (privato, shutil.which('node')):
        if c and os.path.exists(c):
            r = subprocess.run([c, '--version'], capture_output=True, text=True)
            try:
                if tuple(int(x) for x in r.stdout.strip().lstrip('v').split('.')[:2]) >= NODE_MIN:
                    return c
            except ValueError:
                pass
    return None


def npm(argomenti, dove):
    c = shutil.which('npm')
    if not c:
        esci(1, 'npm non trovato: installa Node.js 24.11 o successivo da nodejs.org e ripeti.')
    r = subprocess.run([c, *argomenti, '--no-fund', '--no-audit', '--registry=https://registry.npmjs.org/'], cwd=dove, env=ambiente(),
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode:
        esci(1, f'npm non riuscito:\n{(r.stdout + r.stderr)[-1500:]}')


def leggi_stato():
    try:
        with open(STATO, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def scrivi_stato(s):
    os.makedirs(CASA, exist_ok=True)
    with open(STATO, 'w', encoding='utf-8') as f:
        json.dump(s, f)


def leggi_url(url, percorso):
    capo = {}
    if os.environ.get('PAPERCLIP_API_KEY'):
        capo['Authorization'] = 'Bearer ' + os.environ['PAPERCLIP_API_KEY']
    try:
        with urllib.request.urlopen(urllib.request.Request(url.rstrip('/') + percorso, headers=capo), timeout=5) as r:
            return json.load(r)
    except (OSError, ValueError):
        return None


def installato():
    try:
        with open(os.path.join(PROG, 'node_modules', 'paperclipai', 'package.json'), encoding='utf-8') as f:
            return os.path.exists(INGRESSO) and json.load(f)['version'] == VERSIONE and os.path.exists(os.path.join(PROG, 'completa'))
    except (OSError, ValueError, KeyError):
        return False


def prepara(a):
    if not nodo():
        if not a.con_node:
            esci(1, 'Serve Node.js 24.11 o successivo. Installalo da nodejs.org, oppure, se npm è già presente, ripeti con --con-node: '
                    f'scarica Node.js {NODE_NPM} da npm nella sola cartella {NODO}.')
        os.makedirs(NODO, exist_ok=True)
        with open(os.path.join(NODO, 'package.json'), 'w', encoding='utf-8') as f:
            json.dump({'name': 'node-privato', 'private': True}, f)
        npm(['install', f'node@{NODE_NPM}', '--save-exact'], NODO)
        if not nodo():
            esci(1, 'Node.js privato non utilizzabile su questo sistema: installa Node.js 24.11 o successivo da nodejs.org.')
    if installato():
        print(f'Paperclip {VERSIONE}: già installato in {PROG}')
        return
    libero = shutil.disk_usage(os.path.dirname(CASA)).free / 1e9
    if libero < 5:
        esci(1, f'Servono circa 5 GB liberi, disponibili {libero:.1f}.')
    if leggi_stato().get('pid'):
        esci(1, 'Il server risulta avviato: esegui prima «ferma».')
    print(f'Installo Paperclip {VERSIONE} (circa 3 GB, alcuni minuti)…', file=sys.stderr)
    os.makedirs(PROG, exist_ok=True)
    for n in ('package.json', 'package-lock.json'):
        shutil.copyfile(os.path.join(DATI, n), os.path.join(PROG, n))
    # --legacy-peer-deps: npm 10 rifiuta il file di blocco per una dipendenza «peer» discordante; le versioni installate restano quelle bloccate
    npm(['ci', '--legacy-peer-deps'], PROG)
    open(os.path.join(PROG, 'completa'), 'w').close()
    print(f'Paperclip {VERSIONE}: installato in {PROG}')


def avvia(a):
    s = leggi_stato()
    if s.get('url') and leggi_url(s['url'], '/api/health'):
        print(f"Già attivo: {s['url']}")
        return
    if not installato() or not nodo():
        esci(1, 'Paperclip o Node.js 24.11 non sono installati: esegui prima «prepara».')
    if not WINDOWS and os.geteuid() == 0:
        esci(1, 'La base dati inclusa non parte come amministratore (root): esegui lo script con un utente normale.')
    url = f'http://127.0.0.1:{a.porta}'
    if leggi_url(url, '/api/health'):
        esci(1, f'Su {url} risponde già un altro server Paperclip: usa --porta, oppure PAPERCLIP_API_URL={url} per comandare quello.')
    os.makedirs(ISTANZA, exist_ok=True)
    cmd = [nodo(), INGRESSO, 'up', '--data-dir', ISTANZA, '--port', str(a.porta), '--bind', 'loopback', '--no-context']
    if a.azienda:
        cmd += ['--company-name', a.azienda]
    gruppo = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if WINDOWS else {'start_new_session': True}
    with open(REGISTRO, 'w', encoding='utf-8') as log:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, env=ambiente(), cwd=CASA, **gruppo)
    scrivi_stato({'pid': p.pid, 'url': url})
    for _ in range(180):
        r = leggi_url(url, '/api/health')
        if r and r.get('status') == 'ok' and leggi_url(url, '/api/companies'):
            print(f"Paperclip {r.get('version')} attivo: {url}\nRegistro: {REGISTRO}")
            return
        if p.poll() is not None:
            break
        time.sleep(1)
    coda = open(REGISTRO, encoding='utf-8', errors='replace').read()[-1500:]
    if p.poll() is None:
        ferma(None)
    else:
        scrivi_stato({})
    esci(1, f'Avvio non riuscito. Fine del registro {REGISTRO}:\n{coda}')


def vivo(pid):
    if WINDOWS:
        return False  # taskkill /F ha già chiuso l'intero albero
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def ferma(_):
    s = leggi_stato()
    pid = s.get('pid')
    if not pid:
        print('Nessun server avviato da questo script.')
        return
    # il numero di processo può essere stato riusato: si ferma solo se il server risponde o se è appena partito
    if _ is not None and not leggi_url(s['url'], '/api/health'):
        scrivi_stato({})
        print('Il server non risponde più: nessun processo fermato.')
        return
    try:
        if WINDOWS:
            subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'], capture_output=True)
        else:
            os.killpg(pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    for _i in range(60):  # la base dati si chiude dopo il server
        if not vivo(pid) and not leggi_url(s['url'], '/api/health'):
            scrivi_stato({})
            print('Server fermato. I dati restano in ' + ISTANZA)
            return
        time.sleep(1)
    esci(1, f"Il server non si è chiuso entro un minuto ({s['url']}).")


def stato(_):
    s = leggi_stato()
    url = os.environ.get('PAPERCLIP_API_URL') or s.get('url')
    r = leggi_url(url, '/api/health') if url else None
    az = (leggi_url(url, '/api/companies') or []) if r else []
    print(json.dumps({'installata': VERSIONE if installato() else None, 'node': nodo(), 'url': url, 'attivo': bool(r),
                      'versione_server': r and r.get('version'), 'cartella': CASA,
                      'aziende': [{'id': c['id'], 'nome': c['name'], 'prefisso': c.get('issuePrefix')} for c in az]}, ensure_ascii=False, indent=1))


def presente(arg, nome):
    """Vero se l'opzione c'è davvero, e non è il valore di un'altra opzione (per esempio --body --help)."""
    return any(x == nome and (i == 0 or not arg[i - 1].startswith('-') or arg[i - 1] in ('--yes', '--json')) for i, x in enumerate(arg))


def serve_conferma(arg):
    """Motivo per cui il comando va confermato, oppure None. Ammette solo ciò che è noto come innocuo."""
    if not arg or arg in (['help'], ['--version']) or presente(arg, '--help') or presente(arg, '-h'):
        return None
    g, v = arg[0], arg[1] if len(arg) > 1 else ''
    nome = f'{g} {v}'.strip() if not v.startswith('-') else g
    altrove = [x for x in arg if x.split('=')[0] in ALTRO_SERVER]
    if altrove:
        return f'{nome} con {altrove[0].split("=")[0]}'
    if g in LETTURE_SINGOLE or (g in GRUPPI and v in LETTURE) or (g in CODE and v in ('', 'list', 'inspect', 'get')):
        return None
    if arg[:3] in (['skills', 'agent', 'list'], ['tasks', 'deps', 'list']) or arg[:2] in (['records', 'list'], ['records', 'get']):
        return None
    if (g, v) == ('company', 'import') and presente(arg, '--dry-run'):
        return None
    if (g, v) in PREPARATIVI:
        d = [o for o in OPZIONI_DELICATE if any(x == o or x.startswith(o + '=') for x in arg)]
        return f'{nome} con {d[0]}' if d else None
    return nome


def cli(arg, confermato):
    if not installato() or not nodo():
        esci(1, 'Paperclip o Node.js 24.11 non sono installati: esegui prima «prepara».')
    c = serve_conferma(arg)
    if c and not confermato:
        esci(3, f'«{c}» può avviare agenti, spendere, cancellare o cambiare autorizzazioni. '
                "Descrivi all'utente l'effetto, ottieni il sì, poi ripeti con --confermato.")
    e = ambiente()
    url = e.get('PAPERCLIP_API_URL') or leggi_stato().get('url')
    if url:
        e['PAPERCLIP_API_URL'] = url
        if not e.get('PAPERCLIP_COMPANY_ID'):
            az = leggi_url(url, '/api/companies') or []
            if len(az) == 1:
                e['PAPERCLIP_COMPANY_ID'] = az[0]['id']
    return subprocess.run([nodo(), INGRESSO, *arg], env=e).returncode


def principale(argv):
    os.umask(0o022)  # Paperclip rifiuta di installare o avviare programmi scrivibili dal gruppo
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, 'reconfigure'):
            s.reconfigure(encoding='utf-8', errors='replace')
    resto = []
    if argv[:1] == ['cli'] and '--' in argv:
        i = argv.index('--'); argv, resto = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description='Paperclip pronto all\'uso', formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest='azione', required=True)
    x = sub.add_parser('prepara'); x.add_argument('--con-node', action='store_true')
    x = sub.add_parser('avvia'); x.add_argument('--porta', type=int, default=3100); x.add_argument('--azienda')
    sub.add_parser('stato'); sub.add_parser('ferma')
    x = sub.add_parser('cli'); x.add_argument('--confermato', action='store_true')
    a = ap.parse_args(argv)
    if a.azione == 'cli':
        return cli(resto, a.confermato)
    {'prepara': prepara, 'avvia': avvia, 'stato': stato, 'ferma': ferma}[a.azione](a)
    return 0


if __name__ == '__main__':
    raise SystemExit(principale(sys.argv[1:]))
