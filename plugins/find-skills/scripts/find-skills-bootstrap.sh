#!/usr/bin/env bash
# find-skills-bootstrap.sh - Preparazione automatica dell'ambiente per la skill "find-skills" (Cowork).
#
# Titolo:          Script di preparazione automatica dell'ambiente (Linux, macOS)
# Versione:        1.0
# Data:            2026-12-06
# Autori:          Adattamento Cowork redatto con Claude per DLG
# Hash:            SHA-256 registrato in MANIFEST.md
# Classificazione: USO INTERNO
#
# Che cosa fa, senza chiedere conferme e senza privilegi di amministratore:
#   1. Node.js - verifica che la versione soddisfi il requisito del pacchetto "skills"
#                (>=22.20.0); se manca o non e' adeguata scarica la distribuzione
#                ufficiale da nodejs.org, ne verifica lo SHA-256 e la installa nella
#                cartella privata.
#   2. skills  - installa il pacchetto npm "skills" (la riga di comando di skills.sh)
#                nella cartella privata; se e' gia' presente lo confronta con l'ultima
#                versione pubblicata e lo aggiorna.
#   3. Verifica la presenza di git e python3, usati dallo strumento di conversione,
#      e la raggiungibilita' di skills.sh e github.com.
#   4. Scrive env.sh nella cartella privata e stampa un riepilogo CHIAVE=valore.
#
# Non modifica la configurazione di alcuna applicazione, non scrive fuori dalla
# cartella privata, non usa sudo e non installa ne' esegue alcuna skill di terzi.
#
# Uso:
#   bash find-skills-bootstrap.sh [--check] [--no-update] [--telemetry]
#                                 [--force-local-node] [--home DIR]
#
#   --check             Sola verifica: riferisce lo stato e non installa nulla.
#   --no-update         Non aggiorna il pacchetto skills se una versione e' gia' installata.
#   --telemetry         Non disattiva la telemetria anonima della riga di comando skills
#                       (predefinito: env.sh imposta DISABLE_TELEMETRY=1, che secondo la
#                       documentazione di origine disattiva anche le richieste di
#                       verifica di sicurezza a skills.sh).
#   --force-local-node  Ignora il Node.js di sistema e usa quello della cartella privata.
#   --home DIR          Cartella privata (predefinita: $FIND_SKILLS_COWORK_HOME oppure
#                       ${XDG_DATA_HOME:-$HOME/.local/share}/find-skills-cowork).
#
# Codici di uscita: 0 ambiente pronto; 1 errore di uso; 2 ambiente non pronto
# (dettagli nel riepilogo); 3 con --check, ambiente non pronto o non aggiornato.

set -u

MODE=install
NO_UPDATE=0
TELEMETRY=0
FORCE_LOCAL_NODE=0
HOME_DIR="${FIND_SKILLS_COWORK_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/find-skills-cowork}"

while [ $# -gt 0 ]; do
  case "$1" in
    --check) MODE=check ;;
    --no-update) NO_UPDATE=1 ;;
    --telemetry) TELEMETRY=1 ;;
    --force-local-node) FORCE_LOCAL_NODE=1 ;;
    --home) shift; [ $# -gt 0 ] || { echo "ERRORE: --home richiede una cartella" >&2; exit 1; }; HOME_DIR="$1" ;;
    -h|--help) sed -n '2,41p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "ERRORE: opzione non riconosciuta: $1" >&2; exit 1 ;;
  esac
  shift
done

NODE_DIR="$HOME_DIR/node"
CLI_PREFIX="$HOME_DIR/skills-cli"
TMP_DIR="$HOME_DIR/tmp"

log()  { printf '[find-skills-bootstrap] %s\n' "$*" >&2; }
have() { command -v "$1" >/dev/null 2>&1; }

