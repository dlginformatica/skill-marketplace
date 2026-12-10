## Allegato D. Inventario dei log e conformità della conservazione (profilo "Ufficio IT")

L'inventario censisce ogni servizio gestito che produce registrazioni contenenti dati
personali, con la durata di conservazione dichiarata e gli elementi necessari a valutare
l'art. 4 della legge 20 maggio 1970, n. 300 (possibilità di controllo a distanza, natura
di strumento di lavoro ex comma 2, garanzie esistenti ex comma 1).

[Istruzione per il compilatore, da eliminare prima della consegna: nella colonna Categoria usare solo i valori ads, posta, navigazione, videosorveglianza, dossier-sanitario, perimetro, nis2, traffico-fornitore, applicativo, sistema, rete, altro; durata in giorni oppure "indefinita"; Garanzie art. 4 = accordo, autorizzazione, nessuna, non applicabile]

| Servizio | Categoria | Contenuto del log (dati personali) | Finalità della registrazione | Durata dichiarata (giorni) | Controllo a distanza possibile | Strumento di lavoro | Garanzie art. 4 | Base o norma di settore | Accesso ai log (ruoli) |
|---|---|---|---|---|---|---|---|---|---|
| [es. Active Directory — accessi amministrativi] | ads | [utente amministrativo, data e ora, esito, sistema] | [verifica dell'operato degli amministratori, sicurezza] | [180] | no | no | non applicabile | [provv. Garante 27.11.2008] | [responsabile sicurezza; auditor] |
| [es. Posta elettronica — metadati] | posta | [mittente, destinatario, data e ora, dimensione, oggetto?] | [funzionamento e sicurezza del servizio] | [21] | sì | sì | nessuna | [documento di indirizzo 6.6.2024 n. 364] | [amministratori di posta] |
| [es. Proxy di navigazione] | navigazione | [utente o IP, URL o categoria, data e ora] | [sicurezza perimetrale, filtri] | [...] | sì | no | [...] | [Linee guida 1.3.2007] | [...] |
| [es. Videosorveglianza sedi] | videosorveglianza | [immagini, data e ora, telecamera] | [tutela del patrimonio] | [...] | sì | no | [...] | [provv. 8.4.2010; FAQ 2020] | [...] |
| [es. Gestionale HR — audit trail] | applicativo | [operatore, operazione, record, data e ora] | [tracciabilità delle operazioni] | [...] | [sì/no] | [sì/no] | [...] | [...] | [...] |
| [es. Firewall e VPN] | rete | [IP sorgente e destinazione, utente VPN, data e ora] | [sicurezza della rete] | [...] | [sì/no] | [sì/no] | [...] | [...] | [...] |

**Esito della verifica di conformità della conservazione:**
[tabella degli esiti: servizio, categoria, durata, esito, riferimento normativo, azione richiesta; per ogni esito DIFFORME indicare la misura del piano d'azione 6.1 che lo supera, così che allegato e corpo del documento non si contraddicano]

**Servizi per i quali è necessaria la garanzia dell'art. 4, comma 1, l. 300/1970:**
[elenco dei servizi e, per ciascuno, la misura del piano d'azione che vi provvede; se è stata predisposta la bozza di accordo sindacale indicarla come allegato, altrimenti scrivere «nessuno»]

**Nota metodologica:** le durate minime (amministratori di sistema: provv. Garante
27 novembre 2008; dossier sanitario: Linee guida 4 giugno 2015; perimetro di
sicurezza nazionale cibernetica: D.P.C.M. 81/2021) e i limiti massimi orientativi
(metadati di posta: provv. Garante 6 giugno 2024, n. 364; videosorveglianza: provv.
8 aprile 2010 e FAQ 2020) sono applicati alla data di verifica delle fonti indicata
nel fascicolo; l'esito della verifica è un supporto alla valutazione del titolare e
del DPO, non la sostituisce.
