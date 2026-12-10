# -*- coding: utf-8 -*-
"""Acquisizione in quarantena di un pacchetto da analizzare, SENZA estrarlo e senza eseguirne nulla.

Uso:
    python3 -I acquisisci.py <sorgente> <cartella_quarantena>

<sorgente> può essere:
  - un URL GitHub: https://github.com/<proprietario>/<repo>[/tree/<ramo>[/<sottocartella>]]
  - un URL diretto a un archivio .zip o .skill (solo https)
  - un percorso locale a cartella, .zip o .skill (viene solo copiato o compresso, mai eseguito)

Risultato: <cartella_quarantena>/<nome>-<data>.zip e <nome>-<data>.json con URL, impronta SHA-256 e dimensione.
Per i repository privati imposta la variabile GITHUB_TOKEN (letta, mai stampata né salvata).
Usa solo la libreria standard. Non segue redirect verso schemi diversi da https.
"""
import sys, os, re, json, hashlib, zipfile, datetime, urllib.request, urllib.error, shutil

LIMITE = 300 * 1024 * 1024
GH = re.compile(r'^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/tree/([^/]+)(?:/(.+))?)?/?$')


class SoloHttps(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith('https://'):
            raise urllib.error.HTTPError(newurl, code, 'redirect non https rifiutato', headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def scarica(url, dest):
    req = urllib.request.Request(url, headers={'User-Agent': 'verifica-sicurezza-preinstallazione/1.0'})
    tok = os.environ.get('GITHUB_TOKEN')
    if tok and re.match(r'^https://(api\.github\.com|codeload\.github\.com|github\.com)/', url):
        req.add_header('Authorization', f'Bearer {tok}')
    apri = urllib.request.build_opener(SoloHttps)
    h, n = hashlib.sha256(), 0
    with apri.open(req, timeout=60) as r, open(dest, 'wb') as f:
        while True:
            b = r.read(1 << 16)
            if not b:
                break
            n += len(b)
            if n > LIMITE:
                raise SystemExit(f'download oltre {LIMITE // 1048576} MB: interrotto')
            h.update(b); f.write(b)
    return h.hexdigest(), n


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 16), b''):
            h.update(b)
    return h.hexdigest()


def zip_cartella(src, dest):
    with zipfile.ZipFile(dest, 'w', zipfile.ZIP_DEFLATED) as z:
        for r, ds, fs in os.walk(src, followlinks=False):
            ds[:] = sorted(d for d in ds if d != '.git' and not os.path.islink(os.path.join(r, d)))
            for f in sorted(fs):
                p = os.path.join(r, f); rel = os.path.relpath(p, src).replace(os.sep, '/')
                if os.path.islink(p):
                    zi = zipfile.ZipInfo(rel); zi.external_attr = (0o120777 << 16)
                    z.writestr(zi, os.readlink(p))
                else:
                    z.write(p, rel)


def main(argv):
    if len(argv) != 2:
        print(__doc__); return 3
    sorgente, quar = argv
    os.makedirs(quar, exist_ok=True)
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    meta = {'sorgente': sorgente, 'data': datetime.datetime.now().astimezone().isoformat(timespec='seconds')}
    m = GH.match(sorgente)
    try:
        if m:
            prop, repo, ramo, sotto = m.groups()
            nome = f'{prop}_{repo}' + (f'_{sotto.replace("/", "_")}' if sotto else '')
            dest = os.path.join(quar, f'{nome}-{stamp}.zip')
            rami = [ramo] if ramo else ['main', 'master']
            url_prova = []
            for rr in rami:
                url_prova += [(f'https://codeload.github.com/{prop}/{repo}/zip/refs/heads/{rr}', rr),
                              (f'https://codeload.github.com/{prop}/{repo}/zip/{rr}', rr),
                              (f'https://api.github.com/repos/{prop}/{repo}/zipball/{rr}', rr)]
            ultimo = None
            for url, rr in url_prova:
                try:
                    sha, n = scarica(url, dest); meta.update(url=url, ramo=rr); break
                except (urllib.error.HTTPError, urllib.error.URLError) as e:
                    ultimo = e
            else:
                if os.path.exists(dest):
                    os.remove(dest)
                raise SystemExit(f'download non riuscito ({ultimo}); per un repository privato impostare GITHUB_TOKEN')
            meta['sottocartella'] = sotto or ''
        elif sorgente.startswith('https://'):
            nome = re.sub(r'[^A-Za-z0-9_.-]', '_', sorgente.rsplit('/', 1)[-1])[:80] or 'pacchetto'
            dest = os.path.join(quar, f'{os.path.splitext(nome)[0]}-{stamp}.zip')
            sha, n = scarica(sorgente, dest); meta['url'] = sorgente
            if not zipfile.is_zipfile(dest):
                meta['avviso'] = 'il file scaricato non è uno zip: analizzarlo come file singolo'
        elif sorgente.startswith('http://'):
            raise SystemExit('URL http in chiaro rifiutato: usare https')
        elif os.path.isdir(sorgente):
            nome = os.path.basename(os.path.normpath(sorgente))
            dest = os.path.join(quar, f'{nome}-{stamp}.zip'); zip_cartella(sorgente, dest)
            sha, n = sha_file(dest), os.path.getsize(dest)
        elif os.path.isfile(sorgente):
            nome = os.path.splitext(os.path.basename(sorgente))[0]
            dest = os.path.join(quar, f'{nome}-{stamp}{os.path.splitext(sorgente)[1] or ".bin"}'); shutil.copyfile(sorgente, dest)
            sha, n = sha_file(dest), os.path.getsize(dest)
        else:
            raise SystemExit(f'sorgente non riconosciuta: {sorgente}')
    except (urllib.error.URLError, OSError) as e:
        print(f'ERRORE: {e}', file=sys.stderr); return 3
    except SystemExit as e:
        print(f'ERRORE: {e}', file=sys.stderr); return 3
    meta.update(file=os.path.abspath(dest), sha256=sha, byte=n)
    with open(os.path.splitext(dest)[0] + '.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps(meta, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