NOTES=""
note() { NOTES="${NOTES}NOTE=$*
"; log "$*"; }

fetch() { # fetch URL FILE
  if have curl; then curl -fsSL --retry 3 --connect-timeout 20 -o "$2" "$1"
  elif have wget; then wget -q -O "$2" "$1"
  else return 127; fi
}
fetch_text() { # fetch_text URL -> stdout
  if have curl; then curl -fsSL --retry 2 --connect-timeout 20 "$1"
  elif have wget; then wget -q -O - "$1"
  else return 127; fi
}
sha256_of() {
  if have sha256sum; then sha256sum "$1" | awk '{print $1}'
  elif have shasum; then shasum -a 256 "$1" | awk '{print $1}'
  else return 127; fi
}

# node_ok VERSIONE -> 0 se soddisfa ">=22.20.0" (campo engines del pacchetto skills 1.10.1).
# Le prerelease (con trattino) non sono ammesse.
node_ok() {
  v="${1#v}"
  case "$v" in *-*) return 1 ;; esac
  maj="${v%%.*}"; rest="${v#*.}"; min="${rest%%.*}"; pat="${rest#*.}"
  case "$maj$min$pat" in ""|*[!0-9]*) return 1 ;; esac
  if [ "$maj" -gt 22 ]; then return 0; fi
  [ "$maj" -eq 22 ] && [ "$min" -ge 20 ]
}

platform() { # stampa "os arch" nel lessico di nodejs.org
  case "$(uname -s)" in Linux) os=linux ;; Darwin) os=darwin ;; *) os=unsupported ;; esac
  case "$(uname -m)" in x86_64|amd64) arch=x64 ;; aarch64|arm64) arch=arm64 ;; *) arch=unsupported ;; esac
  echo "$os $arch"
}

# ---------------------------------------------------------------- 1. Node.js
NODE_BIN=""; NODE_VERSION=""; NODE_SOURCE=""; NODE_STATUS="missing"

detect_node() {
  NODE_BIN=""; NODE_VERSION=""; NODE_SOURCE=""; NODE_STATUS="missing"
  if [ -x "$NODE_DIR/bin/node" ]; then
    lv="$("$NODE_DIR/bin/node" --version 2>/dev/null || true)"
    if node_ok "$lv"; then NODE_BIN="$NODE_DIR/bin/node"; NODE_VERSION="$lv"; NODE_SOURCE=private; NODE_STATUS=ok; return; fi
  fi
  if [ "$FORCE_LOCAL_NODE" -eq 0 ] && have node; then
    sv="$(node --version 2>/dev/null || true)"
    if node_ok "$sv" && have npm; then NODE_BIN="$(command -v node)"; NODE_VERSION="$sv"; NODE_SOURCE=system; NODE_STATUS=ok; return; fi
    NODE_VERSION="$sv"; NODE_STATUS="unsupported"
  fi
}

install_node() {
  set -- $(platform); os="$1"; arch="$2"
  if [ "$os" = unsupported ] || [ "$arch" = unsupported ]; then
    note "Node.js: piattaforma $(uname -s)/$(uname -m) non gestita dallo script"; return 1
  fi
  base="https://nodejs.org/dist/latest-v24.x"
  sums="$(fetch_text "$base/SHASUMS256.txt")" || { note "Node.js: nodejs.org non raggiungibile"; return 1; }
  ext=tar.xz; have xz || ext=tar.gz
  line="$(printf '%s\n' "$sums" | grep -E "  node-v[0-9.]+-$os-$arch\.$ext\$" | head -n 1)"
  [ -n "$line" ] || { note "Node.js: nessun archivio $os-$arch.$ext in $base"; return 1; }
  want="${line%% *}"; file="${line##* }"
  ver="$(printf '%s' "$file" | sed -E 's/^node-(v[0-9.]+)-.*/\1/')"
  node_ok "$ver" || { note "Node.js: la versione pubblicata $ver non soddisfa il requisito del pacchetto skills"; return 1; }
  mkdir -p "$TMP_DIR" || return 1
  log "Node.js: scarico $file"
  fetch "$base/$file" "$TMP_DIR/$file" || { note "Node.js: scaricamento di $file non riuscito"; return 1; }
  got="$(sha256_of "$TMP_DIR/$file")" || { note "Node.js: nessuno strumento per calcolare SHA-256"; return 1; }
  if [ "$got" != "$want" ]; then
    rm -f "$TMP_DIR/$file"; note "Node.js: SHA-256 di $file non corrispondente a SHASUMS256.txt; archivio scartato"; return 1
  fi
  rm -rf "$NODE_DIR.new"; mkdir -p "$NODE_DIR.new" || return 1
  tar -xf "$TMP_DIR/$file" -C "$NODE_DIR.new" --strip-components=1 || { note "Node.js: estrazione non riuscita"; return 1; }
  rm -rf "$NODE_DIR"; mv "$NODE_DIR.new" "$NODE_DIR"; rm -f "$TMP_DIR/$file"
  log "Node.js: installato $ver in $NODE_DIR (SHA-256 verificato)"
}

