#!/usr/bin/env bash
# rea-bootstrap.sh - Preparazione automatica dell'ambiente per la skill "rea" (Cowork).
#
# Titolo:          Script di preparazione automatica dell'ambiente REA (Linux, macOS)
# Versione:        1.2
# Data:            2026-12-07
# Autori:          Adattamento Cowork redatto con Claude per Gaetano Giarrusso
# Hash:            SHA-256 registrato in MANIFEST.md
# Classificazione: USO INTERNO
#
# Che cosa fa, senza chiedere conferme e senza privilegi di amministratore:
#   1. Node.js   - verifica che la versione soddisfi il requisito di REA; se manca o
#                  non e' adeguata scarica la distribuzione ufficiale da nodejs.org,
#                  ne verifica lo SHA-256 e la installa nella cartella privata.
#   2. rea-agents - installa nella cartella privata la versione fissata REA_PIN
#                  (collaudata con questa skill); con --ultima segue invece l'ultima
#                  versione pubblicata su npm. Se la versione installata differisce
#                  dal bersaglio la allinea.
#   3. Ghidra    - solo con --with-ghidra: installa JDK (Eclipse Temurin) e Ghidra
#                  nella cartella privata, verificando gli SHA-256 pubblicati.
#   4. Scrive env.sh nella cartella privata e stampa un riepilogo CHIAVE=valore.
#
# Non modifica la configurazione di alcuna applicazione, non scrive fuori dalla
# cartella privata, non usa sudo e non esegue alcun artefatto da analizzare.
#
# Uso:
#   bash rea-bootstrap.sh [--check] [--with-ghidra] [--no-update] [--allow-scripts]
#                         [--ultima] [--force-local-node] [--home DIR]
#
#   --check             Sola verifica: riferisce lo stato e non installa nulla.
#   --with-ghidra       Installa anche JDK e Ghidra (alcune centinaia di MB).
#   --no-update         Non aggiorna rea-agents se una versione e' gia' installata.
#   --ultima            Segue l'ultima versione su npm invece di REA_PIN (non collaudata).
#   --allow-scripts     Consente gli script di installazione delle dipendenze npm
#                       (predefinito: disattivati, come nell'aggiornamento ufficiale di REA).
#   --force-local-node  Ignora il Node.js di sistema e usa quello della cartella privata.
#   --home DIR          Cartella privata (predefinita: $REA_COWORK_HOME oppure
#                       ${XDG_DATA_HOME:-$HOME/.local/share}/rea-cowork).
#
# Codici di uscita: 0 ambiente pronto; 1 errore di uso; 2 ambiente non pronto
# (dettagli nel riepilogo); 3 con --check, ambiente non pronto o non aggiornato.

set -u

MODE=install
WITH_GHIDRA=0
NO_UPDATE=0
ULTIMA=0
# Versione di rea-agents collaudata con questa skill (npm latest al 2026-12-07).
REA_PIN="7.0.0"
ALLOW_SCRIPTS=0
FORCE_LOCAL_NODE=0
HOME_DIR="${REA_COWORK_HOME:-${XDG_DATA_HOME:-$HOME/.local/share}/rea-cowork}"

while [ $# -gt 0 ]; do
  case "$1" in
    --check) MODE=check ;;
    --with-ghidra) WITH_GHIDRA=1 ;;
    --no-update) NO_UPDATE=1 ;;
    --ultima) ULTIMA=1 ;;
    --allow-scripts) ALLOW_SCRIPTS=1 ;;
    --force-local-node) FORCE_LOCAL_NODE=1 ;;
    --home) shift; [ $# -gt 0 ] || { echo "ERRORE: --home richiede una cartella" >&2; exit 1; }; HOME_DIR="$1" ;;
    -h|--help) sed -n '2,40p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "ERRORE: opzione non riconosciuta: $1" >&2; exit 1 ;;
  esac
  shift
done

NODE_DIR="$HOME_DIR/node"
REA_PREFIX="$HOME_DIR/rea"
JDK_DIR="$HOME_DIR/jdk"
GHIDRA_DIR="$HOME_DIR/ghidra"
TMP_DIR="$HOME_DIR/tmp"

log()  { printf '[rea-bootstrap] %s\n' "$*" >&2; }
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

