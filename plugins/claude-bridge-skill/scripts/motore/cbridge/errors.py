"""Spiegazione degli errori: causa probabile e rimedio, in parole semplici.

Usato dalla riga di comando (sotto la riga [errore]) e dalla finestra (nel messaggio
di errore). Il testo originale resta sempre visibile: la spiegazione si aggiunge.
"""

from __future__ import annotations

import re
from typing import List, Optional, Tuple

# (espressione cercata nel messaggio, causa probabile, rimedio)
RULES: List[Tuple[str, str, str]] = [
    (r"IMPRONTA TLS DIVERSA",
     "l'altro PC presenta un certificato diverso da quello registrato all'abbinamento: "
     "certificato rigenerato, reinstallazione, oppure un altro computer allo stesso "
     "indirizzo",
     "se l'altro PC e' stato reinstallato o ha rigenerato il certificato, ripetere "
     "l'abbinamento con PIN; altrimenti non procedere e verificare la rete"),
    (r"firma non valida|segreto diverso|rifiutato l'autenticazione",
     "i due PC non condividono piu' lo stesso segreto (abbinamento rifatto su un solo "
     "lato o configurazione ripristinata)",
     "ripetere l'abbinamento: `cbridge pin` sull'altro PC, poi `cbridge connect IP --pin "
     "PIN` (o finestra > PC collegati)"),
    (r"orologio fuori finestra",
     "l'ora dei due PC differisce di piu' di qualche minuto",
     "sincronizzare l'ora: Impostazioni di Windows > Data e ora > Sincronizza ora"),
    (r"non raggiungibile|Connection refused|actively refused|rifiutata|timed out|"
     r"timeout|errore di rete|connessione con .* persa|No route to host|"
     r"Network is unreachable",
     "l'altro PC e' spento, Claude Bridge non e' in ascolto la', l'indirizzo e' cambiato "
     "o un firewall blocca la porta",
     "sull'altro PC avviare Claude Bridge (finestra > Avvia server, o avvio automatico); "
     "poi `cbridge doctor` su entrambi i PC per controllare porta e firewall; se i PC sono "
     "su reti diverse usare Tailscale (manuale, capitolo 5.1)"),
    (r"rete non ammessa",
     "l'altro PC accetta connessioni solo da alcune reti (server.allow_networks)",
     "aggiungere la rete di questo PC all'elenco allow_networks dell'altro PC, o svuotarlo"),
    (r"non configurato su|non ha il progetto|progetti assenti sul peer",
     "il progetto non e' sincronizzato su uno dei due PC",
     "inviarlo con Trasferimento > Invia, oppure sfogliare i progetti dell'altro PC "
     "(Trasferimento > Sfoglia tutti i progetti)"),
    (r"sync bloccato per sicurezza",
     "risultano cancellati molti file in un colpo solo: spesso una cartella spostata, "
     "un disco non collegato o una cartella svuotata per errore",
     "controllare che la cartella del progetto sia al suo posto; se la cancellazione e' "
     "voluta, rieseguire con --allow-mass-delete"),
    (r"gia' in sync|sync in corso",
     "un altro sync dello stesso progetto e' in corso", "attendere qualche secondo e riprovare"),
    (r"Permission denied|Accesso negato|PermissionError|WinError 5\b|Errno 13",
     "Windows o un altro programma impedisce la scrittura del file (file aperto, "
     "sola lettura, antivirus, cartella protetta)",
     "chiudere i programmi che usano il file e riprovare; se il progetto e' prenotato da "
     "un altro PC, prenderlo in carico prima di modificarlo"),
    (r"No space left|spazio insufficiente|WinError 112\b|Errno 28",
     "il disco di destinazione e' pieno", "liberare spazio e ripetere il sync"),
    (r"impronta|hash .*non corrispondente|alterat",
     "il contenuto e' arrivato diverso da quello atteso (file cambiato durante il "
     "trasferimento o connessione disturbata)",
     "ripetere il sync: i file vengono riletti e verificati di nuovo"),
    (r"porta .* in uso|Address already in use|WinError 10048",
     "la porta del server e' gia' usata da un'altra copia di Claude Bridge o da un altro "
     "programma",
     "chiudere l'altra copia (anche un server 2.x avviato con Python) oppure cambiare "
     "porta in Questo PC > Cambia porta"),
    (r"non accetta richieste di condivisione",
     "sull'altro PC la condivisione su richiesta e' spenta",
     "su quel PC: finestra > Opzioni > Condivisione con i PC abbinati > spuntare la richiesta di condivisione, oppure "
     "aggiungere il progetto la'"),
]


def explain(message: str) -> Optional[Tuple[str, str]]:
    for pat, cause, remedy in RULES:
        if re.search(pat, message or "", re.IGNORECASE):
            return cause, remedy
    return None


def friendly(message: str) -> str:
    """Messaggio originale seguito da causa probabile e rimedio, se riconosciuti."""
    ex = explain(message)
    if not ex:
        return message
    return f"{message}\n\nCausa probabile: {ex[0]}.\nCosa fare: {ex[1]}."
