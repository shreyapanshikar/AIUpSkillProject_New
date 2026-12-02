# Checkpoint 2 Rubric: SOLID Refactoring (Milestone 2)

## What to look at

- **Branch:** `feature/milestone-2-solid` (PR targets `feature/milestone-1-async-fetcher`)
- **Key files:** `src/fetchers/base_fetcher.py`, `src/fetchers/github_trending_fetcher.py`,
  `src/transformers/article_transformer.py`, `src/storage/base_storage.py`,
  `src/factories/fetcher_factory.py`, `src/strategies/rate_limit_strategy.py`,
  `src/orchestration/orchestrator.py`, `src/main.py` (`build_orchestrator`),
  `tests/test_hackernews_fetcher.py`, `tests/test_substitutability.py`,
  `tests/test_patterns.py`, `docs/design-decisions.md`
- **Run:**

```bash
pytest -v                                  # offline, including test_fetch_concurrent
pytest -v -m integration                   # optional: live, all 3 sources
git log --oneline -- src/fetchers/github_trending_fetcher.py   # find the GitHub commit
```

## Rubric

| Row | Needs Work | Complete | Above & Beyond |
|---|---|---|---|
| **M1 behaviour preserved** | `asyncio.gather` gone from `HackerNewsFetcher`; `feedparser.parse` called directly in `async def`; `test_fetch_concurrent` deleted or failing | `test_fetch_concurrent` present and passing against the refactored fetcher; RSS parse still off the event loop (`to_thread` / executor); rate limit still per request | Concurrency test also covers the orchestrator (mocked fetchers run in parallel) |
| **SRP** | Fetchers still transform and/or save | `ArticleTransformer` and `MarkdownStorage` extracted; fetchers only fetch; transformer unit-tested | Transformer handles malformed input gracefully with tests for each rule |
| **OCP (GitHub Trending)** | Adding GitHub required editing an existing fetcher, transformer, or storage; or GitHub-specific branches (`if source == "github"`) appear elsewhere | `GitHubTrendingFetcher` is a new file implementing only `BaseFetcher`'s abstract methods; registered in orchestrator/factory | Registered via `FetcherFactory.register()` from config, no code edit |
| **LSP** | A fetcher returns `None`, raises on fetch, or has a different signature | All fetchers return `List[Article]` (empty on error); offline contract test passes; live substitutability test marked `integration` | Contract test parametrised over the factory's registry |
| **ISP** | `BaseFetcher` has source-specific abstract methods (auth, pagination) that some fetchers stub out | `BaseFetcher` has 3 methods (`fetch_articles`, `get_source_name`, `fetch_and_save`) | A real optional interface used by a real extra source |
| **DIP** | Orchestrator constructs concrete fetchers/storage inside `__init__` | `FetchOrchestrator(fetchers, storage, transformer)`; `ArticleStorage` interface; wiring lives in `build_orchestrator()` in `src/main.py` | Config-driven `build_orchestrator()` |
| **Factory** | `create('rss', ...)` cannot work (rss branch unreachable); `NameError` on import | Creates hackernews, github, and rss (with `feed_url`); unknown type raises `ValueError`; `register()` works | Registry populated from entry points / config |
| **Strategy** | Limiter wraps the entire `fetch_articles()` (acquires once for 30 requests) | `RateLimitStrategy` injected into the fetcher; acquire/release around **each** request; `SemaphoreStrategy` default | `TokenBucketStrategy` actually used and tested |
| **Template Method** | `fetch_and_save` duplicated in subclasses | Lives once in `BaseFetcher`; subclasses only implement the varying step | Hook method for filtering/dedupe |
| **Tests** | Orchestrator test still hits the network; `pytest` fails offline | Orchestrator tested with mocks (DI); factory + strategy tests; all offline tests pass | Coverage ≥ 80% |
| **Design decisions doc** | Missing or template left unedited | `docs/design-decisions.md` explains each principle and pattern in terms of **this** code | Honest trade-offs section with a real alternative considered |
| **PR** | Wrong base branch; template unedited | PR against the M1 branch; description reflects what was actually changed; M1-preserved section filled in | Before/after snippets for each principle |

## Grading notes

- **M1 behaviour preserved is the regression row.** Cohort 3 lost `gather` and the
  executor in 3 of 10 repos by following the old template. Rate from the current
  code on this branch, and if the participant's M1 branch had it and this branch
  doesn't, that is Needs Work *here*, not on Checkpoint 1.
- **Judge OCP from the GitHub step's snapshot**, not from file history. Later
  evenings legitimately edit `markdown_storage.py` (storage interface) and
  `hackernews_fetcher.py` (rate-limit strategy). Those edits are not OCP violations.
  The question is: does `GitHubTrendingFetcher` implement only the abstract
  methods, and is there no GitHub-specific branching anywhere else?
- **Absence of `AuthenticatedFetcher` / `PaginatedFetcher` is not a deduction.**
  They are a read-only example in the doc. ISP is judged by `BaseFetcher` staying
  small.
- A strategy that acquires once around the whole fetch is Needs Work on the
  Strategy row even though the strategy classes are fine: it limits nothing.
