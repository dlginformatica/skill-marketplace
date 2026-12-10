#!/usr/bin/env bash
# installa-aggiorna.sh — skill craft-anything per Cowork, versione 2.1 (2026-12-04)
# Classificazione: USO INTERNO
#
# Installa craft-anything-cli se manca e lo aggiorna se e' superato, senza domande.
# Idempotente: se la versione installata coincide con l'ultimo rilascio stabile non fa nulla.
# Sistemi: Linux (x86_64, aarch64, riscv64) e macOS. Per Windows usare installa-aggiorna.ps1.
#
# Ordine dei tentativi:
#   1. pacchetto precompilato dalla pagina dei rilasci, con verifica SHA-256 su SHA256SUMS.txt;
#   2. compilazione dal sorgente all'etichetta del rilascio (git + cargo), installando o
#      aggiornando la toolchain Rust con rustup se manca o e' piu' vecchia della 1.97.
#
# Non richiede privilegi di amministratore: scrive soltanto sotto il prefisso scelto e crea
# un collegamento nella cartella dei programmi dell'utente. Non modifica PATH, profili di
# shell ne' configurazioni di altre applicazioni.
#
# Uso:
#   bash scripts/installa-aggiorna.sh                 installa o aggiorna se serve
#   bash scripts/installa-aggiorna.sh --controlla     riferisce soltanto lo stato, non scrive nulla
#   bash scripts/installa-aggiorna.sh --versione 0.6.1   fissa una versione
#   bash scripts/installa-aggiorna.sh --forza         reinstalla anche se gia' aggiornato
#   bash scripts/installa-aggiorna.sh --solo-sorgente salta il pacchetto precompilato
#   bash scripts/installa-aggiorna.sh --no-sorgente   non compila mai dal sorgente
#   bash scripts/installa-aggiorna.sh --prefisso DIR  cartella di installazione
#   bash scripts/installa-aggiorna.sh --bin DIR       cartella del collegamento
#
# Variabili d'ambiente (facoltative):
#   CRAFT_ANYTHING_PREFIX        come --prefisso (predefinito: $HOME/.local/share/craft-anything)
#   CRAFT_ANYTHING_BIN_DIR       come --bin      (predefinito: $HOME/.local/bin)
#   CRAFT_ANYTHING_RELEASE_BASE  base degli indirizzi di scaricamento (per specchi interni e prove)
#   CRAFT_ANYTHING_REPO_URL      indirizzo git del repository (per specchi interni e prove)
#
# Codici di uscita:
#   0  programma presente e aggiornato (anche dopo installazione o aggiornamento riusciti)
#   10 (solo --controlla) aggiornamento disponibile
#   11 (solo --controlla) programma non installato
#   12 (solo --controlla) impossibile stabilire l'ultima versione; programma presente
#   20 impossibile stabilire l'ultima versione e programma assente
#   21 installazione fallita con tutti i metodi consentiti
#   2  errore d'uso

set -u

REPO_URL="${CRAFT_ANYTHING_REPO_URL:-https://github.com/storytold/craft-anything.git}"
RELEASE_BASE="${CRAFT_ANYTHING_RELEASE_BASE:-https://github.com/storytold/craft-anything/releases/download}"
LATEST_URL="https://github.com/storytold/craft-anything/releases/latest"
PREFIX="${CRAFT_ANYTHING_PREFIX:-${HOME:-/tmp}/.local/share/craft-anything}"
BIN_DIR="${CRAFT_ANYTHING_BIN_DIR:-${HOME:-/tmp}/.local/bin}"
RUST_MINIMO="1.97.0"

solo_controllo=0
forza=0
solo_sorgente=0
no_sorgente=0
versione_richiesta=""

while [ $# -gt 0 ]; do
  case "$1" in
    --controlla) solo_controllo=1 ;;
    --forza) forza=1 ;;
    --solo-sorgente) solo_sorgente=1 ;;
    --no-sorgente) no_sorgente=1 ;;
    --versione) shift; versione_richiesta="${1:-}" ;;
    --prefisso) shift; PREFIX="${1:-}" ;;
    --bin) shift; BIN_DIR="${1:-}" ;;
    -h|--help) sed -n '2,42p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "errore: opzione sconosciuta: $1" >&2; exit 2 ;;
  esac
  shift
done

if [ "$solo_sorgente" -eq 1 ] && [ "$no_sorgente" -eq 1 ]; then
  echo "errore: --solo-sorgente e --no-sorgente si escludono" >&2
  exit 2
fi
versione_richiesta="${versione_richiesta#v}"
if [ -n "$versione_richiesta" ] && ! printf '%s' "$versione_richiesta" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
  echo "errore: --versione richiede un numero nella forma N.N.N" >&2
  exit 2
