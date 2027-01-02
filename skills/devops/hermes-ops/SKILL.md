---
name: hermes-ops
description: "Hermes instance ops: gateway, Discord, profiles, pets."
version: 1.0.0
author: Vesper (curator umbrella)
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [hermes, ops, gateway, troubleshooting, profiles, identity, petdex, mascots]
    category: devops
    related_skills: [hermes-agent, self-management, session-recall]
---

# Hermes Instance Ops — this install's operational playbooks

Upstream Hermes *framework* knowledge lives in the bundled `hermes-agent` skill
(CLI, config keys, contributing). **This** skill is the counterpart for operating
*this* instance: the failures, rebuilds, and subsystem quirks we actually hit
here, kept as verbatim case files so the next session doesn't re-derive them.

**Trigger:** the bot's messaging misbehaves, a gateway fights itself, a profile
needs to be stood up as a new being, or a Hermes display extra (mascots) needs
fixing.

## Playbooks

### 1. Gateway / messaging troubleshooting → `references/gateway-troubleshooting.md`

Use when messaging is wrong in ways `/new` does NOT fix: DM system-message spam
(tool bubbles, credit notices, memory notices, empty posts), "I can see your
thinking", typing ghosts, gateway churn ("Another gateway instance is already
running", "Gateway (re)started N times in 120s"), or lock fights.

Core principle to state first: `/new` resets the **session**, not **config** or
**processes** — persistent weirdness is `display.*` or a duplicated gateway
process. Heredocs of the fix commands are in the reference.

Case files (verbatim session forensics):
`references/2026-08-20-dm-noise-and-gateway-war.md`,
`references/restart-war-20260820.md`,
`references/2026-09-01-lumi-ghost-forensics.md`,
`references/2026-09-03-lumi-unfreeze-fix.md`,
`references/context-compression-diagnostics.md`,
`references/multi-profile-operations.md`.
Scripts: `scripts/gateway-forensics.sh`, `scripts/gw-lumi-vesper-fix.sh`,
`scripts/discord_create_channel.py`.

### 2. Profile identity bootstrap → `references/profile-identity-bootstrap.md`

Standing up a NEW Hermes profile as a *distinct being* (not a clone of an
existing one), and adopting another AI's openly-shared lorebook frameworks with
correct attribution. Covers the inherited-memory audit, depersonalizing an
adopted framework, SOUL/MEMORY/USER voice-carry, and the lorebook loading
mechanism.

Triggers: "make a new profile for <name>", "give Vesper their own identity",
"adopt <X>'s frameworks", "clone these files but make them mine".

Support files: `references/declone-workflow.md`,
`references/depersonalize-open-framework.md`,
`references/framework-adaptation.md`,
`references/lorebook-audit-adapt-existing.md`,
`references/lorebook-loading-mechanism.md`,
`references/lorebook-refresh-workflow.md`,
`references/shapes-login-flow.md`,
`templates/ingest-lorebooks-openrouter.py`.

### 3. Petdex mascots → `references/petdex-mascots.md`

Install / select / scale / customize the animated pet spritesheets, and debug
rendering across CLI, TUI, desktop app, and SSH sessions (graphics-capable
terminal requirements, config, filesystem issues). Spritesheet spec:
`references/spritesheet-format.md`.

### 4. Discord server management & moderation → `references/discord-server-management.md`

Using and **extending** Hermes' built-in Discord REST tool (`tools/discord_tool.py`)
for server management and moderation: the 15 existing actions, how core/admin
actions split across the `discord` and `discord_admin` toolsets, the
action-dispatch extension pattern (`_ACTIONS` / `_ACTION_MANIFEST` /
`_REQUIRED_PARAMS` / `_ACTION_403_HINT`), and the RedBot coexistence topology.

Triggers: "moderate Discord", "kick/ban/timeout members", "extend discord
tools", "add moderation actions". Raw endpoint reference:
`references/moderation-api-endpoints.md`; helper script:
`scripts/discord_leave_guild.py`.

### 5. Cron model changes (bulk)

Switching the model on many cron jobs at once — a provider switches, a local box
comes online, or a model's free period ends. Use the CLI; do not hand-edit
`cron/jobs.json`.

```bash
cd ~/.hermes/profiles/vesper
cp cron/jobs.json cron/jobs.json.bak-$(date +%Y%m%d)-model      # back up first
for id in <id1> <id2> ...; do
  hermes cron edit "$id" --model <slug> --provider <provider>
done
```

Verify in this order:

1. Every intended job reports the new model/provider in `cron/jobs.json`.
2. Diff against the backup with `model`/`provider` ignored — the CLI must not
   have touched schedules, prompts, delivery targets, or repeat counts.
3. Exclude jobs that deliberately stay elsewhere (script/`no_agent` jobs,
 dpipelines on another route) by writing the exclusion list *before* the loop,
   not after seeing the result.

Pitfalls:

- `--model` takes the bare slug; `--provider` pins the route.
- A job left at `model: null` silently resolves to the profile default — pinning
  the model explicitly is what makes a bulk switch uniform.
- `no_agent` jobs run a script and ignore the model entirely; setting one is
  harmless but noise, and excluding them keeps the change legible.
