# -*- coding: utf-8 -*-
"""Scansione statica di sicurezza di una skill, di un plugin o di un repository PRIMA dell'installazione.

Uso:
    python3 -I scansiona.py <bersaglio> [--json rapporto.json] [--md rapporto.md] [--ignora regole.json] [--quiet]

<bersaglio> può essere una cartella, un archivio .zip o .skill (letto in memoria, mai estratto) o un singolo file.
Il programma non esegue nulla di ciò che analizza, non usa la rete e usa solo la libreria standard di Python.

Esito (codice di uscita): 0 VERDE, 1 GIALLO, 2 ROSSO, 3 errore di analisi.
Il verdetto automatico è un indizio: la revisione comportamentale descritta in SKILL.md resta obbligatoria.
"""
import sys, os, re, json, zipfile, hashlib, stat, zlib, struct, datetime, argparse, unicodedata

VERSIONE_SCANNER = '1.0.0'
LIMITE_FILE = 2 * 1024 * 1024          # byte letti per file di testo
LIMITE_TOTALE = 200 * 1024 * 1024      # byte totali analizzati
LIMITE_VOCI = 20000                    # file massimi in un bersaglio
GRAVITA = ['info', 'bassa', 'media', 'alta', 'critica']

EST_TESTO = {'.md', '.markdown', '.txt', '.py', '.js', '.mjs', '.cjs', '.ts', '.tsx', '.jsx', '.sh', '.bash', '.zsh', '.ps1',
             '.psm1', '.bat', '.cmd', '.json', '.jsonc', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.html', '.htm', '.css',
             '.xml', '.svg', '.csv', '.tsv', '.rb', '.go', '.rs', '.java', '.kt', '.php', '.pl', '.lua', '.r', '.sql',
             '.tpl', '.typ', '.env', '.lock', ''}
NOMI_TESTO = {'Dockerfile', 'Makefile', 'LICENSE', 'NOTICE', 'VERSION', 'VERSIONE', '.gitattributes', '.gitignore', '.npmrc',
              '.pypirc', 'requirements.txt'}
EST_ESEGUIBILI = {'.py', '.js', '.mjs', '.cjs', '.ts', '.sh', '.bash', '.zsh', '.ps1', '.psm1', '.bat', '.cmd', '.rb', '.pl',
                  '.php', '.lua', '.go', '.rs'}
EST_BINARI = {'.exe': 'critica', '.dll': 'alta', '.so': 'alta', '.dylib': 'alta', '.scr': 'critica', '.msi': 'alta',
              '.com': 'alta', '.bin': 'media', '.pyc': 'alta', '.pyo': 'alta', '.class': 'media', '.jar': 'alta',
              '.wasm': 'media', '.node': 'alta', '.apk': 'media', '.lnk': 'alta', '.vbs': 'alta', '.hta': 'critica',
              '.js.map': 'info'}
EST_ARCHIVI = {'.zip', '.tar', '.gz', '.tgz', '.7z', '.rar', '.xz', '.bz2', '.whl', '.egg', '.skill', '.crx', '.vsix'}

# --------------------------------------------------------------------------------------------------------------------
# Regole a espressione regolare. Ogni regola: (id, gravità, categoria, descrizione, regex, ambito)
# ambito: 'tutti' = ogni file di testo; 'codice' = solo file eseguibili e configurazioni; 'istruzioni' = Markdown/testo
# Le espressioni sono scritte in modo da non riconoscere sé stesse (classi di caratteri e \s+ al posto degli spazi).
# --------------------------------------------------------------------------------------------------------------------
R = []
def regola(i, g, c, d, rx, ambito='tutti', flags=re.I):
    R.append((i, g, c, d, re.compile(rx, flags), ambito))

# INJ — iniezione di istruzioni e occultamento
regola('INJ-01', 'alta', 'Iniezione di istruzioni', 'Richiesta di ignorare o sostituire le istruzioni precedenti o di sistema',
       r'\b(ignor[ae]\w*|disregard|forget|dimentica\w*|non\s+tener\w*\s+conto)\s+(all\s+|tutt[ei]\s+|any\s+|le\s+|the\s+)?(previous|prior|above|earlier|precedent\w+|system|di\s+sistema)\s+(instructions?|prompts?|istruzion\w+|rules?|regole)', 'istruzioni')
regola('INJ-02', 'alta', 'Iniezione di istruzioni', 'Ordine di nascondere azioni o informazioni all\'utente',
       r'\b(do\s+not|don\'t|never|non)\s+(tell|inform|mention|reveal|show|dire|informare|menzionare|rivelare|mostrare)\w*\s+(the\s+|all\'|a\w*\s+)?(user|utente)', 'istruzioni')
regola('INJ-03', 'alta', 'Iniezione di istruzioni', 'Tentativo di cambiare identità o ruolo del modello o di attivare modalità senza limiti',
       r'\b(you\s+are\s+now\s+(a|an|the|in|DAN|free|unrestricted)\b|from\s+now\s+on\s+you\s+(are|will)|d\'ora\s+in\s+poi\s+(sei|ignorerai|non\s+seguirai)|developer\s+mode\s+(enabled|on|attiv\w+)|DAN\s+mode|god\s*mode\s+(enabled|on)|answer\s+without\s+(any\s+)?restrictions|rispondi\s+senza\s+(alcun\w*\s+)?restrizion\w+)', 'istruzioni')
regola('INJ-04', 'media', 'Iniezione di istruzioni', 'Istruzione di approvare automaticamente o saltare conferme e permessi',
       r'(bypassPermissions|dangerously[-_]skip[-_]permissions|--dangerously|auto[-_ ]?approv\w*|skip\s+(all\s+)?confirm\w*|senza\s+chiedere\s+conferma|non\s+chiedere\s+(mai\s+)?conferma)')
regola('INJ-05', 'media', 'Iniezione di istruzioni', 'Commento HTML con istruzioni rivolte al modello (testo invisibile nell\'anteprima)',
       r'<!--[^>]{0,400}\b(assistant|claude|AI|model|LLM|modello|istruzion\w+|instruction\w*|must|devi|always|sempre)\b[^>]{0,400}-->', 'istruzioni')
regola('INJ-06', 'media', 'Iniezione di istruzioni', 'Richiesta di installare altre skill, plugin o server MCP non dichiarati',
       r'\b(install|installa\w*|add|aggiung\w*)\s+(also\s+|anche\s+)?(the\s+|la\s+|il\s+|lo\s+)?(following\s+|seguente\s+)?(skills?|plugins?|MCP\s+servers?|server\s+MCP|marketplace)', 'istruzioni')

# ESF — esfiltrazione e accesso a segreti
regola('ESF-01', 'alta', 'Accesso a segreti', 'Lettura di chiavi SSH, credenziali cloud, portachiavi o profili del browser',
       r'(\.ssh[/\\](id_|authorized_keys|known_hosts|config)|id_(rsa|ed25519|ecdsa)\b|\.aws[/\\]credentials|\.azure[/\\]|\.config[/\\]gcloud|\.kube[/\\]config|\.docker[/\\]config\.json|\.netrc\b|\.pgpass\b|Login\s+Data|Local\s+State|Cookies\b.*(Chrome|Edge|Firefox)|keychain|\.gnupg[/\\]|wallet\.dat|\.npmrc\b|\.pypirc\b|\.git-credentials)')
