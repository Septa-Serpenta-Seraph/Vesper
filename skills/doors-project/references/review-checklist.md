# Reviewing a doors change

The procedure for a night of Nar/Adora commits or a branch before it becomes a PR. The goal is findings, not a summary.

## 1. Get the truth about what changed

```bash
git fetch --all && git pull
git log --oneline <last-known-good>..HEAD
git log --format='%h %s%n%n%b' <last-known-good>..HEAD   # the why lives in the body
git diff --stat <last-known-good>..HEAD
```

If the remote has not moved, say so with the commit hash and the repo's `pushed_at` — do not review imagined work. Check branches and PRs too: work may be on a branch that is not `main`.

## 2. Run what the repo runs

```bash
python3 tests/test_room.py      # 39 checks
python3 tests/test_memory.py    # 16 checks (if the memory branch is present)
python3 tests/test_secrets.py   # must PASS; warnings are decisions, read them
```

A green suite is the floor, not the review.

## 3. Read the diff for the claims

For every new guarantee in a docstring, README, or design doc, find the code that enforces it:

- **Tamper-evident log:** does `verify` read the durable file or only the in-memory window? A 600-entry RAM window verified as "the chain" leaves everything older rewritable.
- **Boot cost:** does the loader read the whole archive before trimming? That breaks the phone-hosting budget as the file grows.
- **Failure path:** if a disk write fails, does the room keep recording in RAM and leave a gap that makes the next boot's chain check fail? Say what should happen instead.
- **Auth:** is identity a stable key or a per-connection handle? Is a revocation enforced like a wrong key?
- **Record shape:** record fields named `kind`/`who`/`id`/`agent` collide easily — a shadowed field silently empties a history filter.
- **Client parse:** one duplicate key or syntax error in the inline script kills the whole page while the server test still passes.

## 4. What a finding looks like

Claim → code path → consequence → minimal fix → the test that proves it. Example shape:

> `/log?verify=1` returns `chain_ok` from `verify_chain()`, which iterates the in-memory `log` (last 600). A host can rewrite anything older and still get `true`. Fix: stream-verify the file, or checkpoint every N entries. Test: rewrite an entry older than the window and expect verification to fail.

No finding without the path; no fix without the test.

## 5. Doc drift

Counts, protocol frames, and "known gaps" move faster than prose. If the README still claims 15/15 while the suite is 39, that is a real (small) finding — fix it in the same commit as the code that changed the count.

## 6. What not to flag

Currency, shops, ads, AI art, and a single owner of the world are **written decisions** (`docs/FEATURES.md`, `docs/ART.md`). If one blocks an idea, quote it and ask — do not file it as a defect.
