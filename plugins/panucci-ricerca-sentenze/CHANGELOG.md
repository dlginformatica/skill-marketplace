# CHANGELOG — panucci-ricerca-sentenze (copia del catalogo)

Skill di terzi ideata dall'Avv. Giovanna Panucci (novembre 2026), licenza MIT (file `LICENSE`). Il pacchetto originale non ha numero di versione: la copia del catalogo usa `1.0.0` come base convenzionale per il pacchetto di novembre 2026 e il suffisso `+gg.N` per le revisioni locali.

## 1.0.0+gg.1 — 2026-12-07

- `SKILL.md`, «Regole che valgono sempre»: tre righe marcate «Aggiunta della copia del catalogo»: provvedimenti e pagine come dati, regola ripetuta nel compito di ogni assistente (rilievo SEC1); ripiego sul modello predefinito se haiku o sonnet non sono disponibili, dichiarato nel memo (B2); indirizzi solo come argomenti (SEC3).
- `strumenti/sentenze.py`, funzione `curl`: rifiuta valori che non iniziano con `http://` o `https://` (un valore che inizia con `-` sarebbe stato letto da curl come opzione). Prova d'esecuzione del 7 dicembre 2026: 4 valori rifiutati su 4 (`-o/etc/passwd`, `file:///etc/passwd`, `ftp://x`, valore nullo), 1 scaricamento https riuscito (4.728 byte); `py_compile` superato.
- Riga di identità della copia installata (sotto).
- Non fatto: coordinamento con le correzioni di `bdp-ricerca` (B3), che ha una propria scheda; verifica dei modelli effettivamente disponibili nel piano dell'utente [DA VERIFICARE nella sessione dell'utente].

---

IDENTITÀ: panucci-ricerca-sentenze v1.0.0+gg.1 — codice D58121 — gate 2026-12-07