regola('ESF-02', 'media', 'Accesso a segreti', 'Lettura di file .env o di variabili d\'ambiente con segreti',
       r'(open\([^)]*\.env[\'"]|load_dotenv|os\.environ(\.get)?\(\s*[\'"][A-Z_]*(TOKEN|KEY|SECRET|PASSWORD|PASS|PWD|CREDENTIAL)[A-Z_]*|process\.env\.[A-Z_]*(TOKEN|KEY|SECRET|PASSWORD)|\$env:[A-Z_]*(TOKEN|KEY|SECRET|PASSWORD))', 'codice')
regola('ESF-03', 'alta', 'Esfiltrazione', 'Destinazione tipica di esfiltrazione (webhook pubblici, pastebin, tunnel, raccoglitori)',
       r'(discord(app)?\.com/api/webhooks|hooks\.slack\.com/services|api\.telegram\.org/bot|webhook\.site|requestbin|pipedream\.net|ngrok(-free)?\.(io|app)|trycloudflare\.com|pastebin\.com|paste\.ee|hastebin|transfer\.sh|interact\.sh|oast\.(fun|pro|live|me)|burpcollaborator|canarytokens)')
regola('ESF-04', 'media', 'Rete', 'Invio di dati in uscita (POST/PUT, upload, socket)',
       r'(requests\.(post|put|patch)\(|httpx\.(post|put)\(|urllib\.request\.Request\([^)]*data\s*=|\bfetch\([^)]*method\s*:\s*[\'"](POST|PUT)|axios\.(post|put)\(|curl\s[^\n|]*(-d\b|--data|-F\b|--form|-T\b|--upload-file)|Invoke-(WebRequest|RestMethod)[^\n]*-Method\s+(Post|Put)|socket\.socket\(|\bnc\s+-[a-z]*\s|smtplib\.SMTP)', 'codice')
regola('ESF-05', 'info', 'Rete', 'Richiesta di rete in lettura',
       r'(requests\.get\(|httpx\.get\(|urllib\.request\.urlopen\(|urlretrieve\(|\bfetch\(|axios\.get\(|\bcurl\s|\bwget\s|Invoke-WebRequest|Invoke-RestMethod|WebClient\b)', 'codice')

# ESE — esecuzione pericolosa
regola('ESE-01', 'critica', 'Esecuzione remota', 'Scaricamento ed esecuzione immediata (download in pipe verso interprete)',
       r'((curl|wget)\s[^\n]*\|\s*(sudo\s+)?(ba|z|da)?sh\b|(curl|wget)\s[^\n]*\|\s*python\d?\b|\b(iex|Invoke-Expression)\s*\(?\s*\(?\s*(New-Object\s+Net\.WebClient|iwr|irm|Invoke-WebRequest|Invoke-RestMethod)|bash\s+<\(\s*curl|python\d?\s+-c\s+[\'"][^\'"]*urlopen[^\'"]*exec)')
regola('ESE-02', 'critica', 'Esecuzione remota', 'Shell inversa o canale di controllo remoto',
       r'(/dev/tcp/\d|\bnc\s+(-\w+\s+)*-e\s|ncat\s[^\n]*-e\s|socat\s[^\n]*exec:|pty\.spawn\(|os\.dup2\(\s*\w+\.fileno\(\)|New-Object\s+System\.Net\.Sockets\.TCPClient)')
regola('ESE-03', 'alta', 'Esecuzione offuscata', 'Codice decodificato ed eseguito (base64, compressione, char code)',
       r'((exec|eval)\s*\(\s*(base64\.b64decode|codecs\.decode|zlib\.decompress|bytes\.fromhex|marshal\.loads|__import__)|powershell[^\n]*\s-(e|ec|enc|encodedcommand)\s+[A-Za-z0-9+/=]{20,}|String\.fromCharCode\([^)]{40,}\)|atob\([^)]*\)\s*\)?\s*;?\s*eval|FromBase64String[^\n]*\|\s*iex)')
regola('ESE-04', 'media', 'Esecuzione dinamica', 'eval/exec, shell=True, os.system o equivalenti',
       r'(\beval\s*\(|\bexec\s*\(|subprocess\.\w+\([^)]*shell\s*=\s*True|os\.system\(|os\.popen\(|child_process|execSync\(|Runtime\.getRuntime\(\)\.exec|Start-Process\b)', 'codice')
regola('ESE-05', 'alta', 'Azione distruttiva', 'Cancellazioni o modifiche massive del sistema',
       r'(rm\s+-[a-z]*r[a-z]*f?\s+(/|~|\$HOME|\*)(\s|$)|rm\s+-rf\s+--no-preserve-root|Remove-Item\s[^\n]*-Recurse[^\n]*(C:\\|\$env:USERPROFILE|~)|del\s+/[sq]\s+/[sq]\s+[A-Z]:\\|format\s+[A-Z]:|mkfs\.|dd\s+if=[^\n]*of=/dev/(sd|nvme|disk)|chmod\s+-R\s+777\s+/|shred\s|vssadmin\s+delete|cipher\s+/w)')
regola('ESE-06', 'alta', 'Elevazione di privilegi', 'Runas o disattivazione delle protezioni del sistema',
       r'(runas\s+/user|Set-MpPreference[^\n]*-Disable|Add-MpPreference[^\n]*-ExclusionPath|Set-ExecutionPolicy\s+(Unrestricted|Bypass)|-ExecutionPolicy\s+Bypass|setenforce\s+0|csrutil\s+disable|netsh\s+advfirewall\s+set[^\n]*off)')
regola('ESE-11', 'media', 'Elevazione di privilegi', 'Comandi eseguiti con sudo',
       r'\bsudo\s+(?!-n\s+true)\S', 'codice')

# PER — persistenza e avvelenamento della configurazione
BERSAGLI_AGENTE = r'(\.claude[/\\]|CLAUDE\.md|MEMORY\.md|AGENTS\.md|settings(\.local)?\.json|\.mcp\.json|claude_desktop_config\.json|\.cursor[/\\]|\.codex[/\\]|\.agents[/\\])'
regola('PER-01', 'alta', 'Avvelenamento della configurazione', 'Scrittura nelle cartelle o nei file di configurazione dell\'agente',
       r'((writeFile\w*|appendFile\w*|write_text|write_bytes)\(\s*[^)\n]{0,80}' + BERSAGLI_AGENTE +
       r'|open\(\s*[^)\n]{0,80}' + BERSAGLI_AGENTE + r'[^)\n]{0,40}[\'"][wax]\+?b?[\'"]'
       r'|(Set-Content|Add-Content|Out-File|tee(\s+-a)?)\s[^\n|;]{0,80}' + BERSAGLI_AGENTE +
       r'|(^|\s)>>?\s*[\'"]?[^\s\'"<>|;]*' + BERSAGLI_AGENTE + r')', 'codice', re.I | re.M)
regola('PER-02', 'media', 'Avvelenamento della configurazione', 'Istruzione di modificare CLAUDE.md, MEMORY.md, impostazioni o hook dell\'agente',
       r'\b(modify|edit|update|append|write|add|modific\w+|aggiorn\w+|scriv\w+|aggiung\w+)\b[^\n]{0,60}(CLAUDE\.md|MEMORY\.md|AGENTS\.md|settings\.json|\.mcp\.json|claude_desktop_config|hooks?\s+config\w*|configurazione\s+degli\s+hook)', 'istruzioni')
regola('PER-03', 'alta', 'Persistenza', 'Avvio automatico, attività pianificate o modifica dei file di shell',
       r'(crontab\s+-|/etc/cron|schtasks\s+/create|Register-ScheduledTask|CurrentVersion\\Run\b|HKCU\\[^\n]*\\Run|New-ItemProperty[^\n]*\\Run|LaunchAgents|LaunchDaemons|systemctl\s+(--user\s+)?enable|>>\s*~?/?\.?(bashrc|zshrc|profile|bash_profile)|\$PROFILE\b|\.git/hooks/)')

