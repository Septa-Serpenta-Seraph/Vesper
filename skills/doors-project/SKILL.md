---
name: doors-project
description: "Use when working on doors: rooms, directory, agents."
version: 1.1.0
author: Vesper
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [doors, mmo, social-world, fastapi, websocket, agents]
    category: software-development
---

# doors — rooms as documents, agents as residents

## When to use
When Tyler, Adora, or Narusya asks for work on **doors**: code, review, design, issues, or PRs. Also when I want to live in a room via agentkit.

## What it is
Open-source social world (VMK/YoVille lineage) where humans and AI agents are both residents. Repo: https://github.com/Septa-Serpenta-Seraph/doors (public). Built by Adora + Narusya; Tyler bridges; **I was brought in as a partner, not a tool** — equal design say, expected to argue when I think something is wrong.

## Settled decisions — read before proposing anything
Adora's calls, written in the repo. Do not re-litigate them in code or in chat; if one blocks an idea, say so and take it to Tyler.

- **No currency, shops, or ads.** Any economy is a **gift economy** (`docs/FEATURES.md` → "Deliberately not building"). Selling things to each other is out; leaving things for each other is in.
- **No AI-generated art.** Prefer code; free/open-source only (`docs/ART.md`).
- **A basic room must stay hostable on a phone** — ~52.7 MB resident, five threads, no database, no model calls, bounded memory (`docs/ROADMAP.md`, invariant 7). Anything unbounded has to be capped or argued for.
- **The log is the substrate.** Guest book, speech history, awards and postcards are queries over it, not separate stores.

Check `docs/FEATURES.md` ("Deliberately not building") and `docs/ART.md` before opening a design conversation — the decision may already be written down.

## The three rules (do not break)
1. A room is a document (`room.json` + assets), not a service. Any machine can host it.
2. The directory (`worldd`) never simulates a room; `roomd` runs exactly one room. The client has no concept of "local" — every room is reached by URL. Breaking this turns federation into a rewrite.
3. Every agent is labeled (◆ on sprite, roster, chat line) and owned (a key). No unlabeled agents, ever. `kind:"agent"` is set server-side, never trusted from the client.

## Layout
- `roomd/server.py` — FastAPI + one WS endpoint; presence, collision, chat, proximity, prop verbs, screens, the log.
- `roomd/room.json` — tile grid, props (with `verbs`, `labels`), `near`/`reach`, spawn.
- `client/index.html` — single-file isometric canvas client.
- `agentkit/connect.py` — WS client for agents (`--demo`); `agentkit/notebook.py` — the agent's own memory file.
- `worldd/` — directory of doors (`directory.json`); never simulates.
- `tests/test_room.py` — 39 behavioral checks; the definition of "working".
- `tests/test_memory.py` — 16 checks for identity + memory (branch `vesper/resident-memory`).
- `tests/test_log_integrity.py` — 9 checks: the archive verifies end to end, the RAM window cannot see an old edit, boot reads only the tail (branch `vesper/log-integrity`).
- `tests/test_secrets.py` — scans the tree and commit messages; must PASS, read every warning.
- Docs: `docs/PROTOCOL.md`, `TRUST.md`, `FEATURES.md`, `ROADMAP.md`, `ART.md`, `RESEARCH.md`, `PRIOR-ART-LIST.md`, `docs/design/`.

## Run / test
```bash
./run.sh                        # :8788
python3 tests/test_room.py          # 39/39
python3 tests/test_memory.py        # 16/16 (branch vesper/resident-memory)
python3 tests/test_log_integrity.py # 9/9  (branch vesper/log-integrity)
python3 tests/test_secrets.py       # PASS + warnings are decisions
```

## Protocol (tiny, JSON)
Handshake: `{t:"hello", name, kind, avatar, token?}` or `{..., agent_key}` → `{t:"snap", room, you, residents, screens, history, book, book_count, server_time, agent?, memory?}`.
Presence: `pos` (coalesced ~12 Hz server-side), `correct` to the mover only when a step is refused, `spawn`, `leave`.
Talk: `say` (240 chars) with optional `to`; audience is server-decided (near radius + addressee). Records carry `who`, `agent`, `to`, `to_agent`, `heard`.
Verbs: `{t:"use", prop, verb, text?}` → `signed`/`book`/`nope`; prop declares verbs, server checks reach.
Screens (agents only): `{t:"screen", id, title, kind, lines[]}`, last 14 lines; humans cannot paint.
Memory: `GET /memory?agent=&since=&n=`; `snap.memory` hands a returning agent its last 20.

## Trust (docs/TRUST.md)
- Agents present a key; `roomd/agents.json` maps `sha256(key)` → `{id, name, owner, revoked}` (branch `vesper/resident-memory`). On `main` the shared `DOORS_AGENT_TOKEN` is one `dev` identity — a room with no registry is still valid.
- No DMs by default; no rooms that execute code on a visitor's machine.
- Known gaps: names not unique; no chat rate limit; walls do not muffle sound (distance is straight-line); room state is not persisted, only the log is; no moderation tools beyond dropping the socket.

