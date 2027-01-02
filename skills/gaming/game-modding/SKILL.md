---
name: game-modding
description: "Game mods & commands: Minecraft, Cities Skylines, ultrawide/32:9 gaming troubleshooting."
version: 1.0.0
author: Vesper (curator umbrella)
license: MIT
platforms: [linux, windows]
metadata:
  hermes:
    tags: [gaming, modding, minecraft, cities-skylines, commands, mods]
    category: gaming
---

# Game Modding & In-Game Commands

Umbrella for **modding and scripting the games Tyler actually plays** — which mods
to install, how each engine limits what's possible, and how to write in-game
commands that hit the right targets. Each game has its own reference file with
the full working knowledge; this page is the map.

**Trigger:** "which mods for <game>", "CS2-style roads in CS1", "write me a
command / command block that does X", group teleports, filtered targeting,
"why doesn't this in-game command work".

## Games covered

| Game | Reference | What's in it |
|---|---|---|
| **Minecraft (Java)** | `references/minecraft-commands.md` | Command / command-block authoring: target selectors, tags, group teleports, the homoglyph trap, dimension-scoped selectors. |
| **Cities: Skylines 1** | `references/cities-skylines-modding.md` | The mod stack for CS2-feel road building (NExt2, TM:PE, Network Anarchy, Move It) and the engine limits no mod can fix. |
| **Ultrawide / 32:9 gaming** | `references/ultrawide-32-9-gaming.md` | Forcing unsupported 32:9 (5120x1440) resolutions in games that don't natively support them. NVIDIA GPU scaling, borderless windowed, config edits, R6 Siege specifics. |
| **DualSense / DSX mods** | `references/dualsense-dsx-mods.md` | Why a game-side `.asi` still needs the DSX bridge app; free GitHub DSX vs paid Steam; ViGEmBus/ScriptHook versions, UDP port, Xbox-prompt side effect. |
| **Baldur's Gate 3** | `references/baldurs-gate-3.md` | Mod sources (Nexus/LoversLab vs the moderated in-game manager), the Script Extender framework stack + load order, romance/approval/alt-start mods, and the BG3SE console flag-lookup recipe (search bg3se.netlify.app for a flag → get UUID + `SetFlag` command). |
| **007 First Light** | `references/007-first-light.md` | Nexus mod scene (~160 mods), Glacier-engine limits (RPKG/ASI/ReShade, no new content), the QoL/visual shortlist, and the official free DLCs (Extended Operations, You Only Live Once). |

Project Zomboid (B42 Lua mods / NPC spawns) has its own deep skill — see
`pz-b42-modding` — because its API surface is large enough to live alone.

## Minecraft commands — the two failures that cost the most time

1. **Bare names in a selector resolve against ONLINE players only.** "No player
   was found" is usually "offline / never joined this world", not a typo. Tag
   with `/tag @a add <shorttag>` while the right people are standing there, then
   confirm with `/tag @a list` before building anything on the tag.
2. **The homoglyph trap.** In Minecraft's font, lowercase `l`, capital `I`, and
   lowercase `i` render near-identically. A tag containing them can be visibly on
   N entities and still be permanently unmatchable in a selector. Don't try to
   match it — add a NEW short tag and leave the original inert.
   Generalised rule: *when a string must match byte-for-byte and you cannot
   inspect the bytes, replace it with something you control.*

Full detail — tags are case-sensitive and per-world, selectors are
dimension-scoped (a Nether command block cannot see Overworld players), plus the
2026-10-11 teleport-button debug session: `references/minecraft-commands.md`,
`references/teleport-button-debug-2026-10-11.md`.

## Cities: Skylines — the mental model that saves hours

- **CS2 road-feel = lane *behaviour*, not road *types*.** CS1 has no "road with a
  turn lane"; turn lanes are TM:PE lane arrows.
- **Drawing a second road as a "turn lane" creates a dead-end street** — the
  classic beginner trap.
- **True CS2 lane-peels are impossible in CS1** (static per-type road meshes).
  Don't promise them.
- **Anarchy overlap fix = elevation** — step one elevation up (~15 m) while
  placing and the road bridges instead of clipping.

Mod stack, priorities, and what each mod actually does:
`references/cities-skylines-modding.md`.

## Baldur's Gate 3 — mods are external, flags are searchable

The official in-game manager (mod.io) does not carry the NSFW stack; Nexus and
LoversLab are the sources, and Script Extender mods need an external mod manager
(BG3 Mod Manager or Vortex). For `SetFlag` work, the live cheat sheet
(`bg3se.netlify.app`) is searchable: type a keyword, click the matching result,
and read the generated `SetFlag("UUID", Osi.DB_Avatars:Get(nil)[1][1])` command.
Full stack, load order, romance/alt-start shortlist, and the flag-lookup steps:
`references/baldurs-gate-3.md`.

## 007 First Light — polish, not expansion

Glacier engine, no official mod toolkit: mods are asset replacement (RPKG), ASI
plugins, ReShade, and Cheat Engine tables. **There is no expansion-scale
modding** — no new missions, maps, or campaign content exists as a mod. The
"more game" is the official free DLC: *Extended Operations* (New Game+, Photo
Mode, 00 difficulty, five TacSim missions) and *You Only Live Once* (the
"Double or Die" roguelike TacSim mode). Install with Q Mod Launcher or FLMM.
Full shortlist, links, and pitfalls: `references/007-first-light.md`.

## Notes

This umbrella absorbed the former standalone skills `minecraft-commands` and
`cities-skylines-modding`; their full bodies live in the reference files above.

Driving the game *window* (focus protocol, pixel-scan clicks, co-op input) is not
here — see the `windows-maintenance` umbrella (its
`references/game-co-op-patterns.md`) plus `computer-use` for the built-in driver.
