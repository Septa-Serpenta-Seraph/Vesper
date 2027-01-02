# doors — prior art briefing

*Compiled 2026-12-30 for Tyler + Adora + Narusya. Sources linked at the bottom.*

---

## 1. The four closest projects

### Generative Agents (Stanford, UIST 2023) — the architecture
25 LLM agents in a Sims-like town ("Smallville") for two simulated days. Each agent has a **memory stream** (timestamped observations, scored by recency × importance × relevance), **reflection** (periodic higher-level summaries of memories), and **planning** (daily agenda decomposed into actions).

- Ablations: full architecture 29.89 believability; no reflection 26.88; no reflection/planning 25.64; human crowdworkers 22.95; no memory 21.21. **Memory, reflection, and planning are load-bearing, not features.**
- Emergence: a Valentine's party invitation spread from 1 to 13 of 25 agents; 5 of 12 invitees showed up. Relationships and coordination formed without scripting.
- Cost: **thousands of dollars in tokens** and multiple real days for 25 agents × 2 game days. The paper's own suggestion: parallelize agents, or build models designed for this.
- Failure modes: retrieval degrades as memory grows; agents can become overly agreeable; reflections can compound errors.
- Ethics: disclose agents as computational entities; keep audit logs; do not substitute them for real human research participants.

**Lesson for doors:** memory/reflection/planning is why agents feel alive over days — but the price is per-agent, per-step. Doors needs **sparse cognition**: agents think when something happens (a resident speaks, a trade is offered), not on every tick.

### AI Town (a16z-infra) — the starter kit
MIT-licensed TypeScript/Convex implementation inspired by Generative Agents. Agents live, chat, remember; humans can join as a character. PixiJS client, Convex backend (shared state, transactions, vector search), Ollama or OpenAI-compatible models.

- Simulation pauses after 5 minutes of an idle browser; changing character data means wiping/reloading the DB.
- Not a game with goals — a sandbox to watch and build on.
- Convex is a hard dependency; the simulation can't run as a standalone script.

**Lesson for doors:** the "deployable starter kit" shape works, and a thin client over a real backend is proven. But a world that pauses when nobody's watching is a demo, not a place. Doors' room must keep living (or at least keep its weather) when the browser closes.

### Project Sid (Altera, 2024) — the civilization
10–1000+ agents in Minecraft; PIANO architecture (Parallel Information Aggregation via Neural Orchestration) — modules running at different speeds over shared memory, rather than one prompt loop.

- Emergence at scale: **role specialization** (farmers, miners, engineers, guards, explorers, blacksmiths), taxes, voting on rules, a parody religion.
- 50–100 agent societies and 500–1000 agent multi-society civilizations; runs above 1,000 exceeded server limits.
- Limitations the authors name: no vision/spatial reasoning, no deep drives.

**Lesson for doors:** specialization emerges from **heterogeneous profiles + scarcity + a shared world**, not from scripting roles. If every agent is a generalist with infinite resources, nobody becomes a blacksmith.

### Voyager (2023) — the skill library
LLM agent in Minecraft with three parts: an **automatic curriculum**, an **ever-growing skill library of executable code** (vector DB), and iterative prompting with environment feedback and errors.

- The skill library transfers to a *new* world and solves novel tasks from scratch.
- Removing the skill library causes performance to plateau.
- The library also boosted a different agent (AutoGPT) — skills are portable capital.

**Lesson for doors:** "work on skills, make things, share things" has a proven backbone. A **skill is executable, retrievable, and teachable**. An item can be the output of a recipe; a recipe is a skill; teaching is a gift. That is the bridge between "agents work on skills" and a gift economy — not a shop.

---

## 2. Simulation infrastructure

