---
titolo: Scoring RICE, ICE e viralità stimata per content pipeline
progetto: skill-content-extraction
versione: v.1.0
data: 2026-05-24
autori: Gaetano Giarrusso (committente), Claude (operatore)
classificazione: USO INTERNO
---

# 05 — Scoring RICE, ICE e viralità stimata

Questo file definisce i tre punteggi assegnati a ogni idea estratta. La skill mostra sempre i tre punteggi affiancati e annota le divergenze significative (>2 punti su 10 fra RICE e ICE, oppure viralità molto più alta o più bassa della media RICE/ICE).

## 1. RICE

Formula: RICE = (Reach x Impact x Confidence) / Effort

Definizioni:

- Reach (1-10): audience potenziale raggiungibile sulla piattaforma con il formato proposto. Normalizzata: 1 = poche centinaia, 5 = decine di migliaia, 10 = centinaia di migliaia o più nel mercato italiano.
- Impact (1-10): forza dell'idea sul pubblico. 1 = curiosità marginale, 5 = utilità pratica chiara, 10 = potenziale di cambiare convinzioni o comportamenti.
- Confidence (1-10): fiducia nella stima. 1 = scommessa, 5 = ipotesi argomentata, 10 = base dati robusta.
- Effort (1-10): ore-uomo di scrittura ed eventuale produzione. Si normalizza dividendo le ore reali per 0,5 (esempio: 4 ore = 8 di Effort, 1 ora = 2 di Effort, 0,5 ore = 1).

Esempio:
- Reach 7, Impact 8, Confidence 6, Effort 4 (2 ore di scrittura): RICE = (7 x 8 x 6) / 4 = 84.

Scala interpretativa:
- RICE > 80: top priorità.
- 40-80: priorità media.
- < 40: bassa, da considerare riserva.

## 2. ICE

Formula: ICE = (Impact + Confidence + Ease) / 3

Definizioni:

- Impact (1-10): come sopra.
- Confidence (1-10): come sopra.
- Ease (1-10): inverso del costo di esecuzione. 1 = molto faticoso, 10 = produzione istantanea.

Esempio:
- Impact 8, Confidence 6, Ease 6: ICE = (8 + 6 + 6) / 3 = 6,67.

Scala interpretativa:
- ICE > 7: top priorità.
- 5-7: priorità media.
- < 5: bassa.

ICE serve come secondo parere indipendente: la formula non è dominata dall'Effort, quindi evita di sovrappesare idee facili ma poco impattanti.

## 3. Viralità stimata (0-100)

Formula: V = somma cappata a 100 di sette contributi.

| Fattore | Contributo massimo | Criterio di valutazione |
|---|---|---|
| Forza del gancio | 25 | 25 se il gancio supera il "test 3s" su utente naive; 0 se il gancio è debole o convenzionale |
| Novità del punto di vista | 15 | 15 se l'idea contraddice una credenza diffusa con argomenti; 0 se ripete un luogo comune |
| Controversia controllata | 10 | 10 se la posizione divide pubblico in modo costruttivo; 0 se non polarizza nessuno |
| Utilità pratica immediata | 15 | 15 se l'idea fornisce qualcosa di applicabile entro 24h; 0 se è puramente speculativa |
| Carica emotiva | 15 | 15 se evoca un'emozione forte e coerente (rabbia costruttiva, orgoglio, sollievo); 0 se neutra |
| Format nativo della piattaforma | 10 | 10 se il formato è il più performante del momento sulla piattaforma scelta; 0 se è fuori contesto |
| Tempismo (newsjacking, cicli stagionali) | 10 | 10 se l'idea sfrutta un momento attuale rilevante; 0 se è indifferente al tempo |

Esempio:
- Gancio forte 22, novità 12, controversia 5, utilità 12, emotività 8, format nativo 10, tempismo 5.
- V = 22 + 12 + 5 + 12 + 8 + 10 + 5 = 74.

Scala interpretativa:
- 80-100: alta probabilità di propagazione organica oltre il follower base.
- 60-79: buona probabilità di alta reach all'interno del pubblico nativo.
- 40-59: contenuto solido, reach prevalentemente entro il proprio pubblico.
- < 40: contenuto utile ma non propagatorio; valutarne il ruolo di brand building o nurture.

Onestà intellettuale: il punteggio di viralità è una stima ragionata, non una previsione. La skill comunica sempre l'incertezza (+/- 20 punti).

## 4. Matrice di prioritizzazione

A valle del calcolo dei tre punteggi, la skill posiziona ogni idea in una matrice a quattro quadranti:

|  | Effort basso | Effort alto |
|---|---|---|
| Impact alto | Quick win | Big bet |
| Impact basso | Nice-to-have | Trappola |

Regole operative:

- Quick win: priorità 1, schedulare entro la settimana.
- Big bet: priorità 2, schedulare entro due settimane con risorse adeguate.
- Nice-to-have: priorità 3, riserve attivabili o riempitivo nelle settimane scariche.
- Trappola: non eseguire, salvo motivazione strategica esplicita scritta nelle note di esecuzione.

## 5. Calendario auto-generato

La skill, una volta calcolati i tre punteggi e popolata la matrice, propone un calendario settimanale o mensile così:

- Lunedì: una "quick win" della piattaforma con audience attiva il lunedì.
- Mercoledì: una "big bet" se in pipeline.
- Venerdì: contenuto leggero o quick win.
- Sabato/Domenica: spazio social-prioritario (Instagram, TikTok, Threads).

La regola è ammorbidita se l'utente ha indicato una frequenza diversa: in tal caso la skill aderisce alla cadenza dichiarata e ridistribuisce.

## 6. Onestà nelle divergenze

Se RICE e ICE divergono in modo significativo (oltre 2 punti dopo normalizzazione 0-10), o se la viralità stimata si discosta oltre 25 punti dalla media RICE/ICE, la skill annota la divergenza in cella "Note di esecuzione" e suggerisce: "questa idea è instabile: verificare il punto di rottura prima di programmare".

Fine scoring.