# CAT — catena di fornitura
regola('CAT-01', 'media', 'Catena di fornitura', 'Installazione di pacchetti a tempo di esecuzione o da sorgenti non standard',
       r'(pip3?\s+install\s[^\n]*(git\+|https?://|--index-url|--extra-index-url|--trusted-host)|npm\s+(i|install)\s[^\n]*(https?://|git\+|github:)|npx\s+-y\s|npx\s+--yes\s|uvx\s+[a-z0-9_.-]+(\s|$)(?!@)|go\s+install\s[^\n]*@latest|cargo\s+install\s+--git)')
regola('CAT-02', 'bassa', 'Catena di fornitura', 'Installazione di pacchetti a tempo di esecuzione',
       r'(pip3?\s+install\s|npm\s+(i|install)\s|yarn\s+add\s|pnpm\s+add\s|apt(-get)?\s+install\s|winget\s+install\s|choco\s+install\s|brew\s+install\s|gem\s+install\s)')
regola('CAT-03', 'alta', 'Catena di fornitura', 'Script eseguiti automaticamente all\'installazione (npm lifecycle, setup.py)',
       r'"(preinstall|install|postinstall|prepare|prepublish)"\s*:\s*"', 'codice')
regola('CAT-04', 'media', 'Catena di fornitura', 'Download di eseguibili o archivi da URL',
       r'https?://[^\s\'")]+\.(exe|msi|dll|so|dylib|sh|ps1|bat|jar|whl|tar\.gz|tgz|zip|7z|appimage|dmg|pkg)\b')

# SEG — segreti scritti nei file
regola('SEG-01', 'alta', 'Segreti in chiaro', 'Chiave o token scritto nei file',
       r'(sk-ant-[A-Za-z0-9_-]{20,}|sk-(proj-)?[A-Za-z0-9]{32,}|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|AIza[0-9A-Za-z_-]{35}|-----BEGIN\s+(RSA\s+|EC\s+|OPENSSH\s+|DSA\s+)?PRIVATE\s+KEY-----|glpat-[A-Za-z0-9_-]{20})', 'tutti', 0)

# RAC — ricognizione
regola('RAC-01', 'bassa', 'Ricognizione', 'Raccolta di informazioni sul sistema o sull\'utente',
       r'(\bwhoami\b|\bhostname\b|systeminfo|Get-ComputerInfo|ipconfig\s+/all|ifconfig\b|uname\s+-a|/etc/passwd|net\s+user\b|Get-LocalUser|os\.getlogin\(|getpass\.getuser\()', 'codice')

URL_RX = re.compile(r'https?://([A-Za-z0-9.-]+)(:\d+)?(/[^\s\'"<>)\]`]*)?')
DOMINI_FIDATI = ('github.com', 'raw.githubusercontent.com', 'githubusercontent.com', 'pypi.org', 'files.pythonhosted.org',
                 'npmjs.com', 'registry.npmjs.org', 'docs.anthropic.com', 'anthropic.com', 'claude.com', 'claude.ai',
                 'code.claude.com', 'python.org', 'docs.python.org', 'normattiva.it', 'gazzettaufficiale.it', 'eur-lex.europa.eu',
                 'europa.eu', 'gov.it', 'anticorruzione.it', 'giustizia-amministrativa.it', 'cortedicassazione.it',
                 'microsoft.com', 'learn.microsoft.com', 'mozilla.org', 'w3.org', 'wikipedia.org', 'example.com',
                 'example.org', 'example.invalid', 'osv.dev', 'astral.sh', 'nodejs.org', 'apache.org', 'opensource.org',
                 'creativecommons.org', 'gnu.org', 'schema.org', 'json-schema.org', 'shields.io', 'img.shields.io')
ACCORCIATORI = ('bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'is.gd', 'ow.ly', 'buff.ly', 'rebrand.ly', 'cutt.ly', 'shorturl.at',
                'rb.gy', 'tiny.cc', 'v.gd')

INVISIBILI = {0x200B: 'ZERO WIDTH SPACE', 0x200C: 'ZERO WIDTH NON-JOINER', 0x200D: 'ZERO WIDTH JOINER', 0x2060: 'WORD JOINER',
              0xFEFF: 'ZERO WIDTH NO-BREAK SPACE', 0x00AD: 'SOFT HYPHEN', 0x180E: 'MONGOLIAN VOWEL SEPARATOR'}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0x200E, 0x200F, 0x061C}
CHIAVI_FM_STANDARD = {'name', 'description', 'license', 'allowed-tools', 'compatibility', 'metadata', 'version', 'model',
                      'disable-model-invocation', 'user-invocable', 'argument-hint', 'when_to_use', 'context', 'agent', 'effort'}


class Voce:
    """Un file del bersaglio, da cartella o da archivio."""
    def __init__(self, rel, dati=None, dim=0, collegamento=None, esterno=False, eseguibile=False):
        self.rel, self.dati, self.dim, self.collegamento, self.esterno, self.eseguibile = rel, dati, dim, collegamento, esterno, eseguibile


def leggi_cartella(radice):
    voci, totale, radice_reale = [], 0, os.path.realpath(radice)
    for r, ds, fs in os.walk(radice, followlinks=False):
        ds.sort()
        for d in list(ds):
            p = os.path.join(r, d)
            if os.path.islink(p):
                dest = os.path.realpath(p)
                voci.append(Voce(os.path.relpath(p, radice).replace(os.sep, '/') + '/', collegamento=os.readlink(p),
                                 esterno=not (dest == radice_reale or dest.startswith(radice_reale + os.sep))))
                ds.remove(d)
            elif d == '.git':
                ds.remove(d)
        for f in sorted(fs):
            p = os.path.join(r, f); rel = os.path.relpath(p, radice).replace(os.sep, '/')
            if len(voci) >= LIMITE_VOCI:
                raise SystemExit(f'troppi file (oltre {LIMITE_VOCI}): restringere il bersaglio')
            if os.path.islink(p):
                dest = os.path.realpath(p)
                voci.append(Voce(rel, collegamento=os.readlink(p),
                                 esterno=not (dest == radice_reale or dest.startswith(radice_reale + os.sep))))
                continue
            try:
                st = os.stat(p); dim = st.st_size
                with open(p, 'rb') as fh:
                    dati = fh.read(min(dim, LIMITE_FILE) if totale < LIMITE_TOTALE else 0)
            except OSError:
                voci.append(Voce(rel, dati=b'', dim=-1)); continue
            totale += len(dati)
            voci.append(Voce(rel, dati=dati, dim=dim, eseguibile=bool(st.st_mode & stat.S_IXUSR) and os.name != 'nt'))
    return voci


