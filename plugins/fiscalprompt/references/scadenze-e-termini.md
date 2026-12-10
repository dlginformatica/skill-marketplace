# Scadenze fiscali, decadenze e termini — zona ad alto rischio

Un errore su un termine di impugnazione o su una scadenza è l'errore peggiore che questa
skill possa commettere: non è emendabile, genera responsabilità professionale e può
pregiudicare definitivamente la posizione del cliente (un ricorso tardivo rende l'atto
definitivo; un versamento omesso genera sanzioni; un ravvedimento calcolato male ne
vanifica il beneficio). Per questo qui vige un regime più severo che nel resto della
skill.

## Regola zero: mai affermare un termine o una scadenza a memoria

Qualunque termine tu creda di conoscere ("il ricorso si propone entro 60 giorni") va
**sempre** verificato prima di essere scritto in una risposta, perché termini e scadenze
vengono modificati di continuo (riforma fiscale, decreti attuativi, proroghe annuali,
milleproroghe). Il metodo:

1. Individua nella `mappa-normativa.md` la norma che fissa il termine.
2. Verifica il testo vigente su Normattiva/def.finanze.it (versione applicabile al
   periodo rilevante).
3. Per le scadenze di adempimento dell'anno in corso, controlla anche lo scadenzario
   ufficiale dell'Agenzia delle Entrate (sezione "Scadenzario fiscale") o l'ultima
   proroga eventualmente intervenuta.
4. Dichiara nella risposta la fonte usata e la data della verifica.

Le tabelle qui sotto servono a **orientare la ricerca** (quale norma cercare), non a
rispondere direttamente: i valori indicati sono un promemoria da confermare, mai un dato
da riportare senza verifica.

## Mappa di orientamento — termini del contenzioso e del procedimento

| Situazione | Norma da verificare | Promemoria (da confermare) |
|---|---|---|
| Ricorso alla CGT di primo grado | art. 21 D.Lgs. 546/1992 | 60 gg dalla notifica dell'atto |
| Sospensione da accertamento con adesione | art. 6 D.Lgs. 218/1997 | +90 gg sul termine di ricorso |
| Sospensione feriale | L. 742/1969 | 1-31 agosto (si applica al processo tributario, non ai versamenti) |
| Costituzione in giudizio del ricorrente | art. 22 D.Lgs. 546/1992 | 30 gg dalla notifica del ricorso |
| Appello alla CGT di secondo grado | artt. 38, 51 D.Lgs. 546/1992 | 60 gg da notifica sentenza; termine lungo 6 mesi |
| Ricorso per cassazione | art. 62 D.Lgs. 546/1992 + c.p.c. | 60 gg / termine lungo |
| Decadenza accertamento imposte dirette | art. 43 DPR 600/1973 | 31.12 del 5° anno succ. alla dichiarazione (7° se omessa) |
| Decadenza accertamento IVA | art. 57 DPR 633/1972 | come sopra |
| Decadenza notifica cartella | art. 25 DPR 602/1973 | varia per tipo di ruolo |
| Decadenza registro/successioni | artt. 76 DPR 131/1986; 27 D.Lgs. 346/1990 | verificare per fattispecie |
| Istanza di rimborso versamenti diretti | art. 38 DPR 602/1973 | 48 mesi dal versamento |
| Rimborso IVA / eccedenze | artt. 30, 38-bis DPR 633/1972 | in dichiarazione / termini specifici |
| Autotutela obbligatoria | art. 10-quater L. 212/2000 | casi tassativi; silenzio-rigetto impugnabile |
| Dichiarazione integrativa | art. 2, c. 8 DPR 322/1998 | entro i termini di decadenza dell'accertamento |
| Ravvedimento operoso | art. 13 D.Lgs. 472/1997 | riduzioni scaglionate nel tempo (regime post D.Lgs. 87/2024 per violazioni dal 1.9.2024) |

Attenzione alle **cause speciali di proroga o raddoppio** dei termini di decadenza
(violazioni penali per i periodi ante 2016, adesioni, definizioni agevolate, proroghe
COVID per gli anni interessati): quando calcoli una decadenza, verifica sempre se il
periodo d'imposta rientra in un regime speciale.

## Mappa di orientamento — scadenzario degli adempimenti ricorrenti

I termini dichiarativi e di versamento sono stati rimodulati dal D.Lgs. 1/2024 e
correttivi, e cambiano con le proroghe annuali. Norme base da verificare:

