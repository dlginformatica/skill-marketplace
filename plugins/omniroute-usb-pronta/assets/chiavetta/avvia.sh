#!/bin/bash
# Avvio di Claude Code dalla chiavetta (Linux e macOS). Uso: ./avvia.sh [cartella di lavoro] [opzioni di claude]
QUI="$(cd "$(dirname "$0")" && pwd)"
CONF="$QUI/dati/avvio.conf"
errore() { echo "ERRORE: $*" >&2; exit 1; }
valore() { sed -n "s/^$1=//p" "$CONF" | head -n 1 | tr -d '\r'; }

[ -f "$CONF" ] || errore "manca dati/avvio.conf: ripeti la preparazione della chiavetta."
USO="$(valore USO)"; INDIRIZZO="$(valore INDIRIZZO)"; MODELLO="$(valore MODELLO)"; CONTESTO="$(valore CONTESTO)"

case "$(uname -s)" in Linux) S=linux;; Darwin) S=darwin;; *) errore "sistema non previsto: $(uname -s)";; esac
case "$(uname -m)" in x86_64|amd64) A=x64;; arm64|aarch64) A=arm64;; *) errore "processore non previsto: $(uname -m)";; esac
[ "$S" = linux ] && ls /lib/ld-musl-* >/dev/null 2>&1 && A="$A-musl"
CLAUDE="$QUI/programmi/$S-$A/claude"
[ -f "$CLAUDE" ] || errore "la chiavetta non contiene Claude Code per $S-$A."
[ -x "$CLAUDE" ] || chmod +x "$CLAUDE" 2>/dev/null
[ -x "$CLAUDE" ] || errore "il sistema non permette di eseguire programmi da questa chiavetta (montaggio noexec)."

export CLAUDE_CONFIG_DIR="$QUI/dati/claude" DISABLE_AUTOUPDATER=1 CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1
mkdir -p "$CLAUDE_CONFIG_DIR"
# le credenziali del computer ospite non devono essere usate
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL ANTHROPIC_MODEL CLAUDE_CODE_OAUTH_TOKEN

CARTELLA="$QUI/lavoro"
if [ -n "$1" ] && [ -d "$1" ]; then CARTELLA="$(cd "$1" && pwd)"; shift; fi

if [ "$USO" != account ]; then
  if [ -s "$QUI/dati/chiave.txt" ]; then
    CHIAVE="$(head -n 1 "$QUI/dati/chiave.txt" | tr -d ' \r')"
  else
    printf 'Chiave (non viene mostrata ne salvata): '; read -rs CHIAVE; echo
    CHIAVE="$(printf %s "$CHIAVE" | tr -d ' \r')"
  fi
  [ -n "$CHIAVE" ] || errore "chiave mancante."
fi
case "$USO" in
  account) ;;
  anthropic) export ANTHROPIC_API_KEY="$CHIAVE" ;;
  omniroute|altro)
    export ANTHROPIC_BASE_URL="$INDIRIZZO" ANTHROPIC_AUTH_TOKEN="$CHIAVE" CLAUDE_CODE_MAX_CONTEXT_TOKENS="${CONTESTO:-128000}"
    export ANTHROPIC_DEFAULT_OPUS_MODEL="$MODELLO" ANTHROPIC_DEFAULT_SONNET_MODEL="$MODELLO" ANTHROPIC_DEFAULT_HAIKU_MODEL="$MODELLO"
    if command -v curl >/dev/null; then
      # la chiave passa da un file di configurazione su stdin, non dagli argomenti visibili agli altri programmi
      ESITO="$(printf 'header = "Authorization: Bearer %s"\n' "$CHIAVE" | curl -s -m 10 -o /dev/null -w '%{http_code}' -K - "$INDIRIZZO/v1/models")"
      case "$ESITO" in
        000) errore "nessuna risposta da $INDIRIZZO. Se usi OmniRoute, avvialo su questo computer." ;;
        401|403) errore "chiave rifiutata da $INDIRIZZO." ;;
      esac
    fi ;;
  *) errore "USO non previsto in dati/avvio.conf: $USO" ;;
esac
[ -n "$MODELLO" ] && export ANTHROPIC_MODEL="$MODELLO"
echo "Claude Code dalla chiavetta | uso: $USO ${INDIRIZZO:+| $INDIRIZZO }${MODELLO:+| modello: $MODELLO }| cartella: $CARTELLA"
cd "$CARTELLA" || errore "cartella di lavoro non raggiungibile."
exec "$CLAUDE" "$@"