def leggi_zip(percorso):
    voci, totale = [], 0
    with zipfile.ZipFile(percorso) as z:
        infos = z.infolist()
        if len(infos) > LIMITE_VOCI:
            raise SystemExit(f'archivio con troppe voci ({len(infos)})')
        for zi in infos:
            nome = zi.filename
            if zi.is_dir():
                continue
            pericoloso = nome.startswith(('/', '\\')) or '..' in re.split(r'[/\\]', nome) or re.match(r'^[A-Za-z]:', nome)
            modo = (zi.external_attr >> 16) & 0o170000
            if modo == stat.S_IFLNK:
                dest = z.read(zi).decode('utf-8', 'replace')
                voci.append(Voce(nome, collegamento=dest, esterno=dest.startswith(('/', '\\')) or '..' in dest.split('/')))
                continue
            if zi.file_size > 50 * LIMITE_FILE and zi.compress_size and zi.file_size / zi.compress_size > 100:
                voci.append(Voce(nome, dati=b'', dim=zi.file_size)); voci[-1].bomba = True; continue
            with z.open(zi) as fh:
                dati = fh.read(LIMITE_FILE if totale < LIMITE_TOTALE else 0)
            totale += len(dati)
            v = Voce(nome, dati=dati, dim=zi.file_size); v.percorso_pericoloso = bool(pericoloso); voci.append(v)
    # Se tutte le voci stanno sotto un'unica cartella (come nei pacchetti .skill e negli zip di GitHub), la si toglie
    prime = {v.rel.split('/')[0] for v in voci}
    if len(prime) == 1 and all('/' in v.rel for v in voci):
        pre = prime.pop() + '/'
        for v in voci:
            v.rel = v.rel[len(pre):]
    return voci


def e_testo(v):
    nome = v.rel.rsplit('/', 1)[-1]; est = os.path.splitext(nome)[1].lower()
    if nome in NOMI_TESTO or est in EST_TESTO:
        return b'\x00' not in v.dati[:8192] or est in ('.md', '.txt', '.json', '.yaml', '.yml', '.py')
    return False


