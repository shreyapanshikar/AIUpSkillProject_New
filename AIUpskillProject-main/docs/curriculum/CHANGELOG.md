# Curriculum Changelog

The `CURRICULUM_VERSION` file at the repo root says which revision a fork shipped
with. Ledger IDs (`CL-nnn`) refer to the Cohort 3 grading issues ledger.

## 3.4.2 (Cohort 4, 2026-11)

Patch on 3.4.1: three ledger issues found while building the grader's starter
code, the no-agentic-coding rule, plus Before Day 1 polish. No change to the
application code participants build.

### Write your own code (new rule in the docs)

- The orientation rule that participants write all milestone code by hand was
  in no milestone doc. The README now has a **"Write your own code: no agentic
  coding"** section under "How checkpoints work": no AI coding agents or
  assistants (Copilot, Claude Code, Cursor, Cortex Code, ChatGPT...) writing or
  editing milestone code. It says how grading checks (commit
  co-author / "Generated with" trailers, agent tool files in the repo) and what
  happens (the milestone fails and is redone; disputes go to the facilitator for
  a human review).
- M0 has a full callout under the enrolment banner; M1 to M5 have a one-line
  reminder linking to the README.

### Versioning

- Milestone headers show **Last updated: YYYY-MM-DD** instead of the curriculum
  version, so a version bump no longer touches every doc. The version lives only
  in `CURRICULUM_VERSION`, the README and this changelog. Update a doc's date
  when its content changes.

### Before Day 1

- **"Already set up? Skip this milestone."** A checklist near the top lists what
  a participant must already have (BLEND360 GitHub access and an API key request,
  neither skippable; a git workflow; an IDE with Python support; Python 3.11+; a
  Unix-style shell, Git Bash or WSL on Windows; basic terminal commands). Anyone
  who ticks every box goes straight to Milestone 0. Windows users are still
  pointed at section 6 for the UTF-8 fix.
- 17 screenshots of the dialogs that go wrong (installers, Windows Terminal,
  GitHub Desktop, VS Code), replacing the 3.4.1 "text only" version.

### Milestones 1 and 2

- **CL-028:** M1 Evening 3 Step 4 (rate limiting) now shows the
  `MarkdownStorage` import alongside `RateLimiter`, gives the full path
  `src/fetchers/hackernews_fetcher.py`, and says the `self.storage` line from
  Evening 2 stays.
- **CL-029:** M2 Step 2b also replaces M1's `tests/test_fetchers_integration.py`
  with a version on the new constructors and `fetch_articles()`, so
  `pytest -m integration` passes in M2.
- **CL-030:** the `docs/design-decisions.md` template opens and closes with four
  backticks, so its inner code blocks no longer cut it short and Step 2 renders
  as text again. The Step 2 PR-description template had the same bug (an indented
  `bash` block inside it closed it early and swallowed the push commands) and
  gets the same fix.

## 3.4.1 (Cohort 4, 2026-11)

Pre-kickoff follow-ups to 3.4. Nobody has started on 3.4, so these all ship
under one version; Cohort 4 forks at 3.4.1. Sources: the Cohort 3 grading
ledger, the reference-implementation notes from a scratch build of v3.3, and
orientation-day logistics.

### Before Day 1 (new) and Milestone 0, Task 1

- **Access requests go through rex.** README, the M0 banner, M0 Task 1 and the
  Before Day 1 guide all say to request BLEND360 GitHub organization access and
  the company API key at https://rex.blend360.ai/ on the day of enrolment. M0
  Task 1 and the guide's troubleshooting add the fix for the org repo showing an
  error or 404: launch GitHub from the Microsoft 365 All apps page (next to
  OpenAir and Workday) so the org's single sign-on applies.

- **`docs/milestones/before-day-1.md`.** A pre-orientation guide for participants
  who have never used a terminal or git: install checklist (Python 3.11+, Git for
  Windows, GitHub Desktop, VS Code), Git Bash as the Windows terminal and how to
  make it the default in Windows Terminal and VS Code, the twelve terminal
  commands the course uses, every git command in the curriculum mapped to a
  GitHub Desktop click (including the two dialogs that go wrong: "For my own
  purposes" and "based on the current branch"), VS Code setup, a preview of the
  environment commands, Windows gotchas, troubleshooting, a how-to-ask-for-help
  template, and an "Am I ready?" checklist. Text only, no screenshots. Adapted
  from James's earlier bootcamp setup guides with the conda material removed.
  Linked from the README and the top of M0.
- **Git and GitHub vocabulary.** M0 Task 1 opens with a nine-row table (git,
  GitHub, repo, clone, fork, remote/origin, upstream, branch, PR) in plain
  language, including why students deliberately do *not* add an `upstream`
  remote. Optional Reading gains GitHub's Hello World guide. Previously "fork"
  was used without being defined and "upstream" appeared nowhere.

### Windows

- **Python UTF-8 mode.** Every template prints emoji; on Windows a captured
  stdout (VS Code output pane, pytest, `| tee`) falls back to `cp1252` and the
  script dies with `UnicodeEncodeError`. M0 Task 2 gained a Windows-only
  **Step 1: `setx PYTHONUTF8 1`** (before the venv, so one relaunch covers it),
  and `verify_setup.py` now fails with that fix
  when UTF-8 mode is off. The script also reconfigures its own stdout/stderr to
  UTF-8 so its emoji output is safe everywhere.

### Logistics

- **Cohort channel is the Orientation Teams event channel.** Every "ask / post in
  Slack `#ai-upskill-cohort-[X]`" (21 mentions across README, M0–M5,
  `git-workflow.md`, `verify_setup.py`) now points there.
