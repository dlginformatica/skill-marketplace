# 07. Collegare Claude a un Paperclip in rete

Vale per un server raggiungibile via HTTPS, con account e accesso (`authenticated`). L'installazione locale di questa skill non lo consente, perché non ha utenti veri: lì si usa lo script.

## Collegamento

L'utente apre nel pannello **Connectors, Assistant Connection (MCP), Set up** e segue le istruzioni. Per Claude Code:

`claude mcp add --transport http paperclip https://INDIRIZZO/mcp/paperclip`

L'accesso avviene nel browser con l'account della persona. Per la sola consultazione si concede solo la lettura. Nessuna chiave va nell'indirizzo.

## Uso

1. `paperclip_connection` dice con quale persona e azienda si lavora: chiamalo per primo e copia l'identificativo esatto.
2. **Rivedere la squadra**: `paperclip_list_agents`, `paperclip_search_tasks`, `paperclip_pending_approvals`. Riferisci lavori, blocchi, decisioni attese.
3. **Delegare**: scegli l'agente, scrivi un'attività autosufficiente, avvisa che può partire lavoro a pagamento, ottieni il sì, poi `paperclip_create_task` con un UUID nuovo in `requestId`. In caso di dubbio sull'esito cerca l'attività prima di riprovare e riusa lo stesso UUID.
4. **Seguire**: `paperclip_read_task`, `paperclip_list_deliverables`, `paperclip_read_document`. `paperclip_add_comment` può risvegliare l'agente.
5. Le approvazioni si decidono nel pannello: da qui se ne dà solo il collegamento.

Questo collegamento non è stato provato: servono un server pubblico e un account. I nomi degli strumenti vengono dai testi d'origine in `origine/mcp/`.