fi
if [ -z "$PREFIX" ] || [ -z "$BIN_DIR" ]; then
  echo "errore: prefisso o cartella dei programmi non validi" >&2
  exit 2
fi

nota() { printf '%s\n' "$*"; }
ha() { command -v "$1" >/dev/null 2>&1; }

# Vero se la versione $1 e' maggiore o uguale alla versione $2.
versione_ge() {
  [ "$(printf '%s\n%s\n' "$1" "$2" | sort -t. -k1,1n -k2,2n -k3,3n | head -n 1)" = "$2" ]
}

scarica() { # scarica <indirizzo> <file di destinazione>
  if ha curl; then
    curl -fsSL --retry 2 --connect-timeout 20 -o "$2" "$1"
  elif ha wget; then
    wget -q -O "$2" "$1"
  else
    return 127
  fi
}

sha256_di() {
  if ha sha256sum; then sha256sum "$1" | cut -d' ' -f1
  elif ha shasum; then shasum -a 256 "$1" | cut -d' ' -f1
  else return 127
  fi
}

trova_programma() {
  if [ -x "$BIN_DIR/craft-anything-cli" ]; then
    printf '%s\n' "$BIN_DIR/craft-anything-cli"
  elif ha craft-anything-cli; then
    command -v craft-anything-cli
  else
    for c in "${HOME:-/nonexistent}/.cargo/bin/craft-anything-cli" /usr/local/bin/craft-anything-cli /usr/bin/craft-anything-cli; do
      if [ -x "$c" ]; then printf '%s\n' "$c"; return 0; fi
    done
    return 1
  fi
}

versione_di() { # stampa N.N.N del programma indicato, oppure nulla
  "$1" --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1
}

ultima_versione() {
  local v=""
  if ha curl; then
    v="$(curl -fsSL -o /dev/null -w '%{url_effective}' --connect-timeout 20 "$LATEST_URL" 2>/dev/null | grep -Eo '/tag/v[0-9]+\.[0-9]+\.[0-9]+$' | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+')"
  fi
  if [ -z "$v" ] && ha git; then
    v="$(git ls-remote --tags --refs "$REPO_URL" 'v*' 2>/dev/null | sed 's|.*refs/tags/v||' | grep -E '^[0-9]+\.[0-9]+\.[0-9]+$' | sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1)"
  fi
  [ -n "$v" ] && printf '%s\n' "$v"
}

# ---- stato ---------------------------------------------------------------------------------

sistema="$(uname -s 2>/dev/null || echo sconosciuto)"
macchina="$(uname -m 2>/dev/null || echo sconosciuta)"
nota "== craft-anything: installazione e aggiornamento =="
nota "sistema: $sistema $macchina"

programma="$(trova_programma || true)"
installata=""
if [ -n "$programma" ]; then
  installata="$(versione_di "$programma")"
  nota "installato: $programma (versione ${installata:-non leggibile})"
else
  nota "installato: no"
fi

if [ -n "$versione_richiesta" ]; then
  bersaglio="$versione_richiesta"
  nota "versione richiesta: $bersaglio"
else
  bersaglio="$(ultima_versione || true)"
  if [ -n "$bersaglio" ]; then
    nota "ultimo rilascio stabile: $bersaglio"
  else
    nota "ultimo rilascio stabile: non determinabile (rete o strumenti assenti)"
  fi
fi

if [ -z "$bersaglio" ]; then
  if [ -n "$installata" ]; then
    nota "esito: PRESENTE, aggiornamento non verificabile. Si prosegue con la versione $installata."
    [ "$solo_controllo" -eq 1 ] && exit 12
    exit 0
  fi
  nota "esito: ASSENTE e ultima versione non determinabile. Verificare l'accesso di rete a github.com."
  [ "$solo_controllo" -eq 1 ] && exit 11
  exit 20
fi

if [ -n "$installata" ] && [ "$forza" -eq 0 ]; then
  if [ -n "$versione_richiesta" ] && [ "$installata" = "$bersaglio" ]; then
    nota "esito: PRESENTE alla versione richiesta. Nessuna azione."
    exit 0
  fi
  if [ -z "$versione_richiesta" ] && versione_ge "$installata" "$bersaglio"; then
    nota "esito: AGGIORNATO. Nessuna azione."
    exit 0
  fi
fi

if [ "$solo_controllo" -eq 1 ]; then
  if [ -z "$installata" ]; then
    nota "esito: ASSENTE. Eseguire senza --controlla per installare la versione $bersaglio."
    exit 11
  fi
  nota "esito: AGGIORNAMENTO DISPONIBILE da $installata a $bersaglio."
  exit 10
fi

# ---- installazione -------------------------------------------------------------------------

