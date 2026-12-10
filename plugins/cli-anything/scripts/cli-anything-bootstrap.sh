#!/usr/bin/env bash
# =============================================================================
# Titolo:          cli-anything-bootstrap.sh - risoluzione automatica delle
#                  dipendenze della skill cli-anything (Linux e macOS)
# Versione:        2.1
# Data:            2026-12-07
# Autori:          Adattamento Cowork redatto con Claude per Gaetano Giarrusso
# Hash:            SHA-256 registrato in MANIFEST.md
# Classificazione: USO INTERNO
# =============================================================================
#
# Che cosa fa
#   1. Garantisce un interprete Python >= 3.10 (di sistema, oppure installato
#      dal gestore di pacchetti, oppure scaricato in una cartella privata
#      tramite "uv" con verifica della somma di controllo).
#   2. Crea o riusa un ambiente virtuale privato e vi installa o aggiorna i
#      pacchetti Python richiesti dalla metodologia e dalla skill.
#   3. Garantisce la presenza di git.
#   4. Su richiesta (--software), installa il software reale che l'harness deve
#      pilotare, tramite il gestore di pacchetti del sistema.
#   5. Stampa un riepilogo in righe CHIAVE=valore, leggibile da un agente.
#
# Proprieta'
#   - Idempotente: una seconda esecuzione non modifica nulla se tutto e' gia'
#     presente (salvo --upgrade).
#   - Non chiede mai una password: usa i privilegi di amministratore soltanto
#     se il processo e' gia' root o se "sudo -n" funziona senza interazione.
#   - Non scrive fuori dalla cartella privata, salvo i pacchetti di sistema
#     (Python, git, software reale) installati dal gestore di pacchetti, senza
#     chiedere conferma (scelta dell'utente del 2026-12-04, confermata il
#     2026-12-07). Con --senza-sistema le installazioni di sistema si saltano e
#     il riepilogo le elenca con REASON=needs-consent.
#   - I pacchetti Python sono installati entro intervalli di versione fissati
#     (PIP_SPEC), per ridurre il rischio di aggiornamenti non controllati.
#   - Cancella soltanto dentro la cartella privata (controllo safe_rm).
#
# Codici di uscita
#   0  tutte le dipendenze richieste sono soddisfatte
#   2  errore d'uso (argomenti non validi)
#   3  dipendenze di base soddisfatte, ma almeno un software reale richiesto
#      con --software non e' stato installato (vedi SOFTWARE_* nel riepilogo)
#   4  dipendenze di base non soddisfatte (Python o pacchetti Python)
#
# Uso
#   bash cli-anything-bootstrap.sh [opzioni]
#     --check               sola verifica: non installa e non modifica nulla
#     --upgrade             aggiorna i pacchetti Python alla versione piu' recente
#     --software NOME       software reale da garantire (ripetibile). Nomi noti:
#                           libreoffice blender gimp inkscape shotcut kdenlive
#                           audacity obs-studio ffmpeg melt sox imagemagick
#                           freecad qgis krita musescore godot drawio
#     --exec ESEGUIBILE     per un software non compreso tra i nomi noti: nome
#                           dell'eseguibile da cercare (riferito all'ultimo
#                           --software indicato)
#     --package PACCHETTO   per un software non compreso tra i nomi noti: nome
#                           del pacchetto di sistema da installare (riferito
#                           all'ultimo --software indicato)
#     --pip PACCHETTO       pacchetto Python aggiuntivo da installare
#                           nell'ambiente virtuale (ripetibile), per esempio
#                           cli-anything-gimp oppure mcp
#     --no-hub              non installare cli-anything-hub
#     --senza-sistema       non usare il gestore di pacchetti del sistema
#                           (solo cartella privata); --consenti-sistema e'
#                           accettato e corrisponde al comportamento predefinito
#     --home CARTELLA       cartella privata (predefinita: $CLI_ANYTHING_HOME
#                           oppure ~/.cli-anything)
#     -h, --help            mostra questo testo
# =============================================================================

set -u
set -o pipefail

MIN_PY_MAJOR=3
MIN_PY_MINOR=10
UV_PYTHON_VERSION="3.12"
BASE_PIP_PACKAGES=(pip setuptools wheel click prompt_toolkit jinja2 pytest defusedxml)
HUB_PACKAGE="cli-anything-hub"

