# Reading a Discord channel

Script: `/home/lumi/.hermes/scripts/read_discord_channel.py <channel_id> [limit]` (default 50). It uses discord.py from the Hermes venv and inserts the venv site-packages path itself.

Critical: `DISCORD_BOT_TOKEN` is not available in `execute_code` or fresh shells. Use:

```bash
set -a && source /home/lumi/.hermes/.env && set +a && python3 /home/lumi/.hermes/scripts/read_discord_channel.py <channel_id> [limit]
```

Plain `source` sets but does not export; the child python3 won't see the token. The token prints masked but is complete.

Output is JSON with channel name, messages (id, author, author_id, content, timestamp, attachments, embeds). Bot needs Read Messages + View Channel. If the script says the token is not set, you forgot `set -a`.