dest="$PREFIX/versioni/$bersaglio"
lavoro="$(mktemp -d "${TMPDIR:-/tmp}/craft-anything-inst.XXXXXX")" || { echo "errore: cartella temporanea non creabile" >&2; exit 21; }
trap 'rm -rf "$lavoro"' EXIT
metodo=""
hash_pacchetto=""

installa_precompilato() {
  local file cartella interno atteso ottenuto
  case "$sistema" in
    Linux)
      case "$macchina" in
        x86_64|amd64) file="craft-anything-$bersaglio-linux-x86_64.tar.gz" ;;
        aarch64|arm64) file="craft-anything-$bersaglio-linux-aarch64.tar.gz" ;;
        riscv64) file="craft-anything-$bersaglio-linux-riscv64.tar.gz" ;;
        *) nota "precompilato: architettura $macchina non prevista dai rilasci"; return 1 ;;
      esac ;;
    Darwin) file="craft-anything-cli-$bersaglio-macos-universal.zip" ;;
    *) nota "precompilato: sistema $sistema non gestito da questo script"; return 1 ;;
  esac

  nota "precompilato: scarico $file"
  if ! scarica "$RELEASE_BASE/v$bersaglio/$file" "$lavoro/$file"; then
    nota "precompilato: scaricamento non riuscito"
    return 1
  fi
  if ! scarica "$RELEASE_BASE/v$bersaglio/SHA256SUMS.txt" "$lavoro/SHA256SUMS.txt"; then
    nota "precompilato: SHA256SUMS.txt non scaricabile; il pacchetto non verificato viene scartato"
    return 1
  fi
  atteso="$(awk -v f="$file" '{n=$2; sub(/^\*/,"",n); if (n==f) print tolower($1)}' "$lavoro/SHA256SUMS.txt" | head -n 1)"
  ottenuto="$(sha256_di "$lavoro/$file" || true)"
  if [ -z "$atteso" ] || [ -z "$ottenuto" ]; then
    nota "precompilato: somma di controllo non disponibile; il pacchetto viene scartato"
    return 1
  fi
  if [ "$atteso" != "$ottenuto" ]; then
    nota "precompilato: SOMMA DI CONTROLLO DIVERSA (attesa $atteso, ottenuta $ottenuto); il pacchetto viene scartato"
    return 1
  fi
  nota "precompilato: somma di controllo verificata ($ottenuto)"
  hash_pacchetto="$ottenuto"

  mkdir -p "$lavoro/estratto" || return 1
  case "$file" in
    *.tar.gz) tar -xzf "$lavoro/$file" -C "$lavoro/estratto" || { nota "precompilato: estrazione non riuscita"; return 1; } ;;
    *.zip)
      if ha ditto; then ditto -x -k "$lavoro/$file" "$lavoro/estratto"
      elif ha unzip; then unzip -q "$lavoro/$file" -d "$lavoro/estratto"
      else nota "precompilato: nessuno strumento per estrarre lo zip"; return 1
      fi || { nota "precompilato: estrazione non riuscita"; return 1; } ;;
  esac
  interno="$(find "$lavoro/estratto" -type f -name craft-anything-cli | head -n 1)"
  if [ -z "$interno" ]; then
    nota "precompilato: craft-anything-cli non presente nel pacchetto"
    return 1
  fi
  chmod +x "$interno" 2>/dev/null
  if [ -z "$(versione_di "$interno")" ]; then
    nota "precompilato: il programma scaricato non si avvia su questo sistema"
    return 1
  fi
  cartella="$(find "$lavoro/estratto" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  [ -n "$cartella" ] || cartella="$lavoro/estratto"
  rm -rf "$dest.nuovo" && mkdir -p "$PREFIX/versioni" && cp -R "$cartella" "$dest.nuovo" || { nota "precompilato: copia non riuscita"; return 1; }
  rm -rf "$dest" && mv "$dest.nuovo" "$dest" || { nota "precompilato: attivazione non riuscita"; return 1; }
  metodo="pacchetto precompilato"
  return 0
}

