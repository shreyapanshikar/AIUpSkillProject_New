# Checkpoint Rubrics

One rubric per milestone checkpoint. The course grader applies them automatically
to every PR link in the Cohort Tracker before each check-in meeting; the
participant's facilitator posts the results as a comment on the PR. Participants
can read the rubrics to know exactly what "done" means.

## How a rubric is read

Each rubric is a table. Every **row** gets one of three ratings:

| Rating | Meaning |
|---|---|
| **Needs Work** | The row's requirement is missing or broken. The participant fixes it on that milestone's branch and merges forward (see `git-workflow.md`, section 3). |
| **Complete** | Requirement met as the milestone doc describes it. |
| **Above & Beyond** | Complete, plus something the doc didn't ask for that a senior engineer would value. Optional; never required to pass. |

**Checkpoint passed** = every row rated Complete or Above & Beyond.

## What you grade

- Grade the milestone **at its own branch snapshot**: the branch the PR was opened
  from (`feature/milestone-N-...`). That is what the participant submitted.
- If a **later** branch improved the same work (for example the participant fixed
  M1 concurrency while doing M2), **the better of the two counts**. Never rate a
  milestone down because a later branch regressed it; that regression belongs to
  the later milestone's review.
- The participant's fork contains the frozen `docs/` they followed. Grade against
  that copy if it differs from upstream (`CURRICULUM_VERSION` says which revision).

## What you run

```bash
pytest                    # offline tests — must pass, no key or network needed
pytest -m integration     # optional: live network + LLM tests, needs a key
ruff check src/ tests/    # lint
```

## Grading never blocks

Participants start the next milestone the moment their PR link is in the
tracker. Feedback arriving on the PR after they have moved on is normal. Fixes
go on that milestone's branch and merge forward (see `git-workflow.md`, section 3).

## Rubrics

- [Checkpoint 1 — Async News Fetcher](checkpoint-1-rubric.md)
- [Checkpoint 2 — SOLID Refactoring](checkpoint-2-rubric.md)
- [Checkpoint 3 — First Agent with Tools](checkpoint-3-rubric.md)
- [Checkpoint 4 — MCP-Powered Pipeline](checkpoint-4-rubric.md)
- [Checkpoint 5 — Evaluation & Documentation (final)](checkpoint-5-rubric.md)
