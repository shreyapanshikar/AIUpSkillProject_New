# Checkpoint 1 Rubric: Async News Fetcher (Milestone 1)

## What to look at

- **Branch:** `feature/milestone-1-async-fetcher` (PR targets `main` in the participant's fork)
- **Key files:** `src/models/article.py`, `src/fetchers/hackernews_fetcher.py`,
  `src/fetchers/rss_fetcher.py`, `src/utils/rate_limiter.py`, `src/storage/markdown_storage.py`,
  `src/orchestration/orchestrator.py`, `src/main.py`, `tests/`
- **Run:**

```bash
pytest -v                       # offline: must pass without network or key
pytest -v -m integration        # optional: live HackerNews + RSS
python -m src.main              # should write data/articles/all_articles.md
```

## Rubric

| Row | Needs Work | Complete | Above & Beyond |
|---|---|---|---|
| **Concurrency** | Stories fetched in a `for` loop with `await` inside; or `feedparser.parse` called directly in an `async def` | `asyncio.gather` over the per-story fetches; `feedparser.parse` runs via `run_in_executor` / `asyncio.to_thread`; sources fetched concurrently in the orchestrator | One shared `aiohttp.ClientSession` per fetch; timeouts on requests |
| **Rate limiting** | No limiter, or limiter wraps the whole fetch (limits nothing) | Semaphore-based limiter wraps **each** HTTP request (`async with self.rate_limiter:` inside `_fetch_story`) | Limit is configurable per fetcher |
| **Article model** | Missing validation or `to_markdown` | Dataclass with `__post_init__` validation and `to_markdown()` | Type-safe parsing helpers, `from_dict`, etc. |
| **Fetchers** | One source only, or crashes on missing fields (no URL, bad date) | HackerNews + RSS both return `List[Article]`; missing-URL items skipped; failed fetches logged and skipped | Additional feed(s); HTML cleaned robustly |
| **Storage** | Hard-coded paths or no file written | `MarkdownStorage` writes a header + one section per article to `data/articles/` | Deduplication or dated filenames |
| **Orchestrator + entry point** | Sources fetched sequentially, or an exception in one source kills the run | `gather(..., return_exceptions=True)`, per-source result logging, combined save; `python -m src.main` works | CLI args (limit, sources) |
| **Tests** | Tests hit the live network by default; `pytest` fails offline; no concurrency test | Offline tests fake the network methods; `test_fetch_concurrent` proves gather (10 × 0.2s < 1s); live tests marked `@pytest.mark.integration` | Coverage ≥ 80%; RSS fetcher tested with a faked feed |
| **Coverage** | < 60% | ≥ 60% (`pytest --cov=src`) | ≥ 80% |
| **Code quality** | `ruff check` errors; no docstrings | `ruff format` + `ruff check` clean; docstrings on public classes/methods | Type hints throughout |
| **PR** | No description, or branch pushed to the wrong repo | PR in the participant's fork against `main`, description follows the template, link in the tracker | Clear "how to run" + sample output |

## Grading notes

- The concurrency row is the **core skill** of M1. Rate it from the code, not from
  the live timing test: the offline `test_fetch_concurrent` is deterministic, the
  live one is not.
- Rate limiting that wraps the whole `fetch()` call rather than each request is
  Needs Work on that row even if the semaphore code itself is correct.
- `tests/test_orchestrator.py` is expected to be an integration test in M1 (no DI
  yet); it gets mocked in M2. Don't deduct for that.
- The M1 template opens a new `ClientSession` per request. That is acceptable at
  M1 (Complete); a single shared session is Above & Beyond, not required.
