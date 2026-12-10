# Note tecniche sul motore «Decisioni e pareri»

Rilevate il 20 ottobre 2026. Servono per diagnosticare e correggere `scripts/ga.py` se il sito cambia.

## Pagina e modulo

- Pagina: `https://www.giustizia-amministrativa.it/web/guest/dcsnprr`, portlet Liferay.
- Il modulo ha `id` che termina con `provvedimentiForm`. I nomi dei campi hanno il prefisso `_decisioni_pareri_web_DecisioniPareriWebPortlet_INSTANCE_<id>_`, dove `<id>` è variabile e va letto dalla pagina.
- L'`action` del modulo contiene il token `p_auth`, legato alla sessione. Si ottiene con una GET della pagina, usando la stessa sessione HTTP e gli stessi cookie.
- L'invio del modulo con una POST, dallo script, restituisce la pagina senza risultati. Funziona invece la GET di paginazione: URL della pagina con `p_p_lifecycle=1`, `javax.portlet.action=search`, tutti i campi, `changePage=true`, `cur=<pagina>`, `delta=60` e `p_auth`.

## Campi, senza prefisso

| Campo | Significato | Valori |
|---|---|---|
| `searchtextProvvedimenti` | ricerca libera | testo |
| `searchAllWords` | tutte le parole | testo |
| `searchAnyWords` | almeno una parola | testo |
| `searchNotWords` | parole escluse | testo |
| `searchPhrase` | frase esatta | testo |
| `pageSize` | risultati per pagina | 20, 40, 60 |
| `TipoProvvedimentoItem` | tipo | vuoto, Decreto, Ordinanza, Parere, Sentenza, P (Adunanza Plenaria), C (Adunanza Generale) |
| `sedeProvvedimenti` | sede | vuoto, «Consiglio di Stato», «C.G.A.R.S», nome della città sede del TAR |
| `asSearchMode` | modalità | `provv` (anno/numero provvedimento) o `nrg` (registro generale) |
| `DataYearItem`, `numeroProvvedimenti` | anno e numero del provvedimento | |
| `DataNrgItem`, `numeroNrg` | anno e numero del ricorso | |

## Risultati

- Il totale compare in `<h2>Trovati <strong>N</strong> risultati</h2>`.
- Ogni risultato è un blocco `.ricerca--item__footer` che contiene:
  - il link `mdp.giustizia-amministrativa.it/visualizza/?nodeRef=&schema=<sede>&nrg=<RG>&nomeFile=<numero>_01.(pdf|html)&subDir=Provvedimenti`;
  - la riga «SENTENZA sede di …, sezione …, numero provv.: …»;
  - lo snippet `.snippet`;
  - «Numero ricorso: …»;
  - l'ECLI.
- Lo stesso provvedimento può comparire più volte con R.G. diversi, nei ricorsi riuniti. Si deduplica per organo, numero e tipo.

## Testi

- `_01.pdf`: PDF testuale, con l'intestazione «Pubblicato il gg/mm/aaaa».
- `_01.html`: in realtà un XML, `text/xml`, con foglio di stile `Sentenze.xsl`. Il testo si estrae con un parser XML. La data di deposito compare nei metadati iniziali, dopo l'orario di firma.
- Per i file `.html` non esiste la variante `.pdf`: il server restituisce una pagina d'errore HTML.
- Il dominio `portali.giustizia-amministrativa.it` presenta a volte certificati non verificabili. Usare `mdp.`.
- I link `mdp.` sono accessibili senza sessione e con CORS aperto. Si possono quindi leggere anche da browser, con `fetch` dalla pagina del motore.

## Diagnosi rapida

1. GET della pagina: il modulo esiste? Il prefisso è cambiato?
2. Nel browser, con una ricerca manuale, l'URL del link «pagina 2» ha ancora la stessa forma?
3. La struttura del blocco risultato è cambiata? Verificare i selettori `.ricerca--item__footer` e `.snippet`.