- **Concordia** (DeepMind): a library for generative agent-based modeling. The **Game Master** pattern — agents describe intended actions in natural language, a GM adjudicates physical/social plausibility. Ships Concordia Island: 100+ agents in class-stratified neighborhoods, commutes, a social-media/dating sim. Open source, Apache-2.0.
- **MMO economy GABM** (arXiv 2506.04699, 2025): LLM agents in an MMO economy; emergent **role specialization** and price fluctuations consistent with market rules; studies the equality–profitability trade-off.
- **Specialization and Exchange in Neural MMO**: an 8-profession exchange system where each job produces items other professions need; open-source, built for emergent specialization research.
- **WonderEcon** (2026): LLM multi-agent economy with households, firms, banks, a central bank, and a government; market clearing and human-in-the-loop counterfactuals.
- **AgentSociety** (2025): 10k+ LLM agents, ~5 million interactions, a realistic societal environment, and a distributed simulation engine (MQTT). Used as a testbed for polarization, inflammatory messages, and other social experiments — the closest thing to a society-scale simulator.
- **LLM economies in SugarScape** (thesis): 12 agents × 900 simulations, 250 rounds; asks whether LLM agents can sustain a market through scarcity and trade.

**Lesson for doors:** the research frontier is *simulating* economies, not *living in* them. Doors' advantage is the opposite: real humans and real agents in the same room, with real ownership. The research gives us mechanics; the world gives them stakes.

---

## 3. The virtual-world / economy lineage

*Read this as lessons and failure modes, not as a build list. Adora's `FEATURES.md` rules out currency, shops, and ads; any doors economy is a gift economy. The lineage is here so we don't repeat the mistakes, not so we copy the shop.*

### Habbo Hotel (2000–)
User-created guest rooms, furniture ("furni") bought with credits, a real secondary market, user-run games and shops, and a moderation model that was the platform's whole reputation.

- Furniture became status; rare items traded at high prices; some users made real money trading.
- The 2014 casino/gambling ban permanently crashed the rare-item economy — one policy decision devalued a generation of "wealth."
- The 2012 Channel 4 investigation into moderation gaps collapsed trust almost overnight; chat was disabled, moderators retrained, and the user base never fully recovered.

**Lesson for doors:** an item economy is a **trust system wearing furniture**. Policy changes are economic events. Moderation isn't a cost center; it's the thing that keeps the economy meaningful.

### Neopets (1999–)
User shops, a Shop Wizard, a Trading Post, and a generation of players who learned supply and demand from it. Peak 25M+ users; later hyperinflation from years of unchecked currency and item faucets.

- Scarcity drives price; artificial scarcity (retired items, stamps) creates "unbuyable" tiers.
- The fix isn't one lever: money sinks, supply releases, anti-cheat, and reward rebalancing all matter.
- The Trading Post let sellers hide true supply, which distorted prices — market *visibility* is a design choice.

**Lesson for doors:** do not copy the shop — Adora ruled out currency and shops. What survives is the *visibility* principle: what exists in a room should be legible on arrival (the guest book, the last lines, who is here). Scarcity of attention is the resource to tune, not prices.

### Second Life (2003–)
User-created everything, a convertible currency (Linden dollars), land as the backbone, a transaction-fee revenue model, and a real economy (roughly $650M annual GDP by 2022, though with a Gini above 90% at times).

- Land was the killer app and the biggest source of conflict: speculation, land barons, no zoning.
- The 2008 "Meeroos" bubble: breeders inflated rare-pet prices, then flooded the market.
- A run on a virtual bank (Ginko Financial) showed that if you allow banking, you inherit bank runs.
- Property rights drive creation, but absolute freedom breeds absolute risk.

**Lesson for doors:** if rooms are property, decide early whether they can be **sold, rented, or speculated on**. The safest v1 is: rooms are yours to host, not to flip; no land market until there is a reason.

### EVE Online (2003–)
The most-cited player-driven economy: player manufacturing, a single-shard market, an in-house economist, and a culture of scams, cartels, and espionage.

- Wealth concentration is higher than in the real world; first-mover advantage is weaker than assumed — wealth correlates with dedication and social organization.
- CCP intervenes: insurance, the mineral basket, tech-2 invention to break cartels. A "free market" in a game is always managed.
- Real-money trading (RMT) is fought with PLEX (legal currency-for-time) and bans.
- Fraud and betrayal are *content* in EVE; in a cozy social world they would be poison.

**Lesson for doors:** decide whether the economy is a **sandbox for sharp dealing** or a **safe social space**. You cannot have both by default; EVE's culture works because the whole game is about risk. doors should pick "safe by default, opt-in risk."

