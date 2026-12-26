# Editing / Redacting a Discord Message via discord.py

No native edit tool: to fix a leaked secret or correct a prior message, use discord.py against the bot token from `~/.hermes/.env`.

Use the Hermes venv python — system `python3` lacks the `discord` module:
`/home/lumi/.hermes/hermes-agent/venv/bin/python`.

```python
import os, asyncio, discord
token = None
with open(os.path.expanduser("~/.hermes/.env")) as f:
    for line in f:
        line = line.strip()
        if line.startswith("DISCORD_BOT_TOKEN="):
            token = line.split("=", 1)[1].strip().strip('"').strip("'")
            break
channel_id = 1406369800401322197   # #🏠・lumi's-house
message_id = <TARGET_MSG_ID>       # from discord fetch_messages
new_content = "<redacted / corrected text>"

client = discord.Client(intents=discord.Intents.default())
@client.event
async def on_ready():
    ch = client.get_channel(channel_id)
    msg = await ch.fetch_message(message_id)
    await msg.edit(content=new_content)
    print("EDITED_OK")
    await client.close()
asyncio.run(client.start(token))
```

Get `message_id` via the `discord` tool `fetch_messages` (the triggering message id is also surfaced in the prompt). Run with the Hermes venv python; `EDITED_OK` confirms success.