detect_node
if [ "$NODE_STATUS" != ok ] && [ "$MODE" = install ]; then
  install_node && detect_node
fi
if [ "$NODE_STATUS" = ok ]; then
  NODE_BINDIR="$(dirname "$NODE_BIN")"
  PATH="$NODE_BINDIR:$PATH"; export PATH
fi

# ---------------------------------------------------------------- 2. pacchetto skills
CLI_BIN=""; CLI_VERSION=""; CLI_LATEST=""; CLI_STATUS="missing"; CLI_ACTION="none"

cli_installed_version() {
  [ -f "$CLI_PREFIX/node_modules/skills/package.json" ] || return 1
  node -p "require('$CLI_PREFIX/node_modules/skills/package.json').version" 2>/dev/null
}

if [ "$NODE_STATUS" = ok ]; then
  CLI_VERSION="$(cli_installed_version || true)"
  CLI_LATEST="$(npm view skills version 2>/dev/null | tail -n 1 || true)"
  [ -n "$CLI_LATEST" ] || note "skills: registro npm non raggiungibile; impossibile conoscere l'ultima versione"

  need=0
  if [ -z "$CLI_VERSION" ]; then need=1; CLI_ACTION=install
  elif [ -n "$CLI_LATEST" ] && [ "$CLI_VERSION" != "$CLI_LATEST" ] && [ "$NO_UPDATE" -eq 0 ]; then need=1; CLI_ACTION=update
  fi

  if [ "$need" -eq 1 ] && [ "$MODE" = install ]; then
    if [ -z "$CLI_LATEST" ]; then
      CLI_ACTION="none"
    else
      mkdir -p "$CLI_PREFIX" || true
      log "skills: $CLI_ACTION verso $CLI_LATEST in $CLI_PREFIX"
      # La cartella di lavoro e' la cartella privata: npm non legge la configurazione
      # di un progetto estraneo. Gli script di installazione delle dipendenze sono disattivati.
      if ( cd "$CLI_PREFIX" && npm install --prefix "$CLI_PREFIX" --no-audit --no-fund --loglevel=error --ignore-scripts "skills@$CLI_LATEST" >&2 ); then
        CLI_VERSION="$(cli_installed_version || true)"
      else
        note "skills: npm install non riuscito"; CLI_ACTION="failed"
      fi
    fi
  elif [ "$need" -eq 1 ]; then
    CLI_ACTION="needed:$CLI_ACTION"
  fi

  if [ -n "$CLI_VERSION" ] && [ -x "$CLI_PREFIX/node_modules/.bin/skills" ]; then
    CLI_BIN="$CLI_PREFIX/node_modules/.bin/skills"
    if [ -n "$CLI_LATEST" ] && [ "$CLI_VERSION" != "$CLI_LATEST" ]; then CLI_STATUS=outdated; else CLI_STATUS=ok; fi
    [ -n "$CLI_LATEST" ] || CLI_STATUS=ok-unverified
    PATH="$CLI_PREFIX/node_modules/.bin:$PATH"; export PATH
  fi
fi

# ---------------------------------------------------------------- 3. git, python3, rete
GIT_STATUS=missing; have git && GIT_STATUS=ok
PYTHON_STATUS=missing; PYTHON_VERSION=""
if have python3; then
  PYTHON_VERSION="$(python3 -c 'import sys; print("%d.%d.%d" % sys.version_info[:3])' 2>/dev/null || true)"
  if python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then PYTHON_STATUS=ok; else PYTHON_STATUS=unsupported; fi
