# AI Upskill Project

**Curriculum version:** 3.4.2 (Cohort 4, November 2026) — see [`docs/curriculum/CHANGELOG.md`](docs/curriculum/CHANGELOG.md)

**Blend's AI engineering onboarding curriculum.** A 5-week self-paced project
that takes engineers from async Python through agents, MCP, and evaluation
by building a small AI-powered news pipeline end-to-end.

- **Time commitment:** 1–2 hours per evening, ~5 weeks (38–54 hours total)
- **Format:** Self-paced. Each milestone ends with a PR checkpoint reviewed by two peers.
  Reviews do not block you: start the next milestone as soon as you have submitted the PR.
- **Outcome:** A working multi-agent news pipeline with tests, evaluation, and docs.

---

## Where to start

1. Read [`docs/architecture/overview.md`](docs/architecture/overview.md) for the 20-min big-picture orientation.
2. Open [`docs/milestones/milestone-0-setup.md`](docs/milestones/milestone-0-setup.md) and follow it. It will get you to a working dev environment in one evening.
3. From there, milestones link to the next one in sequence.

---

## The 5-week arc

| Week | Milestone | What you build | Hours |
|------|-----------|----------------|-------|
| Before Day 1 | [Laptop setup for first-timers](docs/milestones/before-day-1.md) | Python, Git Bash, GitHub Desktop, VS Code; terminal basics | 1–1.5 |
| 0 (Evening 1) | [M0 — Setup](docs/milestones/milestone-0-setup.md) | Dev environment, API key, verify script passes | 1–2 |
| 1 | [M1 — Async News Fetcher](docs/milestones/milestone-1-async-fetcher.md) | Hacker News + RSS fetchers, orchestrator, rate limiting, tests | 6–8 |
| 2 | [M2 — SOLID Refactoring](docs/milestones/milestone-2-solid-refactoring.md) | All five SOLID principles applied; add GitHub Trending with zero edits to existing code | 8–10 |
| 3 | [M3 — First Agent](docs/milestones/milestone-3-first-agent.md) | `NewsFilterAgent` via LiteLLM, prompt engineering, function calling | 8–10 |
| 4 | [M4 — MCP Pipeline](docs/milestones/milestone-4-mcp-pipeline.md) | Database MCP server, three-agent pipeline (Filter → Summarize → Write) | 10–14 |
| 5 | [M5 — Evaluation](docs/milestones/milestone-5-evaluation.md) | Golden dataset, accuracy/precision/recall/F1, project docs | 4–6 |

Full curriculum overview lives in [`docs/curriculum/overview.md`](docs/curriculum/overview.md).

---

## Tech stack

- **Python 3.11+** with async/await throughout
- **`aiohttp`** for concurrent HTTP, **`feedparser`** for RSS
- **LiteLLM** as the LLM provider abstraction — default model is `claude-haiku-4-5-20251001`, swap to any [LiteLLM-supported provider](https://docs.litellm.ai/docs/providers) by changing one env var
- **MCP (Model Context Protocol)** for tool integration in Milestone 4
- **SQLite** for the database server in Milestone 4
- **pytest + pytest-asyncio** for tests
- **ruff** for formatting and linting

---

## Quickstart

**Work in your own fork.** Your fork is where you push branches and open PRs; it is
also the frozen copy of the curriculum you followed, so never pull curriculum
updates into it mid-cohort.

```bash
# 1. On GitHub: fork https://github.com/BLEND360/AIUpskillProject to your account
# 2. Clone YOUR fork (replace <you>)
git clone https://github.com/<you>/AIUpskillProject.git
cd AIUpskillProject

python3.11 -m venv venv
source venv/bin/activate          # macOS/Linux
# venv\Scripts\activate            # Windows PowerShell
# source venv/Scripts/activate      # Windows Git Bash

pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env               # then paste your API key
python scripts/verify_setup.py    # should print all ✅
```

Then open [`docs/milestones/milestone-0-setup.md`](docs/milestones/milestone-0-setup.md).

**Before Day 1:** put in two requests at https://rex.blend360.ai/ as soon as you are
enrolled: access to the BLEND360 GitHub organization (M0 Task 1) and a company API
key (M0 Task 3). Both are approved by hand and can take a few days. **Never used a
terminal or git?** Do [`docs/milestones/before-day-1.md`](docs/milestones/before-day-1.md)
the week before orientation; it installs the tools and teaches the dozen commands
the course uses, with GitHub Desktop in place of git commands.

---

## Repository layout

```
AIUpskillProject/
├── README.md                  ← you are here
├── CURRICULUM_VERSION         # which curriculum revision this fork shipped with
├── requirements.txt
├── pytest.ini                 # skips live-network/LLM tests by default
├── .env.example
├── scripts/
│   └── verify_setup.py        # M0 Task 5 runs this
├── src/                       # students fill this in milestone by milestone
│   ├── models/        utils/        (M1)
│   ├── fetchers/      storage/      orchestration/   (M1, refactored M2)
│   ├── transformers/  factories/    strategies/      (M2)
│   ├── tools/         agents/       (M3)
│   ├── mcp_servers/   skills/       (M4)
│   └── evaluation/                  (M5)
├── tests/
├── data/                      # created at runtime
└── docs/
    ├── architecture/overview.md
    ├── milestones/            # M0 → M5, plus git-workflow.md
    ├── rubrics/               # what the grader checks at each checkpoint
    └── curriculum/            # high-level curriculum docs + CHANGELOG
```

---

## How checkpoints work

Each milestone ends with a PR **in your fork**. The branches stack: M1 branches
from `main`, M2 from the M1 branch, M3 from the M2 branch, and so on, and each
PR targets the previous milestone's branch. Full recipe (including how to fix
an earlier milestone and how to land everything on `main` at the end):
[`docs/milestones/git-workflow.md`](docs/milestones/git-workflow.md).

**Submitting:** paste the PR link into the Cohort Tracker Excel. That is the
submission. Grading runs automatically against the checkpoint rubrics before each
check-in meeting and your facilitator posts the feedback as a comment on your PR;
message your facilitator on Teams only if you want a look sooner. **Review is
non-blocking**: start the next milestone right away, branching from the branch
you just pushed, not `main`. The rubrics are in [`docs/rubrics/`](docs/rubrics/).

### Write your own code: no agentic coding

**You write every line of your milestone code yourself.** Do not use AI coding
agents or assistants to write it: Claude Code, Cursor, GitHub Copilot (inline
completions or chat), Cortex Code, ChatGPT or similar tools that write or edit
code for you. Typing the code yourself is how the course teaches; the
milestones only work if you write them yourself.

- **How it is checked:** grading scans your commits for co-author and
  "Generated with" trailers (Claude, Copilot and others) and your repo for
  agent tool files (`.claude/`, `CLAUDE.md`, `.cursorrules` and similar).
- **If it is found:** the milestone fails and you redo it from scratch without
  the tools. If you think the check is wrong, tell your facilitator and ask for
  a human review.

---

## Questions

Ask in the Orientation Teams event channel