CHECK_ONLY=0
ALLOW_SYSTEM=1
UPGRADE=0
WITH_HUB=1
HOME_DIR="${CLI_ANYTHING_HOME:-$HOME/.cli-anything}"
SOFT_NAMES=()
SOFT_EXECS=()
SOFT_PKGS=()
EXTRA_PIP=()

log()  { printf '[bootstrap] %s\n' "$*" >&2; }
warn() { printf '[bootstrap] AVVISO: %s\n' "$*" >&2; }

usage() { sed -n '2,70p' "$0" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
  case "$1" in
    --check)    CHECK_ONLY=1 ;;
    --upgrade)  UPGRADE=1 ;;
    --no-hub)   WITH_HUB=0 ;;
    --consenti-sistema) ALLOW_SYSTEM=1 ;;
    --senza-sistema)    ALLOW_SYSTEM=0 ;;
    --software) [ $# -ge 2 ] || { log "--software richiede un nome"; exit 2; }
                SOFT_NAMES+=("$2"); SOFT_EXECS+=(""); SOFT_PKGS+=(""); shift ;;
    --exec)     [ $# -ge 2 ] && [ ${#SOFT_NAMES[@]} -gt 0 ] || { log "--exec richiede un valore e un --software precedente"; exit 2; }
                SOFT_EXECS[$(( ${#SOFT_NAMES[@]} - 1 ))]="$2"; shift ;;
    --package)  [ $# -ge 2 ] && [ ${#SOFT_NAMES[@]} -gt 0 ] || { log "--package richiede un valore e un --software precedente"; exit 2; }
                SOFT_PKGS[$(( ${#SOFT_NAMES[@]} - 1 ))]="$2"; shift ;;
    --pip)      [ $# -ge 2 ] || { log "--pip richiede un nome"; exit 2; }
                EXTRA_PIP+=("$2"); shift ;;
    --home)     [ $# -ge 2 ] || { log "--home richiede una cartella"; exit 2; }
                HOME_DIR="$2"; shift ;;
    -h|--help)  usage; exit 0 ;;
    *)          log "argomento non riconosciuto: $1"; exit 2 ;;
  esac
  shift
done

VENV_DIR="$HOME_DIR/venv"
BIN_DIR="$HOME_DIR/bin"
OS_NAME="$(uname -s 2>/dev/null || echo unknown)"
ARCH_NAME="$(uname -m 2>/dev/null || echo unknown)"

# ----------------------------------------------------------------------------
# Privilegi e gestore di pacchetti
# ----------------------------------------------------------------------------
SUDO=""
CAN_ROOT=0
if [ "$(id -u 2>/dev/null || echo 1)" = "0" ]; then
  CAN_ROOT=1
elif command -v sudo >/dev/null 2>&1 && sudo -n true >/dev/null 2>&1; then
  CAN_ROOT=1; SUDO="sudo -n"
fi

PKG_MGR=""
for m in apt-get dnf yum zypper pacman apk brew; do
  if command -v "$m" >/dev/null 2>&1; then PKG_MGR="$m"; break; fi
done
# Homebrew non richiede (e rifiuta) i privilegi di amministratore.
PKG_USABLE=0
if [ -n "$PKG_MGR" ]; then
  if [ "$PKG_MGR" = "brew" ]; then PKG_USABLE=1; SUDO_PKG=""
  elif [ "$CAN_ROOT" = "1" ]; then PKG_USABLE=1; SUDO_PKG="$SUDO"
  fi
fi

APT_UPDATED=0
pkg_install() {
  # pkg_install PACCHETTO... ; ritorna 0 se il gestore termina senza errori
  [ "$PKG_USABLE" = "1" ] || return 1
  [ "$CHECK_ONLY" = "0" ] || return 1
  if [ "$ALLOW_SYSTEM" != "1" ]; then
    log "installazione di sistema saltata (--senza-sistema): $*"
    return 1
  fi
  log "installo con $PKG_MGR: $*"
  case "$PKG_MGR" in
    apt-get)
      if [ "$APT_UPDATED" = "0" ]; then
        $SUDO_PKG env DEBIAN_FRONTEND=noninteractive apt-get update -qq >&2 || warn "apt-get update non riuscito"
        APT_UPDATED=1
      fi
      $SUDO_PKG env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends "$@" >&2 ;;
    dnf|yum) $SUDO_PKG "$PKG_MGR" install -y -q "$@" >&2 ;;
    zypper)  $SUDO_PKG zypper --non-interactive install "$@" >&2 ;;
    pacman)  $SUDO_PKG pacman -Sy --noconfirm --needed "$@" >&2 ;;
    apk)     $SUDO_PKG apk add --no-cache "$@" >&2 ;;
    brew)    brew install "$@" >&2 ;;
    *)       return 1 ;;
  esac
}