| Adempimento | Norma da verificare | Promemoria (da confermare per l'anno) |
|---|---|---|
| Dichiarazione redditi e IRAP (invio) | art. 2 DPR 322/1998 | 31 ottobre anno successivo |
| Dichiarazione IVA annuale | art. 8 DPR 322/1998 | febbraio-30 aprile |
| Modello 770 / CU | art. 4 DPR 322/1998 | CU 16 marzo; 770 31 ottobre |
| Saldo e primo acconto imposte | art. 17 DPR 435/2001 | 30 giugno (+30 gg con 0,40%); proroghe ISA/forfettari frequenti |
| Secondo acconto | art. 17 DPR 435/2001 | 30 novembre |
| Liquidazioni IVA e LIPE | art. 1 DPR 100/1998; art. 21-bis D.L. 78/2010 | 16 del mese / trimestrali |
| Versamenti unitari F24 | art. 17 ss. D.Lgs. 241/1997 | giorno 16 |
| Esterometro/fatture, corrispettivi | art. 1 D.Lgs. 127/2015 | trasmissioni telematiche |
| IMU | L. 160/2019, c. 738 ss. | 16 giugno / 16 dicembre |
| Adesione CPB | D.Lgs. 13/2024 (come modificato) | termine variato più volte: verificare sempre |

Regola pratica: se la scadenza cade di sabato o giorno festivo, per i versamenti e gli
adempimenti telematici opera di regola il differimento al primo giorno lavorativo
successivo (art. 7, c. 1, lett. h, D.L. 70/2011; art. 18 D.Lgs. 241/1997) — ma
**verificalo per il singolo adempimento**, le eccezioni esistono.

## Computo delle date: sempre via bash, mai a mente

```bash
# giorno di notifica + 60 giorni
date -d "2026-03-12 + 60 days" +%A' '%d' '%B' '%Y
# quanti giorni tra due date
echo $(( ($(date -d 2026-06-01 +%s) - $(date -d 2026-03-12 +%s)) / 86400 ))
```

Dopo il calcolo meccanico, applica i correttivi giuridici — che il computer non conosce —
verificandoli sul testo di legge:

- **Dies a quo**: il giorno iniziale (di regola la notifica) non si conta; il termine
  decorre dal giorno successivo (art. 155 c.p.c., applicabile al processo tributario ex
  art. 1, c. 2, D.Lgs. 546/1992).
- **Sospensione feriale (1-31 agosto)**: si applica ai termini **processuali** (ricorso,
  costituzione, appello, memorie) — non alle scadenze di versamento né ai termini del
  procedimento amministrativo, salvo previsioni specifiche (es. sospensione estiva dei
  termini di risposta a documenti da controlli automatizzati: art. 7-quater D.L.
  193/2016, e art. 37, c. 11-bis per i versamenti dal 1° al 20 agosto). Se il periodo
  calcolato attraversa agosto, ricalcola e mostra entrambi i passaggi.
- **Cumulo adesione + feriale**: il termine di ricorso sospeso per adesione (90 gg) si
  combina con la sospensione feriale; l'ordine e il cumulo vanno calcolati passo passo,
  con giurisprudenza di supporto — è uno dei calcoli più insidiosi della materia.
- **Proroga per giorno festivo**: verifica il regime del singolo termine (processuale vs
  versamento).
- **Ravvedimento**: la misura della riduzione dipende dal tempo trascorso dalla
  violazione — calcola i giorni con bash e verifica lo scaglione sull'art. 13 D.Lgs.
  472/1997 vigente per la data della violazione.

## Come presentare il risultato

Quando rispondi su un termine o una scadenza, mostra sempre: la norma verificata (con
fonte e data), il calcolo esplicito passo per passo (incluso l'eventuale attraversamento
di agosto o il cumulo con l'adesione), il risultato, e questa avvertenza rafforzata:

> Il computo dei termini dipende da elementi che solo il fascicolo può confermare (data
> esatta di notifica, tipo di atto, eventuali sospensioni o regimi speciali). Questo
> calcolo è un supporto: la verifica finale del termine spetta al professionista prima di
> qualunque scadenza o deposito.

Non arrotondare mai la prudenza verso la scadenza più lontana: se tra due letture
possibili una porta a un termine più breve, evidenzia quella più breve come riferimento
operativo e segnala il dubbio.
