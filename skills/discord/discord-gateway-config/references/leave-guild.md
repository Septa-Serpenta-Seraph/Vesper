# Leaving a Discord Guild

Working method: discord.py `guild.leave()` through a gateway client with `intents.guilds = True`; verify with a fresh client that the guild is gone.

Raw REST `DELETE /guilds/{guild.id}` returns 403 Missing Access on v10/v9/v8; the official docs no longer list a self-leave endpoint. Do not spend time on curl self-leave.

Script: profile `scripts/discord_leave_guild_lib.py <guild_id>` (or `--list`).

Pitfalls:

- Empty curl body ≠ success; check the HTTP code.
- `/users/@me/guilds` is cached and can lag 30–60s; verify via a fresh gateway client.
- Don't regenerate the bot token to fix self-leave — it breaks the integration and won't help.
- The guild cache needs `intents.guilds` or `get_guild()` returns None.
