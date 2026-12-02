# Git Workflow: Fork, Branches, PRs, and Landing on `main`

**Read once during Milestone 0. Come back to it at the start of every milestone.**

Every milestone follows the same loop: branch → build → push → open PR → submit the
link → start the next milestone. This page is the single recipe for all of it.

---

## 1. One-time setup (Milestone 0)

1. On GitHub, **fork** `https://github.com/BLEND360/AIUpskillProject` to your own account.
2. Clone **your fork**, not the Blend repo:

```bash
git clone https://github.com/<your-github-username>/AIUpskillProject.git
cd AIUpskillProject
git remote -v     # both lines must show YOUR username, not BLEND360
```

3. Submit the link to your fork in the Cohort Tracker Excel (M0 Task 7).

> **If forking is disabled for you:** create an empty repo under your account, then
> `git remote set-url origin https://github.com/<you>/AIUpskillProject.git && git push -u origin main`.

**Never pull curriculum updates into your fork during the cohort.** The copy of
`docs/` in your fork is the frozen version of the instructions you followed; that
is what the grader grades against.

---

## 2. Branches stack, one per milestone

Each milestone's branch is created **from the previous milestone's branch**, not
from `main`. Reviews don't block you, so the previous milestone is usually still
unmerged when you start the next one.

| Milestone | Branch name | Created from | PR targets |
|---|---|---|---|
| M1 | `feature/milestone-1-async-fetcher` | `main` | `main` |
| M2 | `feature/milestone-2-solid` | `feature/milestone-1-async-fetcher` | `feature/milestone-1-async-fetcher` |
| M3 | `feature/milestone-3-agent` | `feature/milestone-2-solid` | `feature/milestone-2-solid` |
| M4 | `feature/milestone-4-mcp-pipeline` | `feature/milestone-3-agent` | `feature/milestone-3-agent` |
| M5 | `feature/milestone-5-evaluation` | `feature/milestone-4-mcp-pipeline` | `feature/milestone-4-mcp-pipeline` |

```
main ── M1 ── M2 ── M3 ── M4 ── M5
```

### Starting a milestone

```bash
# Example: starting Milestone 2
git switch feature/milestone-1-async-fetcher      # the branch you just finished
git switch -c feature/milestone-2-solid           # new branch, built on top of it
```

Each milestone doc has this exact command as its **Step 0**.

### Finishing a milestone

```bash
git add .
git commit -m "feat: <what you built>"
git push -u origin feature/milestone-2-solid
```

Then on GitHub, in **your fork**: *Pull requests → New pull request*.

- **base:** the previous milestone's branch (for M1: `main`)
- **compare:** the branch you just pushed

If the PR shows changes from an earlier milestone too, the base is wrong: click
*Edit* next to the title and change it.

Paste the PR description from the milestone doc, open the PR, then:

1. paste the PR link into your row of the Cohort Tracker Excel. **That is the
   submission.** Grading runs automatically against the checkpoint rubric for
   every link in the tracker before each check-in meeting, and your facilitator
   posts the feedback as a comment on your PR.
2. (optional) want feedback before the next check-in? Message your facilitator
   on Teams with the link.

**Review is non-blocking.** Don't wait for it: create the next milestone's branch
**from the branch you just pushed** (not from `main`) and keep going. See
"Starting a milestone" above.

---

## 3. Fixing an earlier milestone after review

Review comments arrive after you have already moved on. Fix the milestone where the
problem lives, then merge that fix **forward** through every later branch so the
whole stack stays consistent.

```bash
# 1. Fix it on the milestone's own branch (keeps its PR accurate)
git switch feature/milestone-2-solid
# ... edit, test ...
git commit -am "fix: keep asyncio.gather in HackerNewsFetcher (review feedback)"
git push

# 2. Merge forward, in order, one branch at a time
git switch feature/milestone-3-agent
git merge feature/milestone-2-solid      # resolve conflicts if any, then:
git push

git switch feature/milestone-4-mcp-pipeline
git merge feature/milestone-3-agent
git push
# ... and so on up to the branch you are currently working on
```

Use `git merge`, not rebase, for these: rebasing rewrites commits that are already
in open PRs.

---

## 4. Landing everything on `main` at the end

After Milestone 5 your fork has five stacked PRs. Pick **one** of these:

### Option A: merge only the final branch (recommended, simplest)

1. Open the M5 PR, click *Edit*, change its **base** to `main`.
2. Merge it with **"Create a merge commit"**.
3. Close the M1–M4 PRs with a comment "superseded by #<M5 PR number>". Their
   commits are already on `main` through M5.

### Option B: merge the PRs in order

Merge M1 into `main`, then M2, then M3, and so on, each with **"Create a merge
commit"**. GitHub automatically re-targets the next PR to `main` when its base
branch is merged.

**Never use "Squash and merge" on a stacked PR.** Squashing rewrites the
history, so every later PR in the stack shows the earlier commits as new changes
and conflicts.

---

## 5. Common mistakes

| Symptom | Cause | Fix |
|---|---|---|
| `git push` is rejected with "permission denied" | `origin` points at BLEND360, not your fork | `git remote set-url origin https://github.com/<you>/AIUpskillProject.git` |
| New milestone branch is missing last milestone's code | You branched from `main` | `git merge feature/milestone-<N-1>-...` into the new branch |
| PR diff shows two milestones' worth of changes | PR base is `main` instead of the previous branch | Edit the PR and change the base |
| `pytest` fails with network/LLM errors | You are running integration tests | Plain `pytest` skips them; see `pytest.ini` |