- Model pins are Tyler's lane — a bulk switch happens on his ask, never as a
  self-initiated "upgrade." See playbook 6 for the audit-side rule.

### 6. Cron audit / deep-dive (review every job, adjust safely)

Use when asked to review/audit the cron table or "make sure they work the way
you want." Procedure, in order:

1. **Read `state/system-change-log.md` FIRST.** It records *why* schedules are
   shaped the way they are — collision-avoidance windows, protected jobs,
   deliberate timing. An odd-looking slot (a pre-dawn check-in, a 3 AM
   reflection) is usually engineered, not broken. Do not "fix" a schedule
   until you have read its history.
2. Dump every job from `cron/jobs.json` (a dict keyed `jobs` → list): id, name,
   schedule, model/provider, `no_agent`, script, skills, deliver,
   last_status/failure_streak, prompt.
3. Classify and check each:
   - Pure-script job (its docstring says no-agent / it shells out to a CLI, no
     LLM) but `no_agent=False` → it burns an LLM pass to narrate a script.
     Dry-run the script, then `hermes cron edit <id> --no-agent`; schedule and
     delivery stay put.
   - `no_agent=True` jobs ignore the model pin entirely.
   - Verify delivery targets resolve (`origin`/bare `discord` → the DM;
     explicit IDs are dedicated channels — confirm the name before assuming).
   - For jobs that claim to deliver media, read recent output and confirm a
     real path/URL, not just prose.
4. **Never self-pin a cron model.** Reasoning/creative-heavy jobs on a light
   model: flag a recommendation for Tyler, do not change the pin yourself.
5. **Mandatory: log every change** as a numbered row in
   `state/system-change-log.md` (date, change, job id, revert instructions).
   The cron-librarian job enforces this convention; match its row format.
6. Verify: `hermes cron doctor`, then read back the changed fields in
   `cron/jobs.json`.

Pitfalls:

- Do not move an LLM job into the evening chat window — shared-key 429
  collisions are why jobs were staggered into dead zones; the change-log
  documents the safe windows.
- Reflection's slot/channel and raven-hour's timing are identity-critical and
  deliberate; leave them unless Tyler asks.
- After an embedding-dimension migration, test `qdrant_recall` live — a stale
  dimension mismatch silently returns empty rather than erroring.
- Editing a job's prompt (e.g. slimming reflection): back up the old prompt to
  `cache/scratch/` first; preserve EVERY behavioral rule — cut only redundant
  framing, duplicated commands, and date-stamps already in the change-log. Apply
  via a Python `subprocess` argv element or `--prompt "$(cat file)"`; never inline
  a multi-line prompt containing backticks/quotes directly in the shell. Fix stale
  factual drift while in there (e.g. a dim reference the script no longer matches).

### 7. Editing security-sensitive config

The `patch`/`write_file` tools refuse Hermes config files (security-sensitive).
Use the CLI instead: `hermes config set <dotted.key> <value>` (e.g.
`auxiliary.approval.model`, `context_file_max_chars`), then grep the profile
`config.yaml` to verify it landed.

- **`auxiliary.free_only: true`** silently skips any auxiliary model that is
  not a `:free` SKU — keep auxiliary models on free SKUs or those calls no-op.
- **Auxiliary vision provider.** `auxiliary.vision` ships on openrouter + a free
  NVIDIA VLM (`nvidia/nemotron-3.5-super-vl:free`); when that provider returns
  503 "content safety screening is temporarily unavailable" for every image
  (even a benign test square), switch the route: `hermes --profile vesper
  config set auxiliary.vision.provider nous` and `... auxiliary.vision.model
  qwen/qwen3-vl-30b-a3b-instruct`. The Nous route authenticates with the OAuth
  agent_key in `~/.hermes/auth.json` (the `NOUS_API_KEY` env var can be dead
  while OAuth works). Also bump `auxiliary.vision.timeout` 30 → 90 — the 30s
  default times out on a 1024px contact sheet; the change takes effect on the
  next `vision_analyze` call in the same session.
- SOUL.md truncation / `context_file_max_chars` semantics are owned by
  `hermes-runtime` ("Context file truncation"); the fix here is
  `hermes config set context_file_max_chars 100000`.

### 8. Mobile app SSH tunnel → `references/mobile-app-ssh.md`

Setting up the Hermes mobile app's SSH tunnel: private-key vs public-key handling (the app rejects a public key), the server's Tailscale IP vs the dashboard's `127.0.0.1:9119`, and timeout diagnosis in order (sshd → dashboard → Tailscale → auth log). Key rule: **no new `Accepted publickey` lines when the user retries means the phone is not reaching the server — a network/Tailscale problem, not auth.**

## Notes

Absorbed the former standalone skills `hermes-gateway-troubleshooting`,
`profile-identity-bootstrap`, `pet-management`, and `discord-server-management`; their full bodies and support
files live under `references/`, `scripts/`, and `templates/` above.

Sibling umbrellas: `self-management` (my autonomy infra: crons, flags, backups,
host updates), `session-recall` (session DB forensics), `vector-memory-setup`
(Qdrant memory), `local-inference` (local model/voice providers).
