# Istruzioni per la redazione degli abstract

Ogni lotto `batch/bNN.txt` contiene schede che iniziano con `### ID n`. Ogni scheda riporta organo, numero e ruolo dell'entità. Seguono tre parti:
- l'oggetto ricavato dall'epigrafe;
- la parte finale della motivazione, circa 7.000 caratteri;
- il dispositivo.

## Contenuto dell'abstract

Scrivi in italiano giuridico sobrio, tra 60 e 110 parole, in prosa continua. Indica:

1. l'atto o la questione controversa, ad esempio un'annotazione nel casellario informatico, una sanzione, un diniego di accesso, una delibera, un'esclusione da gara o un appello contro una sentenza di primo grado;
2. la ratio decidendi essenziale, cioè la ragione per cui il giudice decide come decide;
3. l'esito: accoglie, accoglie in parte, respinge, improcedibile, cessata materia, inammissibile, irricevibile, estinzione.

Aggiungi una «materia» breve, al massimo sei parole, ad esempio «Casellario informatico – falsa dichiarazione». Serve come etichetta di filtro.

## Vincoli

- Usa solo quanto risulta dalla scheda. Non integrare norme, numeri, date o nomi a memoria.
- Se la motivazione disponibile non basta a ricostruire la ratio, scrivi «motivazione non ricostruibile dal testo esaminato» invece di supporla. Vale anche per le pronunce di rito, dove la ratio è solo processuale.
- Se il ruolo dell'entità nella vicenda non emerge dalla scheda, dichiaralo nell'abstract.
- Se motivazione e dispositivo non coincidono, ad esempio sulle spese o sull'esito di singole domande, riporta l'esito del dispositivo e segnala l'incoerenza.
- Dati personali: non riportare nomi di persone fisiche private né dati che le identifichino. Lascia «-OMISSIS-» o usa «la ricorrente» o «l'appellante». Enti pubblici e società che compaiono in chiaro possono essere nominati. Uno studio associato che porta il nome di un professionista va trattato come persona fisica.
- Ogni abstract deve stare in piedi da solo. Non usare rinvii come «vedi scheda 409» o «come sopra»: quando due provvedimenti sono paralleli, cita l'altro con organo e numero.
- Stile: niente formule enfatiche, elenchi ritmati a tre, frasi di riempimento, aggettivi valutativi sul giudice o sulle parti.

## Formato di uscita

Scrivi `batch/aNN.json`, con lo stesso numero del lotto, come JSON UTF-8 valido:

```json
{
  "12": {"materia": "Casellario informatico – falsa dichiarazione", "abstract": "Il TAR esamina l'annotazione disposta dall'Autorità ..."},
  "13": {"materia": "...", "abstract": "..."}
}
```

Includi tutti gli ID del lotto. Al termine riferisci quanti abstract hai scritto e quali ID presentano problemi: rito, ruolo non chiaro, incoerenze, doppioni.
