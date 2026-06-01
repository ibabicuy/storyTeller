# Branching & Merge Strategy

One milestone per branch. Merge to `main` when milestone ships. No more than one milestone in flight per branch.

## Core Rule

**`main` = shipped milestones only.** Every commit on `main` is a completed, verified milestone state. No half-built milestone work lands on `main`.

**One branch = one milestone.** A milestone branch holds all phases for exactly one milestone (e.g. all of v1.1). Never start a second milestone on the same branch — cut a fresh branch off `main` first.

## Branch Naming

```
milestone/v<MAJOR>.<MINOR>-<slug>
```

Examples:
- `milestone/v1.1-story-arcs-conversations`
- `milestone/v1.2-collaboration`

Slug = kebab-case of the milestone name from `.planning/PROJECT.md` → `## Current Milestone`.

## Lifecycle

### 1. Start a milestone

Cut the branch from a clean, up-to-date `main`:

```bash
git checkout main
git pull origin main
git checkout -b milestone/v1.2-collaboration
git push -u origin milestone/v1.2-collaboration
```

Precondition: previous milestone already merged to `main`. If `main` is missing the last milestone, finish that merge first — never branch a new milestone off an unmerged one.

### 2. Work the milestone

- All phases (discuss → plan → execute → verify) commit to the milestone branch.
- GSD worktree subagents branch off the milestone branch and merge back into it — **not** into `main`.
- `.planning/STATE.md` `milestone:` field must match the branch. If they drift, stop and reconcile.
- Rebase or merge `main` into the milestone branch periodically only if `main` advances (hotfixes). Default: `main` stays still during a milestone, so no sync needed.

### 3. Pre-merge gate

Before merging to `main`, ALL of these must be true:

- [ ] All phases in `.planning/ROADMAP.md` for this milestone checked `[x]`
- [ ] Every phase has a `*-VERIFICATION.md` with verdict PASS (or PARTIAL with gaps explicitly accepted/deferred)
- [ ] Full test suite green (`uv --directory services/api run pytest tests/ -q` + frontend tests)
- [ ] `/gsd-complete-milestone` run — milestone archived to `.planning/milestones/`, `MILESTONES.md` updated
- [ ] No worktree branches left dangling (`git worktree list` clean)

### 4. Merge to main

```bash
git checkout main
git pull origin main
git merge --no-ff milestone/v1.2-collaboration -m "merge: v1.2 collaboration milestone"
git push origin main
git tag v1.2 && git push origin v1.2
```

`--no-ff` always — preserves the milestone as one visible unit in `main` history.

Tag every milestone merge `v<MAJOR>.<MINOR>` so `main` history maps 1:1 to shipped versions.

### 5. After merge

```bash
git branch -d milestone/v1.2-collaboration
git push origin --delete milestone/v1.2-collaboration
```

Delete the milestone branch once merged + tagged. Its history is preserved in `main` via the `--no-ff` merge commit and the version tag.

Then start the next milestone from step 1.

## What NOT to do

- ❌ Two milestones on one branch — cut a fresh branch per milestone.
- ❌ Merge a milestone branch into `main` before its completion gate passes.
- ❌ Fast-forward merge (loses the milestone boundary in history).
- ❌ Commit phase work directly to `main`.
- ❌ Start milestone v1.N+1 before v1.N is merged + tagged on `main`.

## Hotfixes (exception to "main = shipped only")

Critical fix to a shipped milestone while the next milestone is mid-flight:

```bash
git checkout main
git checkout -b hotfix/v1.1.1-fix-stream-leak
# fix + commit
git checkout main && git merge --no-ff hotfix/v1.1.1-fix-stream-leak
git tag v1.1.1 && git push origin main v1.1.1
# then sync the fix into the active milestone branch
git checkout milestone/v1.2-collaboration && git merge main
```

Patch tag `v1.1.1`. Hotfix is the only path that touches `main` outside a milestone merge.

## Current State (2026-05)

Active work sits on `claude/festive-hamilton` (v1.1 — Story Arcs & Character Conversations). To adopt this strategy mid-flight, rename the active branch to the convention before the v1.1 merge:

```bash
git branch -m claude/festive-hamilton milestone/v1.1-story-arcs-conversations
git push origin -u milestone/v1.1-story-arcs-conversations
git push origin --delete claude/festive-hamilton   # after updating origin/HEAD
```

Then v1.1 follows steps 3–5 to merge into `main` and tag `v1.1`.
