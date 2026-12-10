#!/usr/bin/env bash
# verifica-ambiente.sh — skill craft-anything per Cowork, versione 2.1 (2026-12-04)
# Classificazione: USO INTERNO
#
# Controllo non distruttivo: accerta se craft-anything-cli e' raggiungibile
# nell'ambiente in cui la sessione esegue i comandi e ne riporta la versione.
# Non installa nulla, non modifica alcuna configurazione, non apre alcun target.
#
# Uso:
#   bash scripts/verifica-ambiente.sh            # ricerca e versione
#   bash scripts/verifica-ambiente.sh --doctor   # in aggiunta esegue "doctor" (sola lettura)
#
# Codici di uscita: 0 programma trovato ed eseguibile; 1 programma non trovato;
# 2 programma trovato ma non eseguibile o senza risposta a --version.

set -u

esegui_doctor=0
if [ "${1:-}" = "--doctor" ]; then
  esegui_doctor=1
fi

echo "== Ambiente =="
echo "sistema: $(uname -s 2>/dev/null || echo sconosciuto) $(uname -m 2>/dev/null || echo)"
echo "utente:  $(id -un 2>/dev/null || echo sconosciuto)"
echo "home:    ${HOME:-non definita}"

trovato=""
if command -v craft-anything-cli >/dev/null 2>&1; then
  trovato="$(command -v craft-anything-cli)"
else
  for candidato in \
    "${CRAFT_ANYTHING_BIN_DIR:-/nonexistent}/craft-anything-cli" \
    "${HOME:-/nonexistent}/.local/bin/craft-anything-cli" \
    "${HOME:-/nonexistent}/.cargo/bin/craft-anything-cli" \
    "/usr/local/bin/craft-anything-cli" \
    "/usr/bin/craft-anything-cli"; do
    if [ -x "$candidato" ]; then
      trovato="$candidato"
      break
    fi
  done
fi

echo
echo "== craft-anything-cli =="
if [ -z "$trovato" ]; then
  echo "esito: NON TROVATO"
  echo "Il programma non e' nel PATH ne' nelle posizioni consuete di questo ambiente."
  echo "Nota: una registrazione MCP usa il percorso assoluto del programma, quindi gli"
  echo "strumenti possono essere disponibili alla sessione anche se questo controllo fallisce."
  echo "Per installarlo automaticamente: bash scripts/installa-aggiorna.sh"
  exit 1
fi

echo "percorso: $trovato"
if ! versione="$("$trovato" --version 2>&1)"; then
  echo "esito: TROVATO MA NON ESEGUIBILE"
  echo "$versione"
  exit 2
fi
echo "versione: $versione"
echo "esito: DISPONIBILE"

if [ "$esegui_doctor" -eq 1 ]; then
  echo
  echo "== doctor (sola lettura) =="
  "$trovato" --output-format text doctor || echo "doctor ha restituito un codice diverso da zero: $?"
fi

exit 0