assicura_rust() {
  local v=""
  if [ -f "${HOME:-/nonexistent}/.cargo/env" ]; then
    # shellcheck disable=SC1091
    . "${HOME}/.cargo/env" 2>/dev/null || true
  fi
  if ha rustc; then v="$(rustc --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)"; fi
  if [ -n "$v" ] && ha cargo && versione_ge "$v" "$RUST_MINIMO"; then
    nota "sorgente: Rust $v presente"
    return 0
  fi
  if ha rustup; then
    nota "sorgente: aggiorno la toolchain Rust con rustup (trovata ${v:-nessuna}, richiesta $RUST_MINIMO)"
    rustup toolchain install stable --profile minimal >/dev/null 2>&1 && rustup default stable >/dev/null 2>&1
  else
    nota "sorgente: installo rustup e la toolchain Rust stabile nella cartella dell'utente"
    if ! scarica "https://sh.rustup.rs" "$lavoro/rustup-init.sh"; then
      nota "sorgente: rustup non scaricabile"
      return 1
    fi
    sh "$lavoro/rustup-init.sh" -y --profile minimal --default-toolchain stable >/dev/null 2>&1 || { nota "sorgente: installazione di rustup non riuscita"; return 1; }
    # shellcheck disable=SC1091
    . "${HOME}/.cargo/env" 2>/dev/null || true
  fi
  v="$(rustc --version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -n 1)"
  if [ -n "$v" ] && ha cargo && versione_ge "$v" "$RUST_MINIMO"; then
    nota "sorgente: Rust $v pronto"
    return 0
  fi
  nota "sorgente: toolchain Rust $RUST_MINIMO o successiva non disponibile"
  return 1
}

installa_da_sorgente() {
  if ! ha git; then nota "sorgente: git assente"; return 1; fi
  if ! ha cc && ! ha gcc && ! ha clang; then
    nota "sorgente: compilatore C assente (su Debian o Ubuntu: pacchetto build-essential)"
    return 1
  fi
  assicura_rust || return 1
  nota "sorgente: clono $REPO_URL all'etichetta v$bersaglio"
  if ! git clone --quiet --depth 1 --branch "v$bersaglio" "$REPO_URL" "$lavoro/sorgente" 2>"$lavoro/git.log"; then
    nota "sorgente: clone non riuscito: $(tail -n 1 "$lavoro/git.log")"
    return 1
  fi
  if [ ! -f "$lavoro/sorgente/apps/craft-anything-cli/Cargo.toml" ]; then
    nota "sorgente: apps/craft-anything-cli non presente a questa etichetta"
    return 1
  fi
  nota "sorgente: compilo craft-anything-cli (puo' richiedere molti minuti)"
  rm -rf "$dest.nuovo"
  if ! (cd "$lavoro/sorgente" && cargo install --locked --path apps/craft-anything-cli --root "$dest.nuovo" >"$lavoro/cargo.log" 2>&1); then
    nota "sorgente: compilazione non riuscita. Ultime righe:"
    tail -n 15 "$lavoro/cargo.log"
    rm -rf "$dest.nuovo"
    return 1
  fi
  if [ -z "$(versione_di "$dest.nuovo/bin/craft-anything-cli")" ]; then
    nota "sorgente: il programma compilato non si avvia"
    rm -rf "$dest.nuovo"
    return 1
  fi
  rm -rf "$dest" && mv "$dest.nuovo" "$dest" || return 1
  metodo="compilazione dal sorgente (etichetta v$bersaglio)"
  return 0
}

riuscito=1
if [ "$solo_sorgente" -eq 0 ]; then
  installa_precompilato && riuscito=0
fi
if [ "$riuscito" -ne 0 ] && [ "$no_sorgente" -eq 0 ]; then
  installa_da_sorgente && riuscito=0
fi
if [ "$riuscito" -ne 0 ]; then
  nota "esito: INSTALLAZIONE FALLITA con tutti i metodi consentiti."
  if [ -n "$installata" ]; then
    nota "Resta utilizzabile la versione $installata gia' presente in $programma."
  fi
  exit 21
fi

nuovo="$(find "$dest" -type f -name craft-anything-cli | head -n 1)"
mkdir -p "$BIN_DIR" && ln -sfn "$nuovo" "$BIN_DIR/craft-anything-cli" || { nota "esito: collegamento in $BIN_DIR non creabile; il programma e' in $nuovo"; exit 21; }

{
  printf 'versione=%s\n' "$bersaglio"
  printf 'metodo=%s\n' "$metodo"
  printf 'programma=%s\n' "$nuovo"
  printf 'collegamento=%s\n' "$BIN_DIR/craft-anything-cli"
  printf 'sha256_pacchetto=%s\n' "${hash_pacchetto:-non applicabile}"
  printf 'data_utc=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  printf 'versione_precedente=%s\n' "${installata:-nessuna}"
} > "$PREFIX/installazione.txt"

nota "esito: INSTALLATO craft-anything-cli $(versione_di "$BIN_DIR/craft-anything-cli") con $metodo"
nota "programma: $BIN_DIR/craft-anything-cli"
nota "registro: $PREFIX/installazione.txt"
case ":${PATH:-}:" in
  *":$BIN_DIR:"*) ;;
  *) nota "nota: $BIN_DIR non e' nel PATH. Richiamare il programma con il percorso completo." ;;
esac
exit 0