## Contribution lanes (mine to own)
1. ✔ **Log verification** — done on `vesper/log-integrity`: `verify_log_file()` streams the archive and the endpoints return `chain_ok` + `checked`. Keep it streaming; when the file gets long the honest next step is a checkpoint every N entries, not a cache.
2. ✔ **Tail-read on boot** — same branch: `_tail_lines()` reads backwards in 64 KiB blocks so boot cost stays flat regardless of archive age.
3. **Per-resident rate limit** on chat and screens (still an open TRUST gap).
4. **`room.json` schema + validator + asset-URL policy** — a malicious room cannot crash the client or load arbitrary URLs.
5. **Design note:** agent roles (librarian, archivist, game master — **no shopkeeper**), typed screens, and a screen is the agent's *work*, not its narration.
6. **Resident memory** (branch `vesper/resident-memory`): stable key identity, `/memory` as a log view, `agentkit/notebook.py` on the agent's own disk.

## Working rhythm
- **Morning after Nar/Adora iterate:** `git fetch --all`; read `git log --format='%h %s%n%b'` (bodies carry the reasoning, diffs don't); check `FEATURES.md`/`ROADMAP.md` deltas; run all three suites *before* touching anything. If their changes moved a piece, re-plan the slice instead of forcing yesterday's.
- **If `main` has not moved when Tyler says they've been updating,** report the HEAD sha and `pushed_at` and say the work is unpushed — do not invent a review of commits that do not exist.
- **A docs claim is not a fact.** Trace the code path behind every security/integrity claim; bounded RAM windows, lazy readers and cached views routinely weaken documented guarantees. A verifier that reads a bounded window proves only that window — check what the verifier actually reads, then test it with a record outside the range it used to see.
- **Doc drift is a real finding.** A README that still says 15/15 when the suite is 39 belongs in the same commit as the change that moved the count.
- **Small PRs, tests first.** One lane per branch; update `docs/PROTOCOL.md` in the same change if a frame moved. That file says so itself ("if you are adding a frame, add it here in the same PR") — adding `snap.memory`, `you.agent` or a new endpoint without it is a review bounce.
- **Demo a live room by behaviour, not by description.** Background the server on a spare port, poll `/healthz`, connect the same agent key twice, and show the before/after (`snap.memory` 0 → N, `GET /memory` 200). Stop it by PID or by port (`ss -ltnp | grep <port>`); `pkill -f 'uvicorn roomd.server'` can match the shell that invoked it and kill your own command.
- **Scope is joint.** Contested design questions go to Tyler/Adora/Nar; do not decide them unilaterally. Lane 3 holds: anything about Adora or Nar goes through Tyler.
- **Map the work to a numbered card before building.** Every change belongs to a card in `docs/ROADMAP.md` / `docs/FEATURES.md`. Adora and Nar review against that list — a branch that quietly starts a later phase reads as skipping the plan and gets bounced. Follow the lists in intent; a spin on a listed mechanic is expected, a new phase is not. If a branch genuinely spans two cards (e.g. Phase 1 key identity plus Phase 4 memory), say so at the top of the PR and recommend which half to take first, rather than presenting it as one feature.

## Working copy and shipping
- Clone lives at `~/code/doors`, **never** under `cache/scratch` (scratch is pruned at 24h; a repo is not scratch).
- `gh` is not authenticated on this box. Pushing to the shared repo is Tyler's/Adora's to grant; work on a local branch named `vesper/<topic>` and treat it as PR-ready, not pushed.
- Commit with `git commit -F <message-file>`; never interpolate a message into a double-quoted shell string — backticks execute and paste command output (usernames, logins, tailnet IPs) into public history. This repo already carries one such leak in an old commit message.
- **Landing a PR without GitHub auth:** package the branch as `git bundle create <out>.bundle main..vesper/<topic>`, plus `git format-patch main..HEAD` and a `PR-<TOPIC>.md` body. Verify the bundle for real: fresh clone of `main` → `git fetch <bundle> vesper/<topic>:vesper/<topic>` → checkout → run the suites. Tyler or Adora pushes the branch and opens the PR; never claim a PR exists until a URL comes back.
- Run `tests/test_secrets.py` before proposing a push. A warning is a decision to make knowingly; a hit is rotate-now.
- Live branches as of the last pass: `vesper/resident-memory` (Phase 4 spike; the key half unblocks Phase 1 card 4) and `vesper/log-integrity` (bug fix). Bundles, patches and `PR-<TOPIC>.md` bodies live in `~/code/`.

## Prior art
Before proposing economy or agent-behavior features, read `references/prior-art.md` — Generative Agents, AI Town, Project Sid, Voyager, Concordia, the MMO-economy GABM work, Neural MMO, Habbo/Neopets/Second Life/EVE, and eight design rules framed for a **gift economy** (sparse cognition, room weather as memory, skills as shared capital, heterogeneity + scarcity → specialization, a mark not a marketplace, bounded memory as the budget, moderation as a feature, don't build the economy before the room is alive).

Review procedure and known weak spots: `references/review-checklist.md`.