fi
[ "$GIT_STATUS" = ok ] || note "git: comando assente; lo strumento di conversione non puo' acquisire repository (resta possibile la conversione di una cartella locale)"
[ "$PYTHON_STATUS" = ok ] || note "python3: assente o precedente alla 3.9; lo strumento di conversione non puo' essere eseguito"

reach() { # reach URL -> ok | blocked | unknown
  if have curl; then
    if curl -fsS -o /dev/null --connect-timeout 10 --max-time 20 "$1" 2>/dev/null; then echo ok; else echo blocked; fi
  elif have wget; then
    if wget -q -O /dev/null --timeout=20 "$1" 2>/dev/null; then echo ok; else echo blocked; fi
  else echo unknown; fi
}
NET_SKILLS_SH="$(reach https://skills.sh/)"
# Per GitHub conta l'accesso git, che puo' essere consentito anche dove la pagina web non lo e'.
if [ "$GIT_STATUS" = ok ]; then
  if GIT_TERMINAL_PROMPT=0 git ls-remote --heads https://github.com/vercel-labs/skills.git main >/dev/null 2>&1; then NET_GITHUB=ok; else NET_GITHUB=blocked; fi
else
  NET_GITHUB="$(reach https://github.com/)"
fi
[ "$NET_SKILLS_SH" = ok ] || note "rete: skills.sh non raggiungibile da questo ambiente; la riga di comando skills risponde 'No skills found' anche in questo caso: usare 'converti_skill.py cerca', che distingue, oppure lo strumento di navigazione della sessione"
[ "$NET_GITHUB" = ok ] || note "rete: github.com non raggiungibile da questo ambiente; l'acquisizione dei repository non puo' riuscire qui"

# ---------------------------------------------------------------- 4. env.sh e riepilogo
READY=no
case "$NODE_STATUS:$CLI_STATUS" in ok:ok|ok:ok-unverified|ok:outdated) READY=yes ;; esac
CONVERT_READY=no
[ "$PYTHON_STATUS" = ok ] && CONVERT_READY=yes

if [ "$MODE" = install ] && [ "$READY" = yes ]; then
  mkdir -p "$HOME_DIR"
  {
    echo "# Generato da find-skills-bootstrap.sh. Uso: . \"$HOME_DIR/env.sh\""
    echo "export PATH=\"$CLI_PREFIX/node_modules/.bin:$NODE_BINDIR:\$PATH\""
    [ "$TELEMETRY" -eq 0 ] && echo "export DISABLE_TELEMETRY=1"
  } > "$HOME_DIR/env.sh"
fi

cat <<EOF
BOOTSTRAP_MODE=$MODE
FIND_SKILLS_COWORK_HOME=$HOME_DIR
NODE_STATUS=$NODE_STATUS
NODE_VERSION=$NODE_VERSION
NODE_SOURCE=$NODE_SOURCE
NODE_BIN=$NODE_BIN
SKILLS_CLI_STATUS=$CLI_STATUS
SKILLS_CLI_VERSION=$CLI_VERSION
SKILLS_CLI_LATEST=$CLI_LATEST
SKILLS_CLI_ACTION=$CLI_ACTION
SKILLS_CLI_BIN=$CLI_BIN
GIT_STATUS=$GIT_STATUS
PYTHON_STATUS=$PYTHON_STATUS
PYTHON_VERSION=$PYTHON_VERSION
NET_SKILLS_SH=$NET_SKILLS_SH
NET_GITHUB=$NET_GITHUB
ENV_FILE=$( [ -f "$HOME_DIR/env.sh" ] && echo "$HOME_DIR/env.sh" )
READY=$READY
CONVERT_READY=$CONVERT_READY
EOF
printf '%s' "$NOTES"

if [ "$MODE" = check ]; then
  [ "$READY" = yes ] && [ "$CLI_STATUS" != outdated ] && exit 0
  exit 3
fi
[ "$READY" = yes ] && exit 0
exit 2
