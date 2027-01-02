---
name: hermes-rebase-with-patches
description: "Use when updating Hermes Agent from upstream."
category: devops
---

# Updating Hermes Agent from upstream

## When to use
Tyler asks whether Hermes is up to date, or asks to update it. Also before any work that assumes a newer upstream API.

## First: which install is this?
```bash
hermes --version          # prints version, install dir, method, commit, channel
cd ~/.hermes/hermes-agent # the git install (no separate source tree by default)
git status --short                # uncommitted local changes
git rev-list --left-right --count HEAD...@{u}   # ahead <TAB> behind
```
Most installs are a **clean clone of NousResearch/hermes-agent with zero local commits** and a few uncommitted edits (dependencies, patches applied by hand). That means the update is a **fast-forward**, not a rebase. Only reach for the rebase section when the count shows local commits that must be carried.

## Measure the gap honestly
```bash
git fetch origin main --verbose     # see whether refs actually moved
git ls-remote origin HEAD           # ground truth; compare to `git rev-parse HEAD`
git log -1 --format='%h %ci %s' origin/main
git rev-list --count HEAD..origin/main
git diff --stat HEAD..origin/main | tail -3
git tag --sort=-creatordate | head -5
```
A gap is not one number: "N commits behind" plus "N files changed" plus the major-version delta is what tells Tyler whether this is a patch or a migration. A 0.x → 1.x jump is a migration.

**Pitfall — a quiet `git fetch` can leave `origin/main` stale.** `git fetch --all -q` may report success while `origin/main` still points at the old commit; the ahead/behind count then reads "0 0" and you report "up to date" incorrectly. Cross-check with `git fetch origin main --verbose` or `git ls-remote origin HEAD` before concluding.

## Prepare — everything reversible before anything changes
1. **Back up the data, not the checkout:** `rsync -a --exclude hermes-agent --exclude cache --exclude installs --exclude logs ~/.hermes/ ~/hermes-backup-<date>/`. Profiles and caches can be tens of GB; check `df -h` first.
2. **Save local edits as a patch:** `git diff > ~/hermes-local-<date>.patch`. Note untracked directories separately (`git status --short`) — they survive a fast-forward but not a clean clone.
3. **Keep the old commit sha** as the rollback point.

## Dry-run in a shadow clone (do this before touching the live install)
```bash
git clone --depth 1 --branch <tag> https://github.com/NousResearch/hermes-agent.git ~/shadow
cd ~/shadow && python3 -m venv .venv && VIRTUAL_ENV=$PWD/.venv uv pip install -e .
mkdir -p ~/shadow-home/.hermes && cp ~/.hermes/config.yaml ~/shadow-home/.hermes/
HOME=~/shadow-home .venv/bin/hermes --version
HOME=~/shadow-home .venv/bin/hermes config get model
HOME=~/shadow-home .venv/bin/hermes doctor
```
This proves the new binary starts, parses the **existing config** (model/provider/aliases), and passes doctor before the live install is touched. Do not start a gateway from the shadow clone — it is for reading, not serving.

## The switch (announce first — it ends in a gateway restart)
```bash
cd ~/.hermes/hermes-agent
git stash push -m "pre-update local edits" -- <files from git status>
git merge --ff-only origin/main
VIRTUAL_ENV=$PWD/venv uv pip install -e .
git stash pop            # re-apply local edits; resolve by hand if upstream moved the same lines
hermes gateway restart
```
Restarting the gateway kills the session running the update. Tell the user the bot will blink for a few minutes before starting, and log progress to a file so a failed switch is diagnosable without a live agent.

## Verify after the switch
- `hermes --version` shows the new version and commit.
- `hermes doctor` clean (Python, SQLite, advisories, MCP).
- The profile still loads (`hermes --profile <name> config get model`).
- `hermes cron list` shows the jobs, still pinned to models that exist.
- The Discord gateway answers a message.

## Rollback
`git reset --hard <old sha>` → `uv pip install -e .` → `hermes gateway restart`, then restore anything the new version migrated in `~/.hermes` from the backup.

## If there ARE local commits (fork or patched install)
Only then rebase: `git rebase origin/main`, resolve conflicts by intent (new upstream structure + your patch), verify the patch survives by grepping its distinguishing string, and check for leftover `<<<<<<<` markers. Prefer re-implementing a small patch on top of the new structure over forcing an old hunk.

## Pitfalls
- **Never put a commit message in a double-quoted shell string.** Backticks execute; command output (usernames, logins, tailnet IPs) lands in public history. Use `git commit -F <file>`.
- **Config migrations are the risk, not the code.** A major jump may rewrite `config.yaml` on first start; back up before, and diff the config afterwards.
- **Cron pins break silently.** Jobs pinned to a model that a provider drop removes fail quietly; re-check pins after every update.
- **A shadow venv is not a gateway.** Running the new binary against the live `~/.hermes` can migrate data; isolate `HOME` for every dry-run command.