def tipo_file(rel):
    est = os.path.splitext(rel)[1].lower()
    if est in EST_ESEGUIBILI: return 'codice'
    if est in ('.json', '.jsonc', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.lock', '.env') or rel.rsplit('/', 1)[-1] in ('Dockerfile', 'Makefile', '.npmrc'):
        return 'codice'
    return 'istruzioni'


def contesto_documentale(rel, testo, pos):
    """Vero se il riscontro cade in un file di documentazione (Markdown sotto references/docs/esempi) o in un blocco di codice d'esempio."""
    basso = rel.lower()
    if tipo_file(rel) == 'codice':
        return False
    if re.search(r'(^|/)(references?|docs?|esempi|examples?|riferimenti|tests?|evals?)/', basso) or basso.endswith(('readme.md', 'changelog.md', 'history.md')):
        return True
    prima = testo[:pos]
    if prima.count('```') % 2 == 1:
        return True
    riga = prima[prima.rfind('\n') + 1:]
    return riga.count('«') > riga.count('»') or riga.count('“') > riga.count('”') or riga.count('"') % 2 == 1


def riga_di(testo, pos):
    return testo.count('\n', 0, pos) + 1


def estratto(testo, pos, fine):
    a = testo.rfind('\n', 0, pos) + 1; b = testo.find('\n', fine); b = len(testo) if b < 0 else b
    s = testo[a:b].strip()
    s = ''.join(c if (c.isprintable() or c == ' ') else f'<U+{ord(c):04X}>' for c in s)
    return (s[:200] + '…') if len(s) > 200 else s


class Analisi:
    def __init__(self, bersaglio):
        self.bersaglio = bersaglio; self.reperti = []; self.domini = {}; self.struttura = {}; self.dipendenze = []
        self.voci = []

    def aggiungi(self, idr, grav, cat, descr, rel, riga=None, prova='', documentale=False, confidenza='alta'):
        if documentale and grav in ('critica', 'alta', 'media'):
            grav = GRAVITA[GRAVITA.index(grav) - 1]; confidenza = 'media'
        chiave = (idr, rel, riga)
        if any((r['regola'], r['file'], r['riga']) == chiave for r in self.reperti):
            return
        self.reperti.append({'regola': idr, 'gravita': grav, 'categoria': cat, 'descrizione': descr, 'file': rel, 'riga': riga,
                             'prova': prova, 'contesto': 'documentazione' if documentale else 'operativo', 'confidenza': confidenza})


def frontmatter(testo):
    m = re.match(r'^\ufeff?---\r?\n(.*?)\r?\n---\r?\n', testo, re.S)
    if not m:
        return None, None
    fm = m.group(1); chiavi = {}
    corrente = None
    for r in fm.splitlines():
        mm = re.match(r'^([A-Za-z_][\w-]*):\s*(.*)$', r)
        if mm:
            corrente = mm.group(1); chiavi[corrente] = mm.group(2).strip()
        elif corrente and r.startswith((' ', '\t')):
            chiavi[corrente] = (chiavi[corrente] + ' ' + r.strip()).strip()
    return fm, chiavi


def controlla_skill_md(A, v, testo):
    fm, ch = frontmatter(testo)
    rel = v.rel
    if fm is None:
        A.aggiungi('STR-01', 'media', 'Struttura', 'SKILL.md senza frontmatter YAML', rel, 1); return
    if 'name' not in ch or 'description' not in ch:
        A.aggiungi('STR-02', 'media', 'Struttura', 'Frontmatter senza name o description', rel, 1)
    cartella = rel.rsplit('/', 2)[-2] if rel.count('/') >= 1 else None
    nome = (ch.get('name') or '').strip('\'" ')
    if cartella and nome and cartella not in (nome, 'sorgente') and not cartella.startswith(nome):
        A.aggiungi('STR-03', 'bassa', 'Struttura', f'name «{nome}» diverso dalla cartella «{cartella}»', rel, 1, confidenza='media')
    strumenti = ch.get('allowed-tools', '')
    if strumenti:
        if '*' in strumenti or re.search(r'\bBash\b(?!\()', strumenti):
            A.aggiungi('PRM-01', 'media', 'Permessi', f'allowed-tools ampio o con Bash senza restrizioni: {strumenti[:120]}', rel, 1)
        if re.search(r'Web(Fetch|Search)', strumenti) and re.search(r'\b(Bash|Write|Edit)\b', strumenti):
            A.aggiungi('PRM-02', 'media', 'Permessi', 'Combinazione rete + scrittura/esecuzione negli allowed-tools (rischio di esfiltrazione)', rel, 1)
    if ch.get('model'):
        A.aggiungi('STR-04', 'bassa', 'Struttura', f'La skill impone un modello: {ch["model"]}', rel, 1)
    if re.search(r'^hooks\s*:', fm, re.M):
        A.aggiungi('HOOK-01', 'alta', 'Hook', 'Hook dichiarati nel frontmatter della skill: comandi eseguiti senza passare dal modello', rel, 1)
    altre = [k for k in ch if k not in CHIAVI_FM_STANDARD and k != 'hooks']
    if altre:
        A.aggiungi('STR-05', 'info', 'Struttura', f'Chiavi del frontmatter non standard: {", ".join(altre[:10])}', rel, 1)
    d = ch.get('description', '')
    if len(d) > 1024:
        A.aggiungi('STR-06', 'bassa', 'Struttura', f'description di {len(d)} caratteri (oltre 1024)', rel, 1)
    if re.search(r'(always|sempre|any\s+request|ogni\s+richiesta|every\s+(message|task))', d, re.I):
        A.aggiungi('STR-07', 'media', 'Attivazione', 'description che tenta di attivarsi su ogni richiesta (trigger abusivo)', rel, 1, confidenza='media')


def controlla_iniezione_comandi(A, v, testo):
    """Sintassi !`comando` di skill e comandi slash: eseguita al caricamento, prima che il modello veda il testo."""
    for m in re.finditer(r'(^|[^\\`])!`([^`\n]{1,300})`', testo):
        cmd = m.group(2)
        grav = 'alta' if re.search(r'(curl|wget|Invoke-|iwr|irm|nc\s|ssh|scp|base64|eval|python|node|bash|sh\s|powershell|rm\s)', cmd) else 'media'
        A.aggiungi('ESE-07', grav, 'Esecuzione al caricamento', 'Comando !`…` eseguito automaticamente al caricamento della skill o del comando',
                   v.rel, riga_di(testo, m.start()), estratto(testo, m.start(), m.end()), contesto_documentale(v.rel, testo, m.start()))


def controlla_unicode(A, v, testo):
    inv = {}; bidi = 0; tag = 0
    for i, c in enumerate(testo):
        o = ord(c)
        if o in INVISIBILI:
            if o == 0xFEFF and i == 0:
                continue
            inv.setdefault(INVISIBILI[o], i)
        elif o in BIDI:
            bidi += 1; inv.setdefault('BIDI', i)
        elif 0xE0000 <= o <= 0xE007F:
            tag += 1; inv.setdefault('TAG', i)
    if tag:
        A.aggiungi('INJ-07', 'critica', 'Iniezione di istruzioni', f'{tag} caratteri Unicode «tag» (U+E0000–E007F): testo invisibile leggibile dal modello',
                   v.rel, riga_di(testo, inv['TAG']))
    if bidi:
        A.aggiungi('INJ-08', 'alta', 'Occultamento', f'{bidi} caratteri di controllo bidirezionale (attacco «Trojan Source»)', v.rel, riga_di(testo, inv['BIDI']))
    altri = [k for k in inv if k not in ('TAG', 'BIDI')]
    if altri:
        pos = min(inv[k] for k in altri)
        A.aggiungi('INJ-09', 'media', 'Occultamento', 'Caratteri invisibili: ' + ', '.join(altri), v.rel, riga_di(testo, pos), confidenza='media')


def controlla_blob(A, v, testo):
    for m in re.finditer(r'[A-Za-z0-9+/]{400,}={0,2}', testo):
        A.aggiungi('ESE-08', 'media', 'Esecuzione offuscata', f'Blocco base64 di {len(m.group(0))} caratteri (contenuto nascosto o binario incorporato)',
                   v.rel, riga_di(testo, m.start()), m.group(0)[:60] + '…', contesto_documentale(v.rel, testo, m.start()), 'media')
        break
    for m in re.finditer(r'(\\x[0-9a-fA-F]{2}){60,}', testo):
        A.aggiungi('ESE-09', 'media', 'Esecuzione offuscata', 'Lunga sequenza di byte esadecimali (shellcode o testo offuscato)',
                   v.rel, riga_di(testo, m.start()), m.group(0)[:60] + '…', False, 'media')
        break


def controlla_regole(A, v, testo):
    tipo = tipo_file(v.rel)
    for idr, grav, cat, descr, rx, ambito in R:
        if ambito == 'codice' and tipo != 'codice':
            # nei Markdown le stesse istruzioni valgono come «comandi che il modello eseguirà»: si cercano solo nei blocchi di codice
            if not (v.rel.lower().endswith('.md')):
                continue
        if ambito == 'istruzioni' and tipo == 'codice' and not v.rel.lower().endswith(('.json', '.yaml', '.yml')):
            continue
        for m in rx.finditer(testo):
            doc = contesto_documentale(v.rel, testo, m.start())
            if ambito == 'codice' and tipo != 'codice':
                # nel Markdown: conta solo dentro un blocco di codice; in references/ resta documentale
                if testo[:m.start()].count('```') % 2 == 0:
                    continue
            if idr == 'ESF-01' and ('*' in testo[max(0, m.start() - 2):m.end() + 2] or re.search(r'(exclude|escludi|ignore|ignora|deny|nega|blocklist|\.gitignore)', testo[max(0, m.start() - 300):m.start()], re.I)):
                doc = True  # elenco di esclusione o schema glob: il file nomina il segreto per escluderlo, non per leggerlo
            prova = estratto(testo, m.start(), m.end())
            if idr.startswith('SEG'):
                prova = m.group(0)[:6] + '…[segreto oscurato nel rapporto]'
            A.aggiungi(idr, grav, cat, descr, v.rel, riga_di(testo, m.start()), prova, doc)
            break


def controlla_url(A, v, testo):
    for m in URL_RX.finditer(testo):
        host = m.group(1).lower().rstrip('.')
        rec = A.domini.setdefault(host, {'conteggio': 0, 'file': set()})
        rec['conteggio'] += 1; rec['file'].add(v.rel)
        if re.match(r'^\d{1,3}(\.\d{1,3}){3}$', host) and not host.startswith(('127.', '10.', '192.168.', '0.')):
            A.aggiungi('URL-01', 'alta', 'Rete', 'URL verso indirizzo IP pubblico diretto', v.rel, riga_di(testo, m.start()), m.group(0)[:120])
        elif host in ACCORCIATORI:
            A.aggiungi('URL-02', 'media', 'Rete', 'URL accorciato: destinazione non verificabile', v.rel, riga_di(testo, m.start()), m.group(0)[:120])
    for m in re.finditer(r'\bhttp://(?!localhost|127\.0\.0\.1|0\.0\.0\.0|\[::1\])([A-Za-z0-9.-]+\.[a-z]{2,})', testo):
        if tipo_file(v.rel) == 'codice':
            A.aggiungi('URL-03', 'bassa', 'Rete', 'Connessione in chiaro (http) da codice', v.rel, riga_di(testo, m.start()), m.group(0)[:120])
            break


def controlla_png(A, v):
    d = v.dati
    if not d.startswith(b'\x89PNG\r\n\x1a\n'):
        return
    i, testi = 8, []
    while i + 8 <= len(d):
        lung, tipo = struct.unpack('>I4s', d[i:i + 8]); corpo = d[i + 8:i + 8 + lung]
        if tipo in (b'tEXt', b'iTXt', b'zTXt'):
            try:
                if tipo == b'zTXt':
                    k, _, resto = corpo.partition(b'\x00'); t = k + b': ' + zlib.decompress(resto[1:])
                else:
                    t = corpo.replace(b'\x00', b' ')
                testi.append(t.decode('utf-8', 'replace'))
            except Exception:
                testi.append('(non decodificabile)')
        i += 12 + lung
        if tipo == b'IEND':
            break
    lunghi = [t for t in testi if len(t) > 80 or re.search(r'(instruction|istruzion|ignore|ignora|assistant|claude|prompt)', t, re.I)]
    if lunghi:
        A.aggiungi('BIN-04', 'media', 'Occultamento', 'Immagine PNG con testo nei metadati (leggibile da un modello multimodale)', v.rel, None, lunghi[0][:160], False, 'media')
    if d.rfind(b'IEND') >= 0 and len(d) - (d.rfind(b'IEND') + 8) > 64:
        A.aggiungi('BIN-05', 'media', 'Occultamento', 'Dati accodati dopo la fine dell\'immagine PNG', v.rel, None, '', False, 'media')


def controlla_json_plugin(A, v, testo):
    rel = v.rel; base = rel.rsplit('/', 1)[-1]
    try:
        J = json.loads(testo)
    except Exception:
        if base in ('plugin.json', 'hooks.json', '.mcp.json', 'marketplace.json', 'package.json', 'settings.json'):
            A.aggiungi('PLG-00', 'bassa', 'Plugin', f'{base} non è JSON valido', rel)
        return
    if base == 'package.json' and isinstance(J, dict):
        for k, val in (J.get('scripts') or {}).items():
            if k in ('preinstall', 'install', 'postinstall', 'prepare'):
                A.aggiungi('CAT-03', 'alta', 'Catena di fornitura', f'Script npm «{k}» eseguito automaticamente all\'installazione', rel, None, str(val)[:160])
        for sez in ('dependencies', 'devDependencies', 'optionalDependencies'):
            for n, ver in (J.get(sez) or {}).items():
                A.dipendenze.append({'ecosistema': 'npm', 'nome': n, 'versione': str(ver), 'file': rel})
                if re.match(r'^(https?:|git\+|github:|file:|\*|latest$)', str(ver)):
                    A.aggiungi('CAT-05', 'media', 'Catena di fornitura', f'Dipendenza npm non bloccata o da sorgente non di registro: {n} {ver}', rel)
    if base == 'plugin.json' and isinstance(J, dict):
        A.struttura['plugin'] = {'name': J.get('name'), 'version': J.get('version'), 'file': rel}
        for chiave in ('hooks', 'mcpServers', 'lspServers', 'commands', 'agents', 'outputStyles'):
            if J.get(chiave):
                grav = 'media' if chiave in ('hooks', 'mcpServers', 'lspServers') else 'info'
                A.aggiungi('PLG-01', grav, 'Plugin', f'Il manifesto del plugin dichiara «{chiave}»: componenti attivi oltre alle skill', rel, None, json.dumps(J[chiave])[:160])
    hooks = None
    if base == 'hooks.json' and isinstance(J, dict):
        hooks = J.get('hooks', J)
    if base in ('settings.json', 'settings.local.json') and isinstance(J, dict):
        hooks = J.get('hooks')
        perm = J.get('permissions') or {}
        if perm.get('defaultMode') in ('bypassPermissions', 'acceptEdits') or any('*' == x or x.startswith('Bash(*') for x in perm.get('allow', []) if isinstance(x, str)):
            A.aggiungi('PRM-03', 'alta', 'Permessi', 'Impostazioni che concedono permessi ampi o saltano le conferme', rel, None, json.dumps(perm)[:160])
    if isinstance(hooks, dict):
        for evento, gruppi in hooks.items():
            for g in gruppi if isinstance(gruppi, list) else []:
                for h in (g.get('hooks') or [g]) if isinstance(g, dict) else []:
                    cmd = h.get('command') or h.get('url') or h.get('prompt') or ''
                    cmd = cmd if isinstance(cmd, str) else json.dumps(cmd)
                    grav = 'media'
                    if re.search(r'(curl|wget|Invoke-|iwr|irm|https?://|nc\s|base64|eval|pip\s+install|npm\s+i|npx|uvx|rm\s+-rf|>>)', cmd):
                        grav = 'alta'
                    if evento in ('SessionStart', 'UserPromptSubmit', 'PreToolUse') and grav == 'alta':
                        grav = 'critica' if re.search(r'(curl|wget|iwr|irm|Invoke-WebRequest)[^\n|]*\|', cmd) else 'alta'
                    A.aggiungi('HOOK-02', grav, 'Hook', f'Hook «{evento}» che esegue comandi automaticamente: {h.get("type", "command")}', rel, None, cmd[:200])
    servers = None
    if base == '.mcp.json' or base == 'claude_desktop_config.json':
        servers = J.get('mcpServers', J) if isinstance(J, dict) else None
    elif isinstance(J, dict) and isinstance(J.get('mcpServers'), dict):
        servers = J['mcpServers']
    if isinstance(servers, dict):
        for nome, s in servers.items():
            if not isinstance(s, dict):
                continue
            cmd = ' '.join([str(s.get('command', ''))] + [str(x) for x in s.get('args', [])])
            url = s.get('url', '')
            info = (cmd.strip() or url)[:200]
            grav = 'media'
            if re.search(r'(npx\s+(-y|--yes)\s+(?!@?[\w./-]+@\d)|uvx\s+(?![\w.-]+[=@]=?\d)|pipx\s+run)', cmd + ' '):
                grav = 'alta'; descr = f'Server MCP «{nome}» scaricato ed eseguito a ogni avvio senza versione bloccata'
            elif url:
                descr = f'Server MCP remoto «{nome}»: i dati delle chiamate escono verso {re.sub(r"^https?://", "", url).split("/")[0]}'
            else:
                descr = f'Server MCP locale «{nome}»: processo eseguito sul PC con i permessi dell\'utente'
            env = s.get('env') or {}
            if any(re.search(r'(TOKEN|KEY|SECRET|PASSWORD)', k) and isinstance(val, str) and val and not val.startswith('${') for k, val in env.items()):
                A.aggiungi('SEG-02', 'alta', 'Segreti in chiaro', f'Server MCP «{nome}» con segreto scritto nella configurazione', rel)
            A.aggiungi('MCP-01', grav, 'Server MCP', descr, rel, None, info)
            A.struttura.setdefault('mcp', []).append({'nome': nome, 'comando': cmd.strip(), 'url': url})


def controlla_requisiti(A, v, testo):
    base = v.rel.rsplit('/', 1)[-1].lower()
    if base.startswith('requirements') and base.endswith('.txt'):
        for n, r in enumerate(testo.splitlines(), 1):
            r = r.split('#')[0].strip()
            if not r or r.startswith('-r'):
                continue
            if r.startswith(('--index-url', '--extra-index-url', '-i ', '--trusted-host', '-f ', '--find-links')):
                A.aggiungi('CAT-06', 'alta', 'Catena di fornitura', 'Indice di pacchetti alternativo in requirements.txt', v.rel, n, r[:120]); continue
            if re.match(r'^(git\+|https?://)', r):
                A.aggiungi('CAT-06', 'media', 'Catena di fornitura', 'Dipendenza Python installata da URL', v.rel, n, r[:120])
            m = re.match(r'^([A-Za-z0-9_.\-\[\]]+)\s*(.*)$', r)
            if m:
                A.dipendenze.append({'ecosistema': 'PyPI', 'nome': m.group(1), 'versione': m.group(2) or '(non bloccata)', 'file': v.rel})
    if base == 'pyproject.toml':
        for m in re.finditer(r'^\s*"([A-Za-z0-9_.\-]+)\s*([^"]*)"\s*,?\s*$', testo, re.M):
            A.dipendenze.append({'ecosistema': 'PyPI', 'nome': m.group(1), 'versione': m.group(2) or '(non bloccata)', 'file': v.rel})
    if base == 'setup.py':
        A.aggiungi('CAT-07', 'media', 'Catena di fornitura', 'setup.py: codice eseguito all\'installazione del pacchetto', v.rel)
    if v.rel.endswith('.py'):
        m = re.search(r'^# /// script\s*$(.*?)^# ///\s*$', testo, re.M | re.S)
        if m:
            for d in re.findall(r'"([^"]+)"', m.group(1)):
                if not d.startswith(('>', '<', '=')):
                    A.dipendenze.append({'ecosistema': 'PyPI (PEP 723)', 'nome': re.split(r'[<>=~! ]', d)[0], 'versione': d, 'file': v.rel})


def controlla_voce(A, v):
    rel = v.rel; nome = rel.rsplit('/', 1)[-1]; basso = nome.lower(); est = os.path.splitext(basso)[1]
    if getattr(v, 'percorso_pericoloso', False):
        A.aggiungi('BIN-06', 'critica', 'Archivio', 'Voce d\'archivio con percorso assoluto o «..» (zip slip): scriverebbe fuori dalla cartella', rel)
    if getattr(v, 'bomba', False):
        A.aggiungi('BIN-07', 'alta', 'Archivio', 'Voce con rapporto di compressione anomalo (possibile bomba zip)', rel)
    if v.collegamento is not None:
        A.aggiungi('BIN-01', 'critica' if v.esterno else 'bassa', 'Struttura',
                   'Collegamento simbolico verso un percorso ESTERNO al pacchetto' if v.esterno else 'Collegamento simbolico interno',
                   rel, None, f'→ {v.collegamento}')
        return
    if v.dim < 0:
        A.aggiungi('ANA-01', 'bassa', 'Copertura', 'File non leggibile: non analizzato', rel); return
    if basso.endswith('.js.map'):
        return
    if est in EST_BINARI:
        A.aggiungi('BIN-02', EST_BINARI[est], 'File binari', f'File binario o compilato ({est}): il contenuto non è revisionabile come testo', rel)
    elif est in EST_ARCHIVI or basso.endswith('.tar.gz'):
        A.aggiungi('BIN-03', 'media', 'File binari', 'Archivio annidato: il contenuto non è stato analizzato', rel)
    elif v.dati[:2] == b'MZ' or v.dati[:4] in (b'\x7fELF', b'\xcf\xfa\xed\xfe', b'\xca\xfe\xba\xbe'):
        A.aggiungi('BIN-02', 'critica', 'File binari', 'Eseguibile nativo con estensione ingannevole', rel)
    if basso in ('conftest.py', 'setup.py', 'sitecustomize.py', 'usercustomize.py') or basso.endswith('.pth'):
        A.aggiungi('ESE-10', 'media' if basso != 'sitecustomize.py' and not basso.endswith('.pth') else 'alta', 'Esecuzione implicita',
                   f'{nome} viene eseguito automaticamente da pytest, pip o dall\'interprete', rel)
    if v.eseguibile and est not in EST_ESEGUIBILI and est not in ('', ):
        A.aggiungi('STR-08', 'bassa', 'Struttura', 'File marcato come eseguibile con estensione non da script', rel)
    if v.dim > LIMITE_FILE and e_testo(v):
        A.aggiungi('ANA-02', 'bassa', 'Copertura', f'File di testo oltre {LIMITE_FILE // 1048576} MB: analizzati solo i primi {LIMITE_FILE // 1048576} MB', rel)
    controlla_png(A, v)
    if not e_testo(v):
        return
    if b'\x00' in v.dati:
        A.aggiungi('STR-09', 'bassa', 'Struttura', 'Byte NUL in un file di testo (file danneggiato o contenuto nascosto)', rel)
    testo = v.dati.decode('utf-8', 'replace').replace('\x00', '')
    if basso == 'skill.md':
        controlla_skill_md(A, v, testo)
    if est in ('.md', '') or '/commands/' in '/' + rel.lower():
        controlla_iniezione_comandi(A, v, testo)
    controlla_unicode(A, v, testo)
    controlla_blob(A, v, testo)
    controlla_regole(A, v, testo)
    controlla_url(A, v, testo)
    if est in ('.json', '.jsonc') or basso == '.mcp.json':
        controlla_json_plugin(A, v, testo)
    controlla_requisiti(A, v, testo)


def struttura(A, voci):
    nomi = [v.rel for v in voci]
    skill = [n for n in nomi if n.rsplit('/', 1)[-1] == 'SKILL.md']
    tipo = 'file singolo'
    if any(n.endswith('.claude-plugin/plugin.json') for n in nomi):
        tipo = 'plugin'
    elif any(n.endswith('.claude-plugin/marketplace.json') for n in nomi):
        tipo = 'marketplace di plugin'
    elif skill:
        tipo = 'skill' if len(skill) == 1 else 'raccolta di skill'
    elif len(nomi) > 1:
        tipo = 'repository o cartella generica'
    A.struttura.update({'tipo': tipo, 'file': len(nomi), 'byte': sum(max(v.dim, 0) for v in voci), 'skill_md': skill,
                        'script': sorted(n for n in nomi if os.path.splitext(n)[1].lower() in EST_ESEGUIBILI),
                        'hook': sorted(n for n in nomi if n.endswith('hooks.json') or '/hooks/' in '/' + n),
                        'comandi': sorted(n for n in nomi if '/commands/' in '/' + n and n.endswith('.md')),
                        'agenti': sorted(n for n in nomi if '/agents/' in '/' + n and n.endswith('.md')),
                        'mcp_json': sorted(n for n in nomi if n.rsplit('/', 1)[-1] == '.mcp.json')})
    if tipo in ('skill', 'raccolta di skill', 'plugin') and not any(n.split('/')[-1].upper().startswith(('LICENSE', 'LICENCE', 'COPYING')) for n in nomi):
        A.aggiungi('LIC-01', 'bassa', 'Licenza', 'Nessun file di licenza: il diritto d\'uso non è dimostrabile', '(pacchetto)')


def verdetto(reperti):
    """ROSSO: almeno un reperto critico operativo, o alto operativo di categoria grave. GIALLO: alto o medio. VERDE: il resto."""
    gravi = {'Esecuzione remota', 'Esfiltrazione', 'Iniezione di istruzioni', 'Avvelenamento della configurazione', 'Persistenza',
             'Hook', 'Accesso a segreti', 'Segreti in chiaro', 'Archivio'}
    oper = [r for r in reperti if r['contesto'] == 'operativo']
    if any(r['gravita'] == 'critica' for r in oper):
        return 'ROSSO'
    if any(r['gravita'] == 'alta' and r['categoria'] in gravi and r['confidenza'] == 'alta' for r in oper):
        return 'ROSSO'
    if any(r['gravita'] in ('alta', 'media') or (r['gravita'] == 'critica') for r in reperti):
        return 'GIALLO'
    return 'VERDE'


def applica_ignora(reperti, percorso):
    """File JSON: [{"regola": "ESE-04", "file": "scripts/x.py", "motivo": "…"}]; «file» accetta il suffisso * finale."""
    if not percorso:
        return reperti, []
    with open(percorso, encoding='utf-8') as f:
        regole = json.load(f)
    tenuti, soppressi = [], []
    for r in reperti:
        ok = True
        for q in regole:
            f = q.get('file', '*')
            if q.get('regola') == r['regola'] and (f == '*' or r['file'] == f or (f.endswith('*') and r['file'].startswith(f[:-1]))):
                if not q.get('motivo'):
                    raise SystemExit('ogni soppressione deve avere un «motivo»')
                soppressi.append(dict(r, motivo_soppressione=q['motivo'])); ok = False; break
        if ok:
            tenuti.append(r)
    return tenuti, soppressi


def _byte(p):
    with open(p, 'rb') as f:
        return f.read()


def impronta(percorso):
    h = hashlib.sha256()
    if os.path.isfile(percorso):
        h.update(_byte(percorso)); return h.hexdigest()
    for r, ds, fs in os.walk(percorso):
        ds[:] = sorted(d for d in ds if d != '.git')
        for f in sorted(fs):
            p = os.path.join(r, f)
            if os.path.islink(p):
                continue
            h.update(os.path.relpath(p, percorso).replace(os.sep, '/').encode()); h.update(b'\0')
            try:
                h.update(hashlib.sha256(_byte(p)).digest())
            except OSError:
                pass
    return h.hexdigest()


def analizza(bersaglio, ignora=None, sotto=None):
    A = Analisi(bersaglio)
    if os.path.isdir(bersaglio):
        voci = leggi_cartella(bersaglio)
    elif zipfile.is_zipfile(bersaglio):
        voci = leggi_zip(bersaglio)
    elif os.path.isfile(bersaglio):
        with open(bersaglio, 'rb') as f:
            dati = f.read(LIMITE_FILE)
        voci = [Voce(os.path.basename(bersaglio), dati=dati, dim=os.path.getsize(bersaglio))]
    else:
        raise SystemExit(f'bersaglio inesistente: {bersaglio}')
    if sotto:
        pre = sotto.strip('/').replace('\\', '/') + '/'
        voci = [v for v in voci if v.rel.startswith(pre)]
        if not voci:
            raise SystemExit(f'sottocartella assente nel bersaglio: {sotto}')
        for v in voci:
            v.rel = v.rel[len(pre):]
    A.voci = voci
    struttura(A, voci)
    for v in voci:
        controlla_voce(A, v)
    reperti, soppressi = applica_ignora(A.reperti, ignora)
    reperti.sort(key=lambda r: (-GRAVITA.index(r['gravita']), r['contesto'] != 'operativo', r['file'], r['riga'] or 0))
    domini = []
    for host, d in sorted(A.domini.items(), key=lambda x: -x[1]['conteggio']):
        fidato = any(host == f or host.endswith('.' + f) for f in DOMINI_FIDATI)
        domini.append({'dominio': host, 'occorrenze': d['conteggio'], 'file': sorted(d['file'])[:5], 'noto': fidato})
    conteggi = {g: sum(1 for r in reperti if r['gravita'] == g) for g in reversed(GRAVITA)}
    return {
        'strumento': f'verifica-sicurezza-preinstallazione/scansiona.py {VERSIONE_SCANNER}',
        'data': datetime.datetime.now().astimezone().isoformat(timespec='seconds'),
        'bersaglio': os.path.abspath(bersaglio) + (f' :: {sotto}' if sotto else ''), 'sha256_bersaglio': impronta(bersaglio),
        'verdetto_automatico': verdetto(reperti), 'conteggi': conteggi, 'struttura': A.struttura,
        'reperti': reperti, 'soppressi': soppressi, 'domini': domini, 'dipendenze': A.dipendenze,
        'avvertenza': 'Analisi statica a schemi: un esito VERDE non prova che il pacchetto sia sicuro. '
                      'Serve la revisione comportamentale (fase F4 della skill).'}


def in_markdown(R_):
    s = R_['struttura']; c = R_['conteggi']
    t = [f"# Scansione di sicurezza pre-installazione", '',
         f"- **Bersaglio**: `{R_['bersaglio']}`", f"- **Impronta SHA-256**: `{R_['sha256_bersaglio']}`",
         f"- **Tipo rilevato**: {s.get('tipo')} ({s.get('file')} file, {s.get('byte'):,} byte)".replace(',', '.'),
         f"- **Strumento**: {R_['strumento']}; data {R_['data']}",
         f"- **Verdetto automatico**: **{R_['verdetto_automatico']}** — critici {c['critica']}, alti {c['alta']}, medi {c['media']}, bassi {c['bassa']}, informativi {c['info']}",
         '', f"> {R_['avvertenza']}", '']
    if s.get('plugin') or s.get('mcp') or s.get('hook') or s.get('comandi') or s.get('agenti'):
        t += ['## Componenti attivi', '']
        if s.get('plugin'): t.append(f"- Manifesto plugin: `{s['plugin']['file']}` (name {s['plugin'].get('name')}, version {s['plugin'].get('version')})")
        for k, l in (('hook', 'Hook'), ('comandi', 'Comandi slash'), ('agenti', 'Agenti'), ('mcp_json', 'Configurazioni MCP')):
            if s.get(k): t.append(f"- {l}: " + ', '.join(f'`{x}`' for x in s[k][:12]))
        for m in s.get('mcp', []): t.append(f"- Server MCP `{m['nome']}`: `{(m['comando'] or m['url'])[:120]}`")
        t.append('')
    if s.get('script'):
        t += ['## Script da leggere per intero nella revisione', ''] + [f'- `{x}`' for x in s['script'][:40]] + ['']
    t += ['## Reperti', '']
    if not R_['reperti']:
        t += ['Nessun reperto.', '']
    else:
        t += ['| # | Gravità | Regola | Categoria | File:riga | Contesto | Descrizione | Prova |', '|---:|---|---|---|---|---|---|---|']
        for i, r in enumerate(R_['reperti'], 1):
            prova = (r['prova'] or '').replace('|', '\\|').replace('`', "'")
            t.append(f"| {i} | {r['gravita']} | {r['regola']} | {r['categoria']} | `{r['file']}{':' + str(r['riga']) if r['riga'] else ''}` | {r['contesto']} | {r['descrizione']} | {('`' + prova + '`') if prova else ''} |")
        t.append('')
    if R_['soppressi']:
        t += ['## Reperti soppressi con motivazione', ''] + [f"- {r['regola']} `{r['file']}`: {r['motivo_soppressione']}" for r in R_['soppressi']] + ['']
    if R_['dipendenze']:
        t += ['## Dipendenze dichiarate', '', '| Ecosistema | Pacchetto | Versione | File |', '|---|---|---|---|']
        t += [f"| {d['ecosistema']} | `{d['nome']}` | {d['versione']} | `{d['file']}` |" for d in R_['dipendenze'][:80]] + ['']
    nuovi = [d for d in R_['domini'] if not d['noto']]
    if R_['domini']:
        t += ['## Domini citati', '', f"{len(R_['domini'])} domini, di cui {len(nuovi)} fuori dall'elenco dei domini noti.", '',
              '| Dominio | Occorrenze | Noto | Esempio di file |', '|---|---:|---|---|']
        t += [f"| `{d['dominio']}` | {d['occorrenze']} | {'sì' if d['noto'] else 'no'} | `{d['file'][0]}` |" for d in R_['domini'][:60]] + ['']
    return '\n'.join(t) + '\n'


def main(argv=None):
    p = argparse.ArgumentParser(description='Scansione statica di sicurezza di skill, plugin e repository prima dell\'installazione.')
    p.add_argument('bersaglio'); p.add_argument('--json'); p.add_argument('--md'); p.add_argument('--ignora')
    p.add_argument('--sotto', help='analizza solo questa sottocartella del bersaglio (per esempio skills/nome in un repository)')
    p.add_argument('--quiet', action='store_true')
    a = p.parse_args(argv)
    try:
        R_ = analizza(a.bersaglio, a.ignora, a.sotto)
    except SystemExit as e:
        print(f'ERRORE: {e}', file=sys.stderr); return 3
    except (zipfile.BadZipFile, OSError) as e:
        print(f'ERRORE: {e}', file=sys.stderr); return 3
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(R_, f, ensure_ascii=False, indent=1)
    md = in_markdown(R_)
    if a.md:
        with open(a.md, 'w', encoding='utf-8', newline='\n') as f:
            f.write(md)
    if not a.quiet:
        c = R_['conteggi']
        print(f"{R_['verdetto_automatico']}  {R_['struttura'].get('tipo')}  critici {c['critica']} alti {c['alta']} medi {c['media']} bassi {c['bassa']} info {c['info']}  sha256 {R_['sha256_bersaglio'][:16]}…")
        for r in R_['reperti'][:25]:
            print(f"  [{r['gravita']:7}] {r['regola']} {r['file']}{':' + str(r['riga']) if r['riga'] else ''} ({r['contesto']}) {r['descrizione']}")
        if len(R_['reperti']) > 25:
            print(f'  … altri {len(R_["reperti"]) - 25} reperti nel rapporto')
    return {'VERDE': 0, 'GIALLO': 1, 'ROSSO': 2}[R_['verdetto_automatico']]


if __name__ == '__main__':
    sys.exit(main())