# ----------------------------------------------------------------------------
# Scaricamento con verifica della somma di controllo
# ----------------------------------------------------------------------------
fetch() {
  # fetch URL DESTINAZIONE
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL --retry 3 --retry-delay 2 -o "$2" "$1"
  elif command -v wget >/dev/null 2>&1; then
    wget -q -O "$2" "$1"
  elif command -v python3 >/dev/null 2>&1; then
    python3 -c 'import sys,urllib.request; urllib.request.urlretrieve(sys.argv[1], sys.argv[2])' "$1" "$2"
  else
    return 1
  fi
}

sha256_of() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  elif command -v openssl >/dev/null 2>&1; then openssl dgst -sha256 "$1" | awk '{print $NF}'
  else return 1
  fi
}

UV_BIN=""
ensure_uv() {
  # Installa "uv" (Astral) nella cartella privata, verificando la somma di
  # controllo pubblicata accanto all'archivio nella stessa release.
  if command -v uv >/dev/null 2>&1; then UV_BIN="$(command -v uv)"; return 0; fi
  if [ -x "$BIN_DIR/uv" ]; then UV_BIN="$BIN_DIR/uv"; return 0; fi
  [ "$CHECK_ONLY" = "0" ] || return 1
  local triple=""
  case "$OS_NAME/$ARCH_NAME" in
    Linux/x86_64)          triple="x86_64-unknown-linux-gnu" ;;
    Linux/aarch64|Linux/arm64) triple="aarch64-unknown-linux-gnu" ;;
    Darwin/x86_64)         triple="x86_64-apple-darwin" ;;
    Darwin/arm64)          triple="aarch64-apple-darwin" ;;
    *) warn "piattaforma non prevista per uv: $OS_NAME/$ARCH_NAME"; return 1 ;;
  esac
  if [ "$OS_NAME" = "Linux" ] && ! (ldd --version 2>&1 | grep -qiE 'glibc|gnu libc'); then
    triple="${triple%-gnu}-musl"
  fi
  local base="https://github.com/astral-sh/uv/releases/latest/download"
  local tmp; tmp="$(mktemp -d)" || return 1
  log "scarico uv ($triple) nella cartella privata"
  if ! fetch "$base/uv-$triple.tar.gz" "$tmp/uv.tar.gz" || ! fetch "$base/uv-$triple.tar.gz.sha256" "$tmp/uv.sha256"; then
    warn "scaricamento di uv non riuscito (rete non disponibile o indirizzo bloccato)"; rm -rf "$tmp"; return 1
  fi
  local want got
  want="$(awk '{print $1}' "$tmp/uv.sha256")"
  got="$(sha256_of "$tmp/uv.tar.gz")" || { warn "nessuno strumento per calcolare SHA-256"; rm -rf "$tmp"; return 1; }
  if [ -z "$want" ] || [ "$want" != "$got" ]; then
    warn "somma di controllo di uv non corrispondente: atteso $want, ottenuto $got"; rm -rf "$tmp"; return 1
  fi
  mkdir -p "$BIN_DIR" && tar -xzf "$tmp/uv.tar.gz" -C "$tmp" && cp "$tmp/uv-$triple/uv" "$BIN_DIR/uv" && chmod +x "$BIN_DIR/uv"
  local rc=$?
  rm -rf "$tmp"
  [ $rc -eq 0 ] || { warn "estrazione di uv non riuscita"; return 1; }
  UV_BIN="$BIN_DIR/uv"
  log "uv installato e verificato (SHA-256 $got)"
}

# ----------------------------------------------------------------------------
# Python
# ----------------------------------------------------------------------------
py_ok() {
  # py_ok INTERPRETE : vero se la versione e' >= minimo richiesto
  "$1" -c "import sys; sys.exit(0 if sys.version_info >= ($MIN_PY_MAJOR, $MIN_PY_MINOR) else 1)" >/dev/null 2>&1
}

