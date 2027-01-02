# Baldur's Gate 3 — Mod Sources & Console Flag Lookup

## When to use
Use when Tyler asks for BG3 mods (especially adult/NSFW/romance), or wants to force quest/romance state with console commands instead of replaying.

## Where mods live
- The in-game official manager (mod.io) is moderated and does not carry the NSFW/sex stack; install externally. mod.io's website has some age-gated adult collections, but the frameworks are Nexus/LoversLab.
- Nexus Mods (enable adult content in account settings + age-verify) and LoversLab (BG3 files category 364) are the sources.
- Script Extender mods do not work through the in-game manager — install with BG3 Mod Manager or Vortex. PC only.

## Core framework stack (load order matters)
1. BG3 Script Extender (Norbyte, GitHub) — required.
2. Community Library (Nexus 1333) — FIRST in load order.
3. Compatibility Framework (Nexus 1933) — LAST in load order.
4. BG3AF – Animation Framework (Nexus 16207).
5. BG3SX – Sex Framework (Nexus 6045) + its AnimAddon.
6. Lune's BG3 Adult Animations Framework (LoversLab 224098 / Nexus 9114).
7. BG3SX Racial Compatibility Framework (Nexus 20740) for non-human races.

Content add-ons: BG3SX Defeat (LoversLab 257378), BG3 Combat Sex (258363), More Animations (254509).
Curated collections: Sins of Faerûn (Nexus collection ciax7l), Lewd Gate 3 (octdyy), DUNGEON NSFW AIO (f3iqts).

## Romance / approval / alternate starts
- Max approval fast: Approval Cheat (Nexus 2192, needs BG3SE) + Companions Always Approval (18301).
- Poly: No Romance Limit (1529); PolyamoryFixes (mod.io).
- Force scenes anytime: Replayable Romance Scenes (12233).
- Alt starts: Skip Prologue (24596), Tutorial Quick Exit (16625), Skip Act 1 (22659), Skip Act 1 and 2 (26271), Another Self (27467). Enable before starting a new game; don't stack two skip mods.

## Karlach
- Engine upgrades are story-gated: Dammon's first upgrade (Act 1, infernal iron) lets her touch; second at Last Light Inn (Act 2). The permanent fix is the ending (Avernus) or mind flayer — there is no pre-ending cure.
- Mods: Firestarter (15282) for romance timing; Blade of Avernus saves Karlach (13834) for the docks scene; PolyamoryFixes for the romance bug.

## Console flag lookup — the reusable recipe
The BG3SE console cheat sheet (bg3se.netlify.app) is the fastest source of real flag UUIDs and exact commands. It is a Next.js + Chakra UI app:
1. Open the site; the tool picker is a Chakra select. Click the "Select Tool" button → "Manage Plot Flags" (or set the hidden native `<select>` to `manage-flags` and dispatch `change`).
2. Type a keyword into `input[placeholder="Type to search"]` (e.g. `Karlach`, `Dammon`, `ForgingOfTheHeart`, `KarlachUpgraded`).
3. Results are `[role=option]` elements; click the matching one.
4. Read the generated block: `SetFlag("UUID", Osi.DB_Avatars:Get(nil)[1][1])`, `ClearFlag(...)`, `print(GetFlag(...))` (0 = unset, 1 = set).

### Console won't accept input (the #1 gotcha)
The console opens in read-only log mode and needs focus + one `Enter` to enter Lua input mode. If it still refuses to type/paste:
- **Vulkan breaks console input — run DirectX 11 instead.** In the Larian launcher click the gear next to Play → DirectX 11, or run `...\Baldurs Gate 3\bin\bg3_dx11.exe` directly. Confirmed fix (Tyler, Dec 2026).
- `ScriptExtenderSettings.json` in the game `bin` folder should contain only `{"CreateConsole": true}` — extra keys (`LogFailedCompile`, `LogLevel`) can lock it read-only, and the filename must not end in `.txt`.
- `"Debug": true` in `ScriptExtenderUpdaterConfig.json` also causes a non-responsive console — set it false (Norbyte's own answer).
- A bad `LogDirectory` (pointing at a missing drive) makes `Enter` do nothing — point it back at `Documents\OsirisLogs`.
- Launch from Steam, not the mod manager, and hit `Enter` a few times right as the console window appears.
- A mod can lock input (Transmog Enhanced is the known offender) — disable mods and retest.

Notes:
- The second argument targets the player avatar; if it errors, use the site's "Get Character UUIDs" tool.
- Setting a flag marks state; it does not necessarily force a cutscene — long-rest, or use the "Trigger Cutscenes" tool.
- The same site's "Set Companion Approval" tool sets approval directly (less fiddly than flag surgery).
- Search by subsystem (`ForgingOfTheHeart`, `GoblinHunt`, `Karlach_State`) to enumerate related flags.

Karlach UUIDs captured Dec 2026 (verify on the sheet at click time — UUIDs are game-version data):
- `GLO_ForgingOfTheHeart_State_KarlachUpgraded` — `a818e2f5-9e0c-4ab3-8c1e-00765d3b892f`
- `GLO_ForgingOfTheHeart_State_KarlachSecondUpgrade` — `f6dc0de4-1089-43c0-b392-306a9a44387c`
- `CAMP_GoblinHunt_State_KarlachPartnerChosen` — `fd41eeab-701c-5463-c42b-4b3c6a01f1c3`
- `Karlach_Event_AgreedGoingOnADate` — `0f767a0e-ee52-cbea-3082-c990837741d1`
- `Karlach_State_AnyBartenderAvailable` — `63cdf812-c71e-4acb-b161-5893c912a0c2`
- `GLO_ForgingOfTheHeart_KarlachUpgrades_Nested_KissedKarlach` — `7d9cf683-4717-c5c8-a6fb-bbd281218c25`

Karlach flag names worth knowing (verify the UUIDs on the sheet at click time — they are game-version data, not constants):
- `GLO_ForgingOfTheHeart_State_KarlachUpgraded` — first upgrade
- `GLO_ForgingOfTheHeart_State_KarlachSecondUpgrade` — second upgrade
- `CAMP_GoblinHunt_State_KarlachPartnerChosen` — partner chosen at the party
- `Karlach_Event_AgreedGoingOnADate` — agreed to the Act 3 date
- `Karlach_State_AnyBartenderAvailable` — bartender available for the Act 3 romance