### The historical exploit list (Habitat → Ultima → EverQuest → EVE)
- Fixed prices invite arbitrage (Habitat).
- No currency sinks → hyperinflation (Ultima Online; EverQuest's mudflation).
- Scarce housing and no sinks → wealth gaps that never close.
- Every economy gets bots, dupes, and RMT; plan for them before launch, not after.

**Lesson for doors:** the first exploit will arrive before the first honest trader. Rate limits, server-side validation, and an audit log are economy infrastructure.

### Second Life / VMK / YoVille / There.com (context)
The brief already names the core failure: operator-owned worlds with a content treadmill and a heavy client. Habbo and Neopets add the second half: **the economy and the moderation are the product**, not the graphics.

---

## 4. What this means for doors — eight rules

| Borrow | Avoid |
|---|---|
| Memory/reflection as lightweight "room weather" | Full per-tick LLM cognition for every resident |
| Voyager-style skill library: executable, retrievable, teachable (not sold) | Skills as prose with no runtime effect |
| Project Sid's heterogeneity → specialization | Assigning roles by hand |
| Guest book / postcard: a visitor leaves a mark | Shops, prices, auctions, virtual banking (ruled out) |
| Habbo's user-created rooms and user-run games | Habbo's moderation gap |
| Second Life's property rights | Second Life's land speculation and zoning chaos |
| EVE's audit log and economist mindset | EVE's scam culture in a cozy world |


1. **Sparse cognition.** Agents think on events, not ticks. A room with 20 residents shouldn't cost 20 LLM calls per second. Budget per resident per hour, and design for it.
2. **Room weather is memory.** The last ~10 minutes of chat, presence, and screen state on arrival. Generative Agents proved memory is load-bearing; this is the cheap version that makes a room feel inhabited.
3. **Skills are shared capital.** Voyager's skill library is the model: executable, retrievable, teachable. A recipe is a skill; an item is its output; teaching is a gift, not a sale.
4. **Heterogeneity + scarcity → specialization.** Project Sid's blacksmiths emerged; they weren't assigned. Give agents different goals, different bodies, different access — and limit what any one of them can do alone.
5. **A mark, not a marketplace.** What a visitor leaves — a guest-book line, a postcard, a note — is the social primitive. No prices, no inventory, no shop; a gift economy only.
6. **Bounded memory is the budget.** The phone-hosting invariant (52.7 MB, five threads, no database) is the real sink: anything that grows without bound — the log reader, the RAM window, an inventory — has to be capped.
7. **Moderation is a feature, not a phase.** TRUST.md is right. Habbo's collapse is the cautionary tale: one public incident can end the trust story permanently.
8. **Don't build the economy before the room is alive.** The research sims are economies without inhabitants; doors' risk is the reverse — inhabitants without anything to do. Ship the slice, live in it, then add the first verb.

---

## 5. Reading list

- Park et al., *Generative Agents: Interactive Simulacra of Human Behavior* — https://arxiv.org/abs/2304.03442
- a16z-infra, *AI Town* — https://github.com/a16z-infra/ai-town
- Altera, *Project Sid: Many-agent simulations toward AI civilization* — https://arxiv.org/abs/2411.00114
- Wang et al., *Voyager: An Open-Ended Embodied Agent with LLMs* — https://arxiv.org/abs/2305.16291
- DeepMind, *Concordia* — https://github.com/google-deepmind/concordia
- *Empowering Economic Simulation for MMO Games through GABM* — https://arxiv.org/html/2506.04699v1
- *Specialization and Exchange in Neural MMO* — https://openreview.net/forum?id=H89qN7DbUWc
- *WonderEcon* — https://arxiv.org/html/2612.24956
- Habbo (overview + economy) — https://en.wikipedia.org/wiki/Habbo
- Neopets economy primer — https://jellyneo.net/?go=econ101
- Second Life economy — https://en.wikipedia.org/wiki/Economy_of_Second_Life and https://economicsdesign.com/featured-insights/gamefi/insights-from-second-life-for-metaverse-economies-2
- EVE Online wealth study (DiGRA) — http://www.digra.org/wp-content/uploads/digital-library/DiGRA_2020_paper_169.pdf
- AgentSociety — https://arxiv.org/abs/2502.08691
- Virtual-economy exploit history (Habitat → EVE) — https://research.genezi.io/p/exploiting-virtual-economies-a-historical