find_system_python() {
  local c
  for c in python3 python3.13 python3.12 python3.11 python3.10 python; do
    if command -v "$c" >/dev/null 2>&1 && py_ok "$c"; then command -v "$c"; return 0; fi
  done
  return 1
}

PYTHON_SOURCE="none"
VENV_PY="$VENV_DIR/bin/python"
PIP_MODE="pip"   # "pip" oppure "uv"

venv_healthy() { [ -x "$VENV_PY" ] && py_ok "$VENV_PY"; }

create_venv() {
  local sys_py=""
  sys_py="$(find_system_python)" || sys_py=""

  # 1. Python di sistema con modulo venv funzionante
  if [ -n "$sys_py" ]; then
    safe_rm "$VENV_DIR"
    if "$sys_py" -m venv "$VENV_DIR" >/dev/null 2>&1 && [ -x "$VENV_DIR/bin/pip" ]; then
      PYTHON_SOURCE="system"; return 0
    fi
    safe_rm "$VENV_DIR"
    log "il Python di sistema non dispone di venv/ensurepip funzionanti"
  else
    log "nessun Python >= $MIN_PY_MAJOR.$MIN_PY_MINOR nel sistema"
  fi

  # 2. Gestore di pacchetti del sistema
  if [ "$PKG_USABLE" = "1" ]; then
    case "$PKG_MGR" in
      apt-get) pkg_install python3 python3-venv python3-pip ;;
      dnf|yum) pkg_install python3 python3-pip ;;
      zypper)  pkg_install python3 python3-pip ;;
      pacman)  pkg_install python python-pip ;;
      apk)     pkg_install python3 py3-pip ;;
      brew)    pkg_install python ;;
    esac
    sys_py="$(find_system_python)" || sys_py=""
    if [ -n "$sys_py" ] && "$sys_py" -m venv "$VENV_DIR" >/dev/null 2>&1 && [ -x "$VENV_DIR/bin/pip" ]; then
      PYTHON_SOURCE="package-manager"; return 0
    fi
    safe_rm "$VENV_DIR"
  fi

  # 3. uv: non richiede privilegi; scarica un Python gestito se necessario
  if ensure_uv; then
    if [ -n "$sys_py" ] && "$UV_BIN" venv --quiet --python "$sys_py" "$VENV_DIR" >&2; then
      PYTHON_SOURCE="system+uv"; PIP_MODE="uv"; return 0
    fi
    safe_rm "$VENV_DIR"
    if UV_PYTHON_INSTALL_DIR="$HOME_DIR/python" "$UV_BIN" venv --quiet --python "$UV_PYTHON_VERSION" "$VENV_DIR" >&2; then
      PYTHON_SOURCE="uv-managed"; PIP_MODE="uv"; return 0
    fi
    safe_rm "$VENV_DIR"
  fi
  return 1
}

# Intervalli di versione per i pacchetti noti (verificati su PyPI il 2026-12-07).
PIP_SPEC() {
  case "$1" in
    pip)              echo "pip>=24" ;;
    setuptools)       echo "setuptools>=70,<90" ;;
    wheel)            echo "wheel>=0.43,<1" ;;
    click)            echo "click>=8.1,<9" ;;
    prompt_toolkit)   echo "prompt_toolkit>=3.0.40,<4" ;;
    jinja2)           echo "jinja2>=3.1.6,<4" ;;
    pytest)           echo "pytest>=8,<10" ;;
    defusedxml)       echo "defusedxml>=0.7.1,<0.8" ;;
    cli-anything-hub) echo "cli-anything-hub>=0.4.1,<0.5" ;;
    *)                echo "$1" ;;
  esac
}