- **Review process matches the grader.** Submission is the PR link in the Cohort
  Tracker, full stop; grading runs automatically against the checkpoint rubric
  before each check-in and the facilitator posts the feedback as a PR comment.
  Messaging the facilitator on Teams is optional, for an early look. Every
  submit site reminds participants that review is non-blocking and that the next
  milestone's branch comes from the branch they just pushed, not `main`. Every "ask for 2 reviewers",
  "Looking for 2 peer reviews" and "Required Approvals: 2 reviewers (+1 senior)"
  line is gone (README, `git-workflow.md`, M0–M5, `docs/rubrics/`).
- **Git Bash activation.** Every place that shows how to activate the virtual
  environment now has three lines: macOS/Linux, Windows PowerShell, and Windows
  Git Bash (`source <env>/Scripts/activate`), which is what GitHub Desktop's
  "Open in Git Bash" drops students into. Neither of the other two lines works
  there.

### Milestone 4

- Evening 16 says plainly that `hello_server.py` is a protocol warm-up that
  nothing later imports; the real server is `database_server.py`.

### Deferred to 3.5 (noted, not applied)

Ideas from the scratch reference implementation that change what students build
and need a full template re-verification, so they wait for the next cohort:

- **`DBStorage(ArticleStorage)` + `CompositeStorage`** so the M4 fetch stage
  writes to SQLite through M2's storage interface, replacing the `populate_db.py`
  regex re-parse of `all_articles.md`. Pays off the DIP lesson.
- **`ArticleStorage.save` async from M2 onward** (prerequisite for the above;
  avoids a breaking signature change in M4).
- **"Naive but working" markers in M1** (`# ⚠️ M2 will extract this into
  ArticleTransformer`) so students see which M1 code is deliberately
  unrefactored before M2 refactors it.
- **Optional bonus weeks:** Streamlit UI with an event-bus observability layer
  (M6) and LiteLLM caching + cost tracking (M7). Specs and plans exist in the
  scratch repo.

## 3.4 (Cohort 4, 2026-11)

Fixes driven by grading Cohort 3. Every milestone doc, the starter repo and the
templates were revised; participants' forks are frozen at this version.

### Structural

- Fork-based workflow with **stacked branches/PRs** (M1 from `main`, each later
  milestone from the previous branch; PRs target the previous branch). Recipe,
  merge-forward fix procedure and two "land on `main`" options in
  `docs/milestones/git-workflow.md`. (CL-010, CL-011)
- Every milestone doc got a **Step 0: create your branch** with exact commands,
  and "PR merged" prerequisites became "PR submitted". Reviews never block. (CL-011)
- M0 gained a **submit your fork link** task; later milestones say where the PR
  link goes. (CL-010)
- `pytest.ini` added with an `integration` marker; `pytest` runs offline tests
  only, `pytest -m integration` runs live ones. (CL-005)
- `requirements.txt` now includes `python-dateutil`, `beautifulsoup4`, `aiosqlite`;
  `verify_setup.py` checks them. (CL-003)
- Scaffold packages added: `src/utils`, `src/transformers`, `src/factories`,
  `src/strategies`, `src/evaluation`.
- Paths aligned between docs and scaffold: `src/orchestration/orchestrator.py`
  (was `src/orchestrator.py`), `src/mcp_servers/` (was `src/mcp/`),
  `src/storage/db_manager.py` (was `src/database/`). (CL-007 resolved by rename)
- **CL-024 (new):** `python src/pkg/file.py` cannot import `src.*` because
  `sys.path[0]` is the script's directory. All run commands changed to
  `python -m src.pkg.file`; MCP `StdioServerParameters` use `-m` too.
- `CURRICULUM_VERSION` file and version line in every milestone header.
- Checkpoint rubrics published in `docs/rubrics/` (M3 and M4 previously had no
  criteria at all). (CL-006)
- `black` / `isort` / `pylint` commands replaced with `ruff format` /
  `ruff check` everywhere. (CL-020)

### Milestone 0

- Company API-key route (`rex.blend360.ai` → New request → New API Key) is the
  primary path, with a "request early, approvals are manual" warning at the top
  of the doc and in the README; self-signup kept only for self-study. (CL-009)
- Task 1 is now fork → clone your fork; `git remote -v` check; fallback for
  accounts that cannot fork. (CL-010)
- Dependency list in Task 2 matches `requirements.txt`. (CL-003)

### Milestone 1

- Default fetcher tests are **offline** (network methods faked). The concurrency
  test is now deterministic (10 × 0.2s fakes, asserts < 1s) and labelled as the
  regression alarm for later milestones; live tests marked `integration`. (CL-005)
