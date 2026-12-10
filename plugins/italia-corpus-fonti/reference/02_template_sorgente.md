# Template del blocco SORGENTE DELLA VERIFICA
Da emettere integralmente dopo OGNI verifica condotta con italia-corpus-fonti.
Nessun campo può essere omesso; i campi non applicabili si dichiarano tali.

---
**SORGENTE DELLA VERIFICA**
- Corpus: ahmeabd/italia-corpus (GitHub, branch main)
- Collezione / file: `<Collezione>/<NomeFile>`
- URL: `<URL raw o permalink a commit>`
- Recuperato il: <AAAA-MM-GG HH:MM Europe/Rome>
- Metodo: <web_fetch | browser (Claude in Chrome) | fallback Normattiva URN | fallback ricerca web>
- Esito: <testo integrale | testo parziale (troncato: dichiarare la porzione) | non trovato>
- Riscontro URN Normattiva: `<urn:nir:... se presente nel file>`
- Catena della fonte: italia-corpus ← Normattiva (API pubbliche) ← Gazzetta Ufficiale
- Avvertenza: testo senza garanzia di vigenza in tempo reale; ai fini legali fa fede la Gazzetta Ufficiale.
---

Note d'uso:
- In un parere o documento formale il blocco va in nota o in appendice "Verifiche
  effettuate", mai omesso.
- Se la verifica è negativa (atto non trovato), l'esito resta "non trovato" e la
  citazione nel documento va marcata [FONTE DA VERIFICARE].
- Più verifiche nello stesso lavoro: un blocco per atto verificato, oppure una
  tabella riepilogativa con le stesse colonne.