# node_ok VERSIONE -> 0 se soddisfa "^22.23.4 || ^24.22.1 || >=26.12.1" (rea-agents 7.0.0).
# Le prerelease (con trattino) non sono ammesse.
node_ok() {
  v="${1#v}"
  case "$v" in *-*) return 1 ;; esac
  maj="${v%%.*}"; rest="${v#*.}"; min="${rest%%.*}"; pat="${rest#*.}"
  case "$maj$min$pat" in ''|*[!0-9]*) return 1 ;; esac
  if [ "$maj" -eq 22 ]; then
    [ "$min" -gt 23 ] || { [ "$min" -eq 23 ] && [ "$pat" -ge 4 ]; }
  elif [ "$maj" -eq 24 ]; then
    [ "$min" -gt 22 ] || { [ "$min" -eq 22 ] && [ "$pat" -ge 1 ]; }
  elif [ "$maj" -eq 26 ]; then
    [ "$min" -gt 12 ] || { [ "$min" -eq 12 ] && [ "$pat" -ge 1 ]; }
  elif [ "$maj" -gt 26 ]; then
    return 0
  else
    return 1
  fi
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
  node_ok "$ver" || { note "Node.js: la versione pubblicata $ver non soddisfa il requisito di REA"; return 1; }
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

# ---------------------------------------------------------------- 2. rea-agents
REA_BIN=""; REA_VERSION=""; REA_LATEST=""; REA_TARGET=""; REA_STATUS="missing"; REA_ACTION="none"

rea_installed_version() {
  [ -f "$REA_PREFIX/node_modules/rea-agents/package.json" ] || return 1
  node -p "require('$REA_PREFIX/node_modules/rea-agents/package.json').version" 2>/dev/null
}

if [ "$NODE_STATUS" = ok ]; then
  REA_VERSION="$(rea_installed_version || true)"
  REA_LATEST="$(npm view rea-agents version 2>/dev/null | tail -n 1 || true)"
  [ -n "$REA_LATEST" ] || note "rea-agents: registro npm non raggiungibile; impossibile conoscere l'ultima versione"
  if [ "$ULTIMA" -eq 1 ]; then REA_TARGET="$REA_LATEST"; else REA_TARGET="$REA_PIN"; fi
  if [ "$ULTIMA" -eq 0 ] && [ -n "$REA_LATEST" ] && [ "$REA_LATEST" != "$REA_PIN" ]; then
    note "rea-agents: su npm c'e' la $REA_LATEST, la skill usa la $REA_PIN collaudata (--ultima per seguirla)"
  fi

  need=0
  if [ -z "$REA_VERSION" ]; then need=1; REA_ACTION=install
  elif [ -n "$REA_TARGET" ] && [ "$REA_VERSION" != "$REA_TARGET" ] && [ "$NO_UPDATE" -eq 0 ]; then need=1; REA_ACTION=update
  fi

  if [ "$need" -eq 1 ] && [ "$MODE" = install ]; then
    if [ -z "$REA_TARGET" ]; then
      REA_ACTION="none"
    else
      mkdir -p "$REA_PREFIX" || true
      scripts_flag="--ignore-scripts"; [ "$ALLOW_SCRIPTS" -eq 1 ] && scripts_flag=""
      log "rea-agents: $REA_ACTION verso $REA_TARGET in $REA_PREFIX"
      # La cartella di lavoro e' la cartella privata: npm non legge la configurazione
      # di un progetto estraneo ne' quella dell'artefatto da analizzare.
      if ( cd "$REA_PREFIX" && npm install --prefix "$REA_PREFIX" --no-audit --no-fund --loglevel=error $scripts_flag "rea-agents@$REA_TARGET" >&2 ); then
        REA_VERSION="$(rea_installed_version || true)"
      else
        note "rea-agents: npm install non riuscito"; REA_ACTION="failed"
      fi
    fi
  elif [ "$need" -eq 1 ]; then
    REA_ACTION="needed:$REA_ACTION"
  fi

  if [ -n "$REA_VERSION" ] && [ -x "$REA_PREFIX/node_modules/.bin/rea" ]; then
    REA_BIN="$REA_PREFIX/node_modules/.bin/rea"
    if [ -n "$REA_TARGET" ] && [ "$REA_VERSION" != "$REA_TARGET" ]; then REA_STATUS=outdated; else REA_STATUS=ok; fi
    [ -n "$REA_TARGET" ] || REA_STATUS=ok-unverified
    PATH="$REA_PREFIX/node_modules/.bin:$PATH"; export PATH
  fi