- Offline `RSSFetcher` test added (faked `feedparser.parse`). (CL-005)
- Dependency step points at `requirements.txt` instead of `pip install feedparser`. (CL-003)

### Milestone 2

- **HackerNews and RSS refactor templates keep M1 behaviour**: `asyncio.gather`
  over stories, per-request rate limiter, `feedparser.parse` via
  `asyncio.to_thread`. "Preserve Milestone 1 behaviour" callout at Step 0;
  `test_fetch_concurrent` carried through Evening 6 and 7 test updates;
  Checkpoint 2 and the PR template have an "M1 behaviour preserved" section. (CL-001)
- Strategy example applies the limiter around **each request** in `_fetch_story`,
  not around the whole fetch; `RateLimitStrategy` is also an async context
  manager so the fetcher code is unchanged when the strategy is swapped in. (CL-004)
- Substitutability test split into an offline contract test and a live
  `integration` test; polymorphism test imports `BaseFetcher`. (CL-005)
- ISP "optional interfaces" step is explicitly optional and read-only; removed from
  the Evening 8 deliverables, design-decisions template and PR template; the
  example file has its imports. (CL-008, CL-021)
- `FetcherFactory` handles `rss` before the registry lookup; `List` imported;
  `get_available_types` includes `rss`; factory/strategy tests added. (CL-021)
- OCP "files you should NOT have touched" check scoped to the GitHub step, with a
  note that Evenings 9 and 10 edit some of those files for other reasons. (CL-022)
- `src/main.py` gains `build_orchestrator()` as the single composition root,
  reused by M3 and M4. (CL-013 prevention)
- `ArticleTransformer.transform_rss` keeps M1's skip-no-link and strip-HTML rules
  (previously raised on empty URLs).
- **CL-026 (new):** the dependency-injected `FetchOrchestrator.fetch_all` awaited
  sources one at a time with no error handling. It now uses
  `asyncio.gather(..., return_exceptions=True)` as M1 did, with a mocked test for
  a failing source.
- **CL-027 (new):** the DI orchestrator template used `Article` in a type hint
  without importing it (`NameError` on import). Import added.

### Milestone 3

- `NewsFilterAgent.__init__` accepts and forwards `model` and `tools`, so
  `EnhancedFilterAgent` constructs; `json`/`Dict` imports added. (CL-012)
- `src/pipeline.py` reuses `build_orchestrator()` instead of
  `FetchOrchestrator()` with no arguments. (CL-013)
- `_call_llm` and `_call_llm_with_tools` use `await acompletion(...)`;
  `_judge_relevance` is async; articles are judged concurrently under a
  semaphore. "Keep the async lesson alive" callout at Step 0. (CL-014)
- Calculator uses an AST whitelist instead of `eval` with empty builtins. (CL-023)
- Agent tests fake `_call_llm` by default (filter, bad JSON, fence stripping);
  live test marked `integration`. (CL-005)
- Checkpoint 3 criteria and a PR checklist added (the doc had none). (CL-006)

### Milestone 4

- `Tool(..., inputSchema=...)` everywhere (was `input_schema`). (CL-002)
- `SummarizerAgent` really calls `search_skill.search(topic)` and feeds the
  results into the prompt; the pipeline's MCP use is no longer nominal. (CL-015)
- **CL-025 (new):** server templates printed to stdout, which is the stdio
  JSON-RPC transport. All server logging moved to stderr.
- `complete_pipeline.py` reuses `build_orchestrator()`, wraps each stage in
  `try`/`except` (graceful degradation), and configures `logging` from
  `LOG_LEVEL`, so the M5 architecture/deployment claims are true. (CL-013, CL-019)
- Summarizer and writer await the LLM. (CL-014)
- Offline tests added for `DatabaseManager`, the database server round trip and
  the summarizer with a faked LLM. (CL-005)
- PR description template and checklist added (the doc pointed at a section
  that did not exist); Checkpoint 4 criteria added. (CL-016, CL-006)
- `aiosqlite` in requirements; `pip install mcp` step replaced by a check. (CL-003)

### Milestone 5

- Golden-dataset description corrected to 6 relevant / 4 not. (CL-017)
- "API reference" removed from the delivered-documentation list (rubric treats a
  real one as Above & Beyond). (CL-018)
- Architecture template's error-handling claims now match the M4 pipeline;
  "Observer" pattern claim removed; deployment template drops `logs/app.log`,
  `logs/error.log` and `ENVIRONMENT`, keeps `LOG_LEVEL` (now honoured). (CL-019)
- Evaluator awaits `_judge_relevance`; offline evaluator test with a faked judge
  and a metrics-math test added. (CL-005, CL-014)
- README template: `ruff` commands, `python -m` run commands, fork clone URL. (CL-020, CL-024)
- Final PR step links to the "landing on `main`" section of `git-workflow.md`. (CL-011)

## 3.3 (Cohort 3)

The version Cohort 3 followed: upstream commit `cc4c5f3`. Issues found while
grading it are the `CL-001`–`CL-023` entries above; `CL-024`–`CL-027` were found
while revising and verifying the templates for 3.4.
