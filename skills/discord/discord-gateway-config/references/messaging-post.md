# Posting to Discord (bot API via curl)

Token: `DISCORD_BOT_TOKEN` in `~/.hermes/.env`. The `.env` does not use `export`, so plain `source` does not export to child processes — use `set -a; source ...; set +a` before any terminal call. `execute_code` does not inherit shell env at all.

Single message:

```bash
set -a; source /home/lumi/.hermes/.env; set +a
curl -s -w '\n%{http_code}' -X POST \
  https://discord.com/api/v10/channels/<CHANNEL_ID>/messages \
  -H "Authorization: Bot $DISCORD_BOT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content": "Your message here"}'
```

Long messages: Discord caps at 2000 chars. Split on blank lines first, then hard-split at ~1900, send parts ~1.1s apart, and print the HTTP code per part. An empty body is not success — check `%{http_code}`: 401 means token bad, 403 means missing permissions, 429 means rate limit (back off).

Pitfalls:

- Token display is masked (`MTM2Nz...dn4A`) but the full value works.
- `MEDIA:` is for image attachments; plain text posts use the JSON body above.
- Rate limits: ~5 messages/5s; be respectful, add 1.1s between sends.
- Markdown works in `content`: `**bold**`, `*italic*`, `__underline__`, `~~strike~~`, `\n\n` for paragraphs.