fi

# ---------------------------------------------------------------- 3. Ghidra (facoltativo)
GHIDRA_HOME=""; GHIDRA_STATUS="not-requested"; JAVA_HOME_OUT=""

detect_ghidra() {
  GHIDRA_HOME=""
  if [ -n "${GHIDRA_INSTALL_DIR:-}" ] && [ -f "$GHIDRA_INSTALL_DIR/Ghidra/application.properties" ]; then
    GHIDRA_HOME="$GHIDRA_INSTALL_DIR"; JAVA_HOME_OUT="${JAVA_HOME:-}"; return 0
  fi
  for d in "$GHIDRA_DIR"/ghidra_*; do
    [ -f "$d/Ghidra/application.properties" ] && GHIDRA_HOME="$d"
  done
  for d in "$JDK_DIR"/*; do
    [ -x "$d/bin/javac" ] && JAVA_HOME_OUT="$d"
    [ -x "$d/Contents/Home/bin/javac" ] && JAVA_HOME_OUT="$d/Contents/Home"
  done
  [ -n "$GHIDRA_HOME" ]
}

install_jdk() {
  set -- $(platform); os="$1"; arch="$2"
  [ "$os" = darwin ] && os=mac
  [ "$arch" = arm64 ] && arch=aarch64
  api="https://api.adoptium.net/v3/assets/latest/25/hotspot?architecture=$arch&image_type=jdk&os=$os&vendor=eclipse"
  meta="$(fetch_text "$api")" || { note "JDK: api.adoptium.net non raggiungibile"; return 1; }
  pair="$(printf '%s' "$meta" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{const p=JSON.parse(s)[0].binary.package;console.log(p.link+" "+p.checksum)}catch(e){process.exit(1)}})')" || { note "JDK: risposta di api.adoptium.net non interpretabile"; return 1; }
  link="${pair%% *}"; sum="${pair##* }"
  case "$link" in https://*) ;; *) note "JDK: indirizzo di scaricamento non valido nella risposta di api.adoptium.net"; return 1 ;; esac
  printf '%s' "$sum" | grep -qE '^[0-9a-f]{64}$' || { note "JDK: SHA-256 non presente nella risposta di api.adoptium.net"; return 1; }
  mkdir -p "$TMP_DIR" "$JDK_DIR" || return 1
  log "JDK: scarico $link"
  fetch "$link" "$TMP_DIR/jdk.tar.gz" || { note "JDK: scaricamento non riuscito"; return 1; }
  [ "$(sha256_of "$TMP_DIR/jdk.tar.gz")" = "$sum" ] || { rm -f "$TMP_DIR/jdk.tar.gz"; note "JDK: SHA-256 non corrispondente; archivio scartato"; return 1; }
  tar -xzf "$TMP_DIR/jdk.tar.gz" -C "$JDK_DIR" || { note "JDK: estrazione non riuscita"; return 1; }
  rm -f "$TMP_DIR/jdk.tar.gz"
}

install_ghidra() {
  have unzip || { note "Ghidra: il comando unzip non e' disponibile"; return 1; }
  meta="$(fetch_text "https://api.github.com/repos/NationalSecurityAgency/ghidra/releases/latest")" || { note "Ghidra: api.github.com non raggiungibile"; return 1; }
  trio="$(printf '%s' "$meta" | node -e 'let s="";process.stdin.on("data",d=>s+=d).on("end",()=>{try{const a=JSON.parse(s).assets.find(x=>/^ghidra_[0-9.]+_PUBLIC_[0-9]+\.zip$/.test(x.name));const d=/^sha256:([0-9a-f]{64})$/.exec(a.digest||"");console.log(a.browser_download_url+" "+a.name+" "+(d?d[1]:"-"))}catch(e){process.exit(1)}})')" || { note "Ghidra: archivio della release non individuato nella risposta di GitHub"; return 1; }
  set -- $trio; url="$1"; file="$2"; sum="$3"
  case "$url" in https://github.com/NationalSecurityAgency/ghidra/releases/download/*) ;; *) note "Ghidra: indirizzo di scaricamento inatteso: $url"; return 1 ;; esac
  gver="$(printf '%s' "$file" | sed -E 's/^ghidra_([0-9.]+)_PUBLIC.*/\1/')"
  gmaj="${gver%%.*}"; grest="${gver#*.}"; gmin="${grest%%.*}"
  if [ "$gmaj" -ne 12 ] || [ "$gmin" -lt 2 ]; then
    note "Ghidra: l'ultima release e' $gver; REA al commit di riferimento ammette 12.x (>=12.2). Installazione non eseguita"; return 1
  fi
  [ "$sum" = "-" ] && sum=""
  [ -n "$sum" ] || { note "Ghidra: SHA-256 dell'archivio non pubblicato nella risposta di GitHub; installazione non eseguita"; return 1; }
  mkdir -p "$TMP_DIR" "$GHIDRA_DIR" || return 1
  log "Ghidra: scarico $file"
  fetch "$url" "$TMP_DIR/$file" || { note "Ghidra: scaricamento non riuscito"; return 1; }
  [ "$(sha256_of "$TMP_DIR/$file")" = "$sum" ] || { rm -f "$TMP_DIR/$file"; note "Ghidra: SHA-256 non corrispondente; archivio scartato"; return 1; }
  unzip -q -o "$TMP_DIR/$file" -d "$GHIDRA_DIR" || { note "Ghidra: estrazione non riuscita"; return 1; }
  rm -f "$TMP_DIR/$file"
}

