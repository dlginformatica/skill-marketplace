# Mailchimp (`mailchimp`)

**A che cosa serve.** Gestisce elenchi, campagne, automazioni e rapporti.

| Voce | Valore |
|---|---|
| Comando | `cli-anything-mailchimp` |
| Serve | Chiave MAILCHIMP_API_KEY |
| Piattaforme | tutte |
| Variabili d'ambiente lette | `MAILCHIMP_API_KEY` |
| Uscita JSON | `cli-anything-mailchimp --json <sottocomando>` (l'opzione va prima del sottocomando) |
| Collaudo del 28 dicembre 2026 | installazione riuscita e comando avviato su Linux; 1 prove unitarie d'origine, 1 non superate. Prove eseguite senza il programma reale e senza rete. |

**Avvio.** `python scripts/cli_pronte.py installa mailchimp`, poi `python scripts/cli_pronte.py esegui mailchimp -- <argomenti>`. Le istruzioni d'installazione del testo d'origine (`pip install …`, `git clone`, `npx skills add`) non vanno seguite: puntano a pacchetti assenti da PyPI, vecchi o non bloccati.

**Attenzione**

- Una campagna inviata non si richiama.
- Contiene dati personali degli iscritti.

**Comandi che chiedono prima la conferma dell'utente**

`automations archive`, `automations create-automations-id-emails-id-queue`, `automations delete`, `automations pause`, `automations pause-all-emails`, `automations start`, `automations start-all-emails`, `batch-webhooks delete`, `batches create`, `batches delete`, `campaign-folders delete`, `campaigns cancel-send`, `campaigns create-resend`, `campaigns delete`, `campaigns delete-campaigns-id-feedback-id`, `campaigns pause`, `campaigns resume`, `campaigns schedule`, `campaigns send`, `campaigns test`, `campaigns unschedule`, `connected-sites delete`, `contacts archive`, `contacts forget`, `customer-journeys trigger`, `ecommerce delete`, `ecommerce delete-ecommerce-stores-id-carts-id`, `ecommerce delete-ecommerce-stores-id-carts-lines-id`, `ecommerce delete-ecommerce-stores-id-customers-id`, `ecommerce delete-ecommerce-stores-id-orders-id`, `ecommerce delete-ecommerce-stores-id-orders-id-lines-id`, `ecommerce delete-ecommerce-stores-id-products-id`, `ecommerce delete-ecommerce-stores-id-products-id-images-id`, `ecommerce delete-ecommerce-stores-id-products-id-variants-id`, `ecommerce delete-ecommerce-stores-id-promocodes-id`, `ecommerce delete-ecommerce-stores-id-promorules-id`, `file-manager delete`, `file-manager delete-file-manager-folders-id`, `landing-pages delete`, `landing-pages publish`, `landing-pages unpublish`, `lists create-members`, `lists delete`, `lists delete-lists-id-interest-categories-id`, `lists delete-lists-id-interest-categories-id-interests-id`, `lists delete-lists-id-members-id`, `lists delete-lists-id-members-id-notes-id`, `lists delete-lists-id-merge-fields-id`, `lists delete-lists-id-segments-id`, `lists delete-lists-id-segments-id-members-id`, `lists delete-lists-id-webhooks-id`, `lists delete-permanent`, `sms-campaigns cancel-send`, `sms-campaigns delete`, `sms-campaigns schedule`, `sms-campaigns send`, `surveys create-email`, `surveys publish`, `surveys unpublish`, `template-folders delete`, `templates delete`, `verified-domains delete`.

**Comandi realmente presenti** (rilevati dal programma installato; fanno fede rispetto al testo d'origine)

- `account-export`: `get`
- `account-exports`: `create`, `list`
- `activity-feed`: `list`
- `audiences`: `create`, `get`, `list`, `update`
- `authorized-apps`: `get`, `list`
- `automations`: `archive`, `create`, `create-automations-id-emails-id-queue`, `create-automations-id-removed-subscribers`, `delete`, `get`, `get-automations-id-emails-id`, `get-automations-id-emails-id-queue-id`, `get-automations-id-removed-subscribers-id`, `list`, `list-automations-id-emails`, `list-automations-id-emails-id-queue`, `list-automations-id-removed-subscribers`, `list-emails`, `pause`, `pause-all-emails`, `start`, `start-all-emails`, `update`
- `batch-webhooks`: `create`, `delete`, `get`, `list`, `update`
- `batches`: `create`, `delete`, `get`, `list`
- `campaign-folders`: `create`, `delete`, `get`, `list`, `update`
- `campaigns`: `cancel-send`, `create`, `create-campaigns-id-feedback`, `create-resend`, `delete`, `delete-campaigns-id-feedback-id`, `get`, `get-campaigns-id-feedback-id`, `list`, `list-campaigns-id-content`, `list-campaigns-id-feedback`, `list-campaigns-id-send-checklist`, `list-content`, `list-send-checklist`, `pause`, `replicate`, `resume`, `schedule`, `send`, `test`, `unschedule`, `update`, `update-campaigns-id-content`, `update-campaigns-id-feedback-id`
- `connected-sites`: `create`, `delete`, `get`, `list`, `verify-script-installation`
- `contacts`: `archive`, `forget`, `get`, `list`
- `conversations`: `get`, `get-conversations-id-messages-id`, `list`, `list-conversations-id-messages`
- `customer-journeys`: `trigger`
- `ecommerce`: `create`, `create-ecommerce-stores-id-carts`, `create-ecommerce-stores-id-carts-id-lines`, `create-ecommerce-stores-id-customers`, `create-ecommerce-stores-id-orders`, `create-ecommerce-stores-id-orders-id-lines`, `create-ecommerce-stores-id-products`, `create-ecommerce-stores-id-products-id-images`, `create-ecommerce-stores-id-products-id-variants`, `create-ecommerce-stores-id-promocodes`, `create-ecommerce-stores-id-promorules`, `delete`, `delete-ecommerce-stores-id-carts-id`, `delete-ecommerce-stores-id-carts-lines-id`, `delete-ecommerce-stores-id-customers-id`, `delete-ecommerce-stores-id-orders-id`, `delete-ecommerce-stores-id-orders-id-lines-id`, `delete-ecommerce-stores-id-products-id`, `delete-ecommerce-stores-id-products-id-images-id`, `delete-ecommerce-stores-id-products-id-variants-id`, `delete-ecommerce-stores-id-promocodes-id`, `delete-ecommerce-stores-id-promorules-id`, `get`, `get-ecommerce-stores-id-carts-id`, `get-ecommerce-stores-id-carts-id-lines-id`, `get-ecommerce-stores-id-customers-id`, `get-ecommerce-stores-id-orders-id`, `get-ecommerce-stores-id-orders-id-lines-id`, `get-ecommerce-stores-id-products-id`, `get-ecommerce-stores-id-products-id-images-id`, `get-ecommerce-stores-id-products-id-variants-id`, `get-ecommerce-stores-id-promocodes-id`, `get-ecommerce-stores-id-promorules-id`, `list`, `list-ecommerce-stores`, `list-ecommerce-stores-id-carts`, `list-ecommerce-stores-id-carts-id-lines`, `list-ecommerce-stores-id-customers`, `list-ecommerce-stores-id-orders`, `list-ecommerce-stores-id-orders-id-lines`, `list-ecommerce-stores-id-products`, `list-ecommerce-stores-id-products-id-images`, `list-ecommerce-stores-id-products-id-variants`, `list-ecommerce-stores-id-promocodes`, `list-ecommerce-stores-id-promorules`, `update`, `update-3`, `update-4`, `update-5`, `update-6`, `update-ecommerce-stores-id-carts-id`, `update-ecommerce-stores-id-carts-id-lines-id`, `update-ecommerce-stores-id-customers-id`, `update-ecommerce-stores-id-orders-id`, `update-ecommerce-stores-id-orders-id-lines-id`, `update-ecommerce-stores-id-products-id`, `update-ecommerce-stores-id-products-id-images-id`, `update-ecommerce-stores-id-products-id-variants-id`, `update-ecommerce-stores-id-promocodes-id`, `update-ecommerce-stores-id-promorules-id`
- `facebook-ads`: `get`, `list`
- `file-manager`: `create`, `create-file-manager-folders`, `delete`, `delete-file-manager-folders-id`, `get`, `get-file-manager-folders-id`, `list`, `list-file-manager-folders`, `list-file-manager-folders-files`, `update`, `update-file-manager-folders-id`
- `landing-pages`: `create`, `delete`, `get`, `list`, `list-landing-page-id-content`, `publish`, `unpublish`, `update`
- `lists`: `create`, `create-list-member-events`, `create-list-member-tags`, `create-lists-id`, `create-lists-id-interest-categories`, `create-lists-id-interest-categories-id-interests`, `create-lists-id-members`, `create-lists-id-members-id-notes`, `create-lists-id-merge-fields`, `create-lists-id-segments`, `create-lists-id-segments-id`, `create-lists-id-segments-id-members`, `create-lists-id-signup-forms`, `create-lists-id-webhooks`, `create-members`, `delete`, `delete-lists-id-interest-categories-id`, `delete-lists-id-interest-categories-id-interests-id`, `delete-lists-id-members-id`, `delete-lists-id-members-id-notes-id`, `delete-lists-id-merge-fields-id`, `delete-lists-id-segments-id`, `delete-lists-id-segments-id-members-id`, `delete-lists-id-webhooks-id`, `delete-permanent`, `get`, `get-lists-id-abuse-reports-id`, `get-lists-id-growth-history-id`, `get-lists-id-interest-categories-id`, `get-lists-id-interest-categories-id-interests-id`, `get-lists-id-members-id`, `get-lists-id-members-id-notes-id`, `get-lists-id-merge-fields-id`, `get-lists-id-segments-id`, `get-lists-id-surveys-id`, `get-lists-id-webhooks-id`, `list`, `list-list-member-tags`, `list-lists-id-abuse-reports`, `list-lists-id-activity`, `list-lists-id-clients`, `list-lists-id-growth-history`, `list-lists-id-interest-categories`, `list-lists-id-interest-categories-id-interests`, `list-lists-id-locations`, `list-lists-id-members`, `list-lists-id-members-id-activity`, `list-lists-id-members-id-activity-feed`, `list-lists-id-members-id-events`, `list-lists-id-members-id-goals`, `list-lists-id-members-id-notes`, `list-lists-id-merge-fields`, `list-lists-id-segments`, `list-lists-id-segments-id-members`, `list-lists-id-signup-forms`, `list-lists-id-surveys`, `list-lists-id-webhooks`, `list-preview-a-segment`, `list-search-tags-by-name`, `update`, `update-3`, `update-lists-id-interest-categories-id`, `update-lists-id-interest-categories-id-interests-id`, `update-lists-id-members-id`, `update-lists-id-members-id-notes-id`, `update-lists-id-merge-fields-id`, `update-lists-id-segments-id`, `update-lists-id-webhooks-id`
- `ping`: `list`
- `reporting`: `get`, `get-reporting-landing-pages-id`, `get-reporting-surveys-id`, `get-reporting-surveys-id-questions-id`, `get-reporting-surveys-id-responses-id`, `list`, `list-reporting-facebook-ads-id-ecommerce-product-activity`, `list-reporting-landing-pages`, `list-reporting-surveys`, `list-reporting-surveys-id-questions`, `list-reporting-surveys-id-questions-id-answers`, `list-reporting-surveys-id-responses`
- `reports`: `get`, `get-reports-id-abuse-reports-id-id`, `get-reports-id-click-details-id`, `get-reports-id-click-details-id-members-id`, `get-reports-id-email-activity-id`, `get-reports-id-open-details-id-members-id`, `get-reports-id-sent-to-id`, `get-reports-id-unsubscribed-id`, `list`, `list-click-details`, `list-domain-performance`, `list-email-activity`, `list-locations`, `list-open-details`, `list-reports-id-abuse-reports-id`, `list-reports-id-advice`, `list-reports-id-click-details`, `list-reports-id-click-details-id-members`, `list-reports-id-domain-performance`, `list-reports-id-ecommerce-product-activity`, `list-reports-id-eepurl`, `list-reports-id-email-activity`, `list-reports-id-locations`, `list-reports-id-open-details`, `list-reports-id-sent-to`, `list-reports-id-sub-reports-id`, `list-reports-id-unsubscribed`, `list-unsubscribed`
- `root`: `list`
- `search-campaigns`: `list`
- `search-members`: `list`
- `sms-campaigns`: `cancel-send`, `create`, `delete`, `get`, `list`, `list-sms-campaigns-id-content`, `schedule`, `send`, `update`, `update-sms-campaigns-id-content`
- `surveys`: `create-email`, `publish`, `unpublish`
- `template-folders`: `create`, `delete`, `get`, `list`, `update`
- `templates`: `create`, `delete`, `get`, `list`, `list-templates-id-default-content`, `update`
- `verified-domains`: `create`, `delete`, `get`, `list`, `verify`

---

## Testo d'origine (inglese, non modificato)

Da `skills/cli-anything-mailchimp/SKILL.md` di HKUDS/CLI-Anything, commit `34f5195`, licenza Apache-2.0. In caso di contrasto prevale la parte italiana.

````markdown
---
name: "cli-anything-mailchimp"
description: CLI harness for the Mailchimp Marketing API v3.0 — 303 commands across 30 resource groups (lists, campaigns, reports, automations, ecommerce, templates, and more). Supports JSON output and interactive REPL mode.
---

# cli-anything-mailchimp

## Identity

An agent-native CLI for the [Mailchimp Marketing API v3.0](https://mailchimp.com/developer/marketing/docs/fundamentals/), built on the [CLI-Anything](https://github.com/HKUDS/CLI-Anything) framework.

## What This CLI Does

- Manage **audiences (lists)** — create, update, delete lists; add/update/archive members; manage merge fields, segments, tags, and webhooks.
- Run **campaigns** — create, schedule, send, pause, replicate, and analyse email campaigns.
- Read **reports** — open rates, click rates, bounce stats, unsubscribes, email activity, geographic data.
- Control **automations** — create and manage automated email workflows.
- Manage **e-commerce** — stores, orders, customers, products, carts, and promo codes.
- Use **templates, file manager, landing pages, SMS campaigns, surveys**, and all other Marketing API resources.

## Prerequisites

- Python 3.10+
- `MAILCHIMP_API_KEY` environment variable set to your API key (including datacenter suffix, e.g. `abc123-us8`)

## Installation

```bash
# From the CLI-Anything repo (once merged):
pip install git+https://github.com/HKUDS/CLI-Anything.git#subdirectory=mailchimp/agent-harness

# During development:
cd mailchimp/agent-harness && pip install -e .
```

## Command Reference

### Root

| Command | Description |
|---|---|
| `cli-anything-mailchimp ping` | Health check — confirms API connectivity |
| `cli-anything-mailchimp root list` | Get account info |
| `cli-anything-mailchimp --json <cmd>` | Output any command as JSON |
| `cli-anything-mailchimp` | Launch interactive REPL |

### Lists (Audiences)

| Command | Description |
|---|---|
| `lists list` | List all audiences |
| `lists get <LIST_ID>` | Get audience info |
| `lists create --data '<json>'` | Create audience |
| `lists update <LIST_ID> --data '<json>'` | Update audience |
| `lists delete <LIST_ID>` | Delete audience |
| `lists list-lists-id-members <LIST_ID>` | List members |
| `lists get-lists-id-members-id <LIST_ID> <SUBSCRIBER_HASH>` | Get member by MD5 hash |
| `lists create-lists-id-members <LIST_ID> --data '<json>'` | Add member |
| `lists list-lists-id-merge-fields <LIST_ID>` | List merge fields |
| `lists create-lists-id-merge-fields <LIST_ID> --data '<json>'` | Add merge field |
| `lists list-lists-id-segments <LIST_ID>` | List segments |
| `lists list-list-member-tags <LIST_ID> <SUBSCRIBER_HASH>` | List member tags |
| `lists create-list-member-tags <LIST_ID> <SUBSCRIBER_HASH> --data '<json>'` | Add/remove member tags |
| `lists list-lists-id-webhooks <LIST_ID>` | List webhooks |
| `lists create-lists-id-webhooks <LIST_ID> --data '<json>'` | Add webhook |

### Campaigns

| Command | Description |
|---|---|
| `campaigns list` | List campaigns |
| `campaigns get <CAMPAIGN_ID>` | Get campaign info |
| `campaigns create --data '<json>'` | Create campaign |
| `campaigns update <CAMPAIGN_ID> --data '<json>'` | Update campaign settings |
| `campaigns delete <CAMPAIGN_ID>` | Delete campaign |
| `campaigns send <CAMPAIGN_ID>` | Send campaign immediately |
| `campaigns schedule <CAMPAIGN_ID> --data '<json>'` | Schedule campaign |
| `campaigns cancel-send <CAMPAIGN_ID>` | Cancel scheduled send |
| `campaigns pause <CAMPAIGN_ID>` | Pause RSS campaign |
| `campaigns resume <CAMPAIGN_ID>` | Resume RSS campaign |
| `campaigns replicate <CAMPAIGN_ID>` | Duplicate campaign |
| `campaigns list-content <CAMPAIGN_ID>` | Get campaign content |
| `campaigns list-send-checklist <CAMPAIGN_ID>` | Pre-send checklist |

### Reports

| Command | Description |
|---|---|
| `reports list` | List all campaign reports |
| `reports get <CAMPAIGN_ID>` | Get campaign summary report |
| `reports list-email-activity <CAMPAIGN_ID>` | Per-subscriber open/click activity |
| `reports list-click-details <CAMPAIGN_ID>` | Link click breakdown |
| `reports list-open-details <CAMPAIGN_ID>` | Per-subscriber opens |
| `reports list-unsubscribed <CAMPAIGN_ID>` | Unsubscribers |
| `reports list-locations <CAMPAIGN_ID>` | Geographic breakdown |
| `reports list-domain-performance <CAMPAIGN_ID>` | Per-domain stats |

### Automations

| Command | Description |
|---|---|
| `automations list` | List automations |
| `automations get <WORKFLOW_ID>` | Get automation info |
| `automations create --data '<json>'` | Create automation |
| `automations pause <WORKFLOW_ID>` | Pause automation |
| `automations start <WORKFLOW_ID>` | Start automation |
| `automations archive <WORKFLOW_ID>` | Archive automation |
| `automations list-emails <WORKFLOW_ID>` | List automation emails |

### E-commerce

| Command | Description |
|---|---|
| `ecommerce list-ecommerce-stores` | List stores |
| `ecommerce get <STORE_ID>` | Get store info |
| `ecommerce create --data '<json>'` | Add store |
| `ecommerce list-ecommerce-stores-id-orders <STORE_ID>` | List orders |
| `ecommerce list-ecommerce-stores-id-products <STORE_ID>` | List products |
| `ecommerce list-ecommerce-stores-id-customers <STORE_ID>` | List customers |
| `ecommerce list-ecommerce-stores-id-carts <STORE_ID>` | List carts |
| `ecommerce list-ecommerce-stores-id-promocodes <PROMO_RULE_ID> <STORE_ID>` | List promo codes |

### Other Resources

| Group | Description |
|---|---|
| `templates` | Email templates (list, get, create, update, delete) |
| `template-folders` | Template folders |
| `campaign-folders` | Campaign folders |
| `file-manager` | Files and folders in the file manager |
| `landing-pages` | Landing pages (list, create, publish, unpublish) |
| `sms-campaigns` | SMS campaigns (10 operations) |
| `surveys` | Surveys (list, get, publish) |
| `reporting` | Facebook ad and landing page reporting |
| `search-campaigns` | Search campaigns by query |
| `search-members` | Search members across all audiences |
| `batches` | Batch API operations |
| `batch-webhooks` | Batch operation webhooks |
| `verified-domains` | Email domain verification |
| `authorized-apps` | OAuth connected apps |
| `connected-sites` | Connected site integrations |
| `conversations` | Inbox conversations |
| `activity-feed` | Account activity feed |
| `account-exports` | Account data exports |

## JSON Output

All commands support `--json` at the root level:

```bash
# List all audiences as JSON
cli-anything-mailchimp --json lists list

# Get a campaign report as JSON
cli-anything-mailchimp --json reports get abc123def

# Pipe to jq — use the native Mailchimp field name for the resource
cli-anything-mailchimp --json lists list | jq '.lists[].name'
cli-anything-mailchimp --json campaigns list | jq '.campaigns[].id'
```

**Envelope shapes** (native Mailchimp API response — use the resource-specific key):

```json
// List endpoints — key matches the resource name (lists, campaigns, members, etc.)
{"lists": [...], "total_items": 42, "_links": [...]}
{"campaigns": [...], "total_items": 10, "_links": [...]}

// Single resource GET / POST / PATCH
{"id": "abc123", "name": "My List", ...}

// DELETE
{"ok": true, "message": "Deleted."}

// Error
{"ok": false, "message": "Resource Not Found: ...", "data": {...}}
```

## Common Agent Patterns

```bash
# Get account health
cli-anything-mailchimp --json ping | jq '.health_status'

# List all audience IDs and names
cli-anything-mailchimp --json lists list | jq '.lists[] | {id, name}'

# Find all subscribed members in an audience
cli-anything-mailchimp --json lists list-lists-id-members <list_id> --status subscribed | jq '.members[].email_address'

# Create a campaign and get its send checklist
cli-anything-mailchimp --json campaigns create --data '{"type":"regular","settings":{"subject_line":"Hello","from_name":"Me","reply_to":"me@example.com"}}' | jq '.id'
cli-anything-mailchimp --json campaigns list-send-checklist <campaign_id> | jq '.items[] | select(.result == false)'

# Get unsubscribes for a sent campaign
cli-anything-mailchimp --json reports list-unsubscribed <campaign_id> | jq '.unsubscribes[].email_address'

# Add a member to an audience (subscriber hash = MD5 of lowercased email)
cli-anything-mailchimp --json lists create-members <list_id> --data '{"email_address":"user@example.com","status":"subscribed"}'

# Search for a member across all audiences
cli-anything-mailchimp --json search-members list --query "user@example.com" | jq '.exact_matches.members[]'
```

## Interactive REPL

Run `cli-anything-mailchimp` with no arguments to enter the REPL:

```
◆  cli-anything · Mailchimp
   v0.1.0
   Type help for commands, quit to exit

◆ mailchimp ❯ ping
  ✓ {"health_status": "Everything's Chimpy!"}

◆ mailchimp ❯ --json lists list
{"lists": [...], "total_items": 3, "_links": [...]}

◆ mailchimp ❯ quit
```

## Notes

- **Subscriber hash**: Mailchimp identifies members by the MD5 hash of their lowercased email. Compute with `python -c "import hashlib; email='email@example.com'; print(hashlib.md5(email.strip().lower().encode()).hexdigest())"`.
- **Body payloads**: All POST/PATCH/PUT commands accept `--data '<json>'`. See [Mailchimp API docs](https://mailchimp.com/developer/marketing/api/) for the schema of each endpoint.
- **Datacenter**: Your API key ends in `-us8`, `-eu2`, etc. The CLI extracts this automatically — include it in `MAILCHIMP_API_KEY`.
- **Rate limits**: The Marketing API rate-limits at 10 concurrent connections and a rolling per-account limit. For bulk operations, use the `batches` group.
````