safe_rm() {
  # cancella solo percorsi dentro la cartella privata
  local target="$1"
  case "$HOME_DIR" in ""|/|"$HOME") warn "cartella privata non valida: $HOME_DIR"; return 1 ;; esac
  case "$target" in
    "$HOME_DIR"/*) rm -rf -- "$target" ;;
    *) warn "cancellazione rifiutata fuori dalla cartella privata: $target"; return 1 ;;
  esac
}

pip_install() {
  # pip_install [--upgrade] PACCHETTO...
  if [ "$PIP_MODE" = "uv" ] || [ ! -x "$VENV_DIR/bin/pip" ]; then
    ensure_uv || return 1
    "$UV_BIN" pip install --quiet --python "$VENV_PY" "$@" >&2
  else
    "$VENV_PY" -m pip install --quiet --disable-pip-version-check "$@" >&2
  fi
}

module_of() {
  # nome del modulo importabile corrispondente a un pacchetto di base
  case "$1" in
    prompt_toolkit) echo prompt_toolkit ;;
    cli-anything-hub) echo "" ;;
    *) echo "$1" ;;
  esac
}

pkg_version() {
  "$VENV_PY" -c "import sys
from importlib.metadata import version, PackageNotFoundError
try:
    print(version(sys.argv[1]))
except PackageNotFoundError:
    sys.exit(1)" "$1" 2>/dev/null
}

# ----------------------------------------------------------------------------
# Software reale: nomi noti -> eseguibili candidati e pacchetti di sistema
# ----------------------------------------------------------------------------
soft_execs() {
  case "$1" in
    libreoffice) echo "libreoffice soffice" ;;
    blender)     echo "blender" ;;
    gimp)        echo "gimp gimp-console" ;;
    inkscape)    echo "inkscape" ;;
    shotcut)     echo "melt melt-7 shotcut" ;;
    kdenlive)    echo "melt melt-7 kdenlive" ;;
    melt)        echo "melt melt-7" ;;
    audacity)    echo "sox audacity" ;;
    sox)         echo "sox" ;;
    obs-studio|obs) echo "obs" ;;
    ffmpeg)      echo "ffmpeg" ;;
    imagemagick) echo "magick convert" ;;
    freecad)     echo "freecadcmd FreeCADCmd freecad" ;;
    qgis)        echo "qgis_process qgis" ;;
    krita)       echo "krita" ;;
    musescore)   echo "mscore mscore3 musescore musescore3 mscore4portable" ;;
    godot)       echo "godot godot4 godot3" ;;
    drawio)      echo "drawio draw.io" ;;
    *)           echo "$1" ;;
  esac
}

soft_packages() {
  # pacchetti per il gestore corrente; stringa vuota se non noti
  local n="$1"
  case "$PKG_MGR" in
    apt-get)
      case "$n" in
        libreoffice) echo "libreoffice" ;;
        blender) echo "blender" ;;
        gimp) echo "gimp" ;;
        inkscape) echo "inkscape" ;;
        shotcut|kdenlive|melt) echo "melt ffmpeg" ;;
        audacity|sox) echo "sox libsox-fmt-all" ;;
        obs-studio|obs) echo "obs-studio" ;;
        ffmpeg) echo "ffmpeg" ;;
        imagemagick) echo "imagemagick" ;;
        freecad) echo "freecad" ;;
        qgis) echo "qgis" ;;
        krita) echo "krita" ;;
        musescore) echo "musescore3" ;;
        godot) echo "godot3" ;;
        *) echo "" ;;
      esac ;;
    dnf|yum|zypper)
      case "$n" in
        libreoffice|blender|gimp|inkscape|ffmpeg|freecad|qgis|krita|sox) echo "$n" ;;
        shotcut|kdenlive|melt) echo "mlt ffmpeg" ;;
        audacity) echo "sox" ;;
        obs-studio|obs) echo "obs-studio" ;;
        imagemagick) echo "ImageMagick" ;;
        musescore) echo "musescore" ;;
        godot) echo "godot" ;;
        *) echo "" ;;
      esac ;;
    pacman)
      case "$n" in
        libreoffice) echo "libreoffice-fresh" ;;
        blender|gimp|inkscape|ffmpeg|freecad|qgis|krita|sox|imagemagick|musescore|godot) echo "$n" ;;
        shotcut|kdenlive|melt) echo "mlt ffmpeg" ;;
        audacity) echo "sox" ;;
        obs-studio|obs) echo "obs-studio" ;;
        *) echo "" ;;
      esac ;;
    apk)
      case "$n" in
        libreoffice|blender|gimp|inkscape|ffmpeg|sox|imagemagick|krita) echo "$n" ;;
        shotcut|kdenlive|melt) echo "mlt ffmpeg" ;;
        audacity) echo "sox" ;;
        *) echo "" ;;
      esac ;;
    brew)
      case "$n" in
        libreoffice) echo "--cask libreoffice" ;;
        blender) echo "--cask blender" ;;
        gimp) echo "--cask gimp" ;;
        inkscape) echo "--cask inkscape" ;;
        shotcut|kdenlive|melt) echo "mlt ffmpeg" ;;
        audacity|sox) echo "sox" ;;
        obs-studio|obs) echo "--cask obs" ;;
        ffmpeg|imagemagick) echo "$n" ;;
        freecad) echo "--cask freecad" ;;
        qgis) echo "--cask qgis" ;;
        krita) echo "--cask krita" ;;
        musescore) echo "--cask musescore" ;;
        godot) echo "--cask godot" ;;
        drawio) echo "--cask drawio" ;;
        *) echo "" ;;
      esac ;;
    *) echo "" ;;
  esac
}

find_exec() {
  local c
  for c in "$@"; do
    if command -v "$c" >/dev/null 2>&1; then command -v "$c"; return 0; fi
  done
  # Posizioni tipiche di macOS per le applicazioni installate come .app
  if [ "$OS_NAME" = "Darwin" ]; then
    for c in "$@"; do
      local p
      for p in /Applications/*.app/Contents/MacOS/"$c"; do
        [ -x "$p" ] && { echo "$p"; return 0; }
      done
    done
  fi
  return 1
}

key_of() { printf '%s' "$1" | tr '[:lower:]-. ' '[:upper:]___'; }

# ----------------------------------------------------------------------------
# Esecuzione
# ----------------------------------------------------------------------------
SUMMARY=()
add() { SUMMARY+=("$1"); }
BASE_FAIL=0
SOFT_FAIL=0

add "BOOTSTRAP_VERSION=2.1"
add "MODE=$([ "$CHECK_ONLY" = "1" ] && echo check || echo install)"
add "OS=$OS_NAME"
add "ARCH=$ARCH_NAME"
add "HOME_DIR=$HOME_DIR"
add "ROOT_PRIVILEGES=$([ "$CAN_ROOT" = "1" ] && echo yes || echo no)"
add "PACKAGE_MANAGER=${PKG_MGR:-none}"
add "PACKAGE_MANAGER_USABLE=$([ "$PKG_USABLE" = "1" ] && echo yes || echo no)"
add "SYSTEM_INSTALL_ALLOWED=$([ "$ALLOW_SYSTEM" = "1" ] && echo yes || echo no)"

# --- Python e ambiente virtuale ---------------------------------------------
if venv_healthy; then
  PYTHON_SOURCE="existing-venv"
  [ -x "$VENV_DIR/bin/pip" ] || PIP_MODE="uv"
elif [ "$CHECK_ONLY" = "1" ]; then
  BASE_FAIL=1
else
  mkdir -p "$HOME_DIR" || { log "impossibile creare $HOME_DIR"; BASE_FAIL=1; }
  if [ "$BASE_FAIL" = "0" ] && ! create_venv; then
    warn "impossibile ottenere un ambiente Python: nessun Python adeguato, nessun gestore di pacchetti utilizzabile e scaricamento di uv non riuscito"
    BASE_FAIL=1
  fi
fi

if venv_healthy; then
  add "PYTHON_STATUS=ok"
  add "PYTHON_SOURCE=$PYTHON_SOURCE"
  add "PYTHON_VERSION=$("$VENV_PY" -c 'import platform; print(platform.python_version())')"
  add "VENV_DIR=$VENV_DIR"
  add "VENV_PYTHON=$VENV_PY"
  add "VENV_ACTIVATE=$VENV_DIR/bin/activate"
else
  add "PYTHON_STATUS=missing"
  SYS_PY="$(find_system_python || true)"
  add "SYSTEM_PYTHON=${SYS_PY:-none}"
fi

# --- Pacchetti Python ---------------------------------------------------------
PIP_WANTED=("${BASE_PIP_PACKAGES[@]}")
[ "$WITH_HUB" = "1" ] && PIP_WANTED+=("$HUB_PACKAGE")
[ ${#EXTRA_PIP[@]} -gt 0 ] && PIP_WANTED+=("${EXTRA_PIP[@]}")

if venv_healthy; then
  MISSING=()
  for p in "${PIP_WANTED[@]}"; do
    pkg_version "$p" >/dev/null || MISSING+=("$p")
  done
  if [ "$CHECK_ONLY" = "0" ]; then
    if [ "$UPGRADE" = "1" ]; then
      log "aggiorno i pacchetti Python: ${PIP_WANTED[*]}"
      SPECS=(); for p in "${PIP_WANTED[@]}"; do SPECS+=("$(PIP_SPEC "$p")"); done
      pip_install --upgrade "${SPECS[@]}" || warn "aggiornamento dei pacchetti Python non riuscito"
    elif [ ${#MISSING[@]} -gt 0 ]; then
      log "installo i pacchetti Python mancanti: ${MISSING[*]}"
      # Uno alla volta, cosi' un pacchetto non disponibile non blocca gli altri.
      for p in "${MISSING[@]}"; do
        pip_install "$(PIP_SPEC "$p")" || warn "installazione di $p non riuscita"
      done
    fi
  fi
  for p in "${PIP_WANTED[@]}"; do
    k="PIP_$(key_of "$p")"
    if v="$(pkg_version "$p")"; then
      add "$k=$v"
    else
      add "$k=missing"
      # cli-anything-hub e i pacchetti aggiuntivi non sono dipendenze di base
      case " ${BASE_PIP_PACKAGES[*]} " in *" $p "*) BASE_FAIL=1 ;; *) SOFT_FAIL=1 ;; esac
    fi
  done
  if [ -x "$VENV_DIR/bin/cli-hub" ]; then add "CLI_HUB=$VENV_DIR/bin/cli-hub"; else add "CLI_HUB=missing"; fi
fi

# --- git ----------------------------------------------------------------------
if ! command -v git >/dev/null 2>&1; then
  case "$PKG_MGR" in
    "") : ;;
    *)  pkg_install git || true ;;
  esac
fi
if command -v git >/dev/null 2>&1; then add "GIT=$(command -v git)"
else add "GIT=missing"; [ "$ALLOW_SYSTEM" = "1" ] || add "GIT_REASON=needs-consent"; SOFT_FAIL=1; fi

# --- Software reale -----------------------------------------------------------
i=0
while [ $i -lt ${#SOFT_NAMES[@]} ]; do
  name="${SOFT_NAMES[$i]}"
  k="SOFTWARE_$(key_of "$name")"
  execs="${SOFT_EXECS[$i]}"; [ -n "$execs" ] || execs="$(soft_execs "$name")"
  pkgs="${SOFT_PKGS[$i]}";   [ -n "$pkgs" ]  || pkgs="$(soft_packages "$name")"
  # shellcheck disable=SC2086
  if path="$(find_exec $execs)"; then
    add "${k}_STATUS=present"; add "${k}_EXECUTABLE=$path"
  elif [ "$CHECK_ONLY" = "1" ]; then
    add "${k}_STATUS=missing"; add "${k}_REASON=check-only"; SOFT_FAIL=1
  elif [ "$PKG_USABLE" != "1" ]; then
    add "${k}_STATUS=missing"
    if [ -z "$PKG_MGR" ]; then add "${k}_REASON=no-package-manager"; else add "${k}_REASON=no-root-privileges"; fi
    [ -n "$pkgs" ] && add "${k}_PACKAGES=$pkgs"
    SOFT_FAIL=1
  elif [ -z "$pkgs" ]; then
    add "${k}_STATUS=missing"; add "${k}_REASON=unknown-package-use---package"; SOFT_FAIL=1
  elif [ "$ALLOW_SYSTEM" != "1" ]; then
    add "${k}_STATUS=missing"; add "${k}_REASON=needs-consent"; add "${k}_PACKAGES=$pkgs"; SOFT_FAIL=1
  else
    # shellcheck disable=SC2086
    pkg_install $pkgs || warn "installazione di $name non riuscita"
    hash -r 2>/dev/null || true
    # shellcheck disable=SC2086
    if path="$(find_exec $execs)"; then
      add "${k}_STATUS=installed"; add "${k}_EXECUTABLE=$path"; add "${k}_PACKAGES=$pkgs"
    else
      add "${k}_STATUS=missing"; add "${k}_REASON=install-failed"; add "${k}_PACKAGES=$pkgs"; SOFT_FAIL=1
    fi
  fi
  i=$((i + 1))
done

# --- Riepilogo ------------------------------------------------------------------
if [ "$BASE_FAIL" = "1" ]; then RESULT="base-dependencies-missing"; RC=4
elif [ "$SOFT_FAIL" = "1" ]; then RESULT="partial"; RC=3
else RESULT="ok"; RC=0
fi
add "RESULT=$RESULT"
add "EXIT_CODE=$RC"
printf '%s\n' "${SUMMARY[@]}"
exit $RC