if [ "$WITH_GHIDRA" -eq 1 ]; then
  GHIDRA_STATUS=missing
  if detect_ghidra; then GHIDRA_STATUS=ok
  elif [ "$MODE" = install ]; then
    if [ -z "${JAVA_HOME:-}" ] && ! ls "$JDK_DIR"/*/bin/javac "$JDK_DIR"/*/Contents/Home/bin/javac >/dev/null 2>&1; then install_jdk || true; fi
    install_ghidra && detect_ghidra && GHIDRA_STATUS=ok
  fi
  if [ "$GHIDRA_STATUS" = ok ] && [ -z "$JAVA_HOME_OUT" ] && ! have javac; then
    GHIDRA_STATUS=ok-no-jdk; note "Ghidra: installazione presente ma nessun JDK completo individuato"
  fi
fi

# ---------------------------------------------------------------- 4. env.sh e riepilogo
READY=no
case "$NODE_STATUS:$REA_STATUS" in ok:ok|ok:ok-unverified|ok:outdated) READY=yes ;; esac

if [ "$MODE" = install ] && [ "$READY" = yes ]; then
  mkdir -p "$HOME_DIR"
  {
    echo "# Generato da rea-bootstrap.sh. Uso: . \"$HOME_DIR/env.sh\""
    echo "export PATH=\"$REA_PREFIX/node_modules/.bin:$NODE_BINDIR:\$PATH\""
    [ -n "$GHIDRA_HOME" ] && echo "export GHIDRA_INSTALL_DIR=\"$GHIDRA_HOME\""
    [ -n "$JAVA_HOME_OUT" ] && echo "export JAVA_HOME=\"$JAVA_HOME_OUT\""
  } > "$HOME_DIR/env.sh"
fi

cat <<EOF
REA_BOOTSTRAP_MODE=$MODE
REA_COWORK_HOME=$HOME_DIR
NODE_STATUS=$NODE_STATUS
NODE_VERSION=$NODE_VERSION
NODE_SOURCE=$NODE_SOURCE
NODE_BIN=$NODE_BIN
REA_STATUS=$REA_STATUS
REA_VERSION=$REA_VERSION
REA_LATEST=$REA_LATEST
REA_TARGET=$REA_TARGET
REA_PIN=$REA_PIN
REA_ACTION=$REA_ACTION
REA_BIN=$REA_BIN
GHIDRA_STATUS=$GHIDRA_STATUS
GHIDRA_INSTALL_DIR=$GHIDRA_HOME
JAVA_HOME=$JAVA_HOME_OUT
ENV_FILE=$( [ -f "$HOME_DIR/env.sh" ] && echo "$HOME_DIR/env.sh" )
READY=$READY
EOF
printf '%s' "$NOTES"

if [ "$MODE" = check ]; then
  [ "$READY" = yes ] && [ "$REA_STATUS" != outdated ] && exit 0
  exit 3
fi
[ "$READY" = yes ] && exit 0
exit 2
