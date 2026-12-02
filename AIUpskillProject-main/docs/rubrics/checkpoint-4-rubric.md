# Checkpoint 4 Rubric: MCP-Powered Pipeline (Milestone 4)

## What to look at

- **Branch:** `feature/milestone-4-mcp-pipeline` (PR targets `feature/milestone-3-agent`)
- **Key files:** `src/mcp_servers/hello_server.py`, `src/mcp_servers/database_server.py`,
  `src/mcp_servers/simple_client.py`, `src/storage/db_manager.py`, `src/skills/search_skill.py`,
  `src/agents/summarizer_agent.py`, `src/agents/writer_agent.py`, `src/complete_pipeline.py`,
  `tests/test_database.py`, `tests/test_mcp_database_server.py`, `tests/test_summarizer_agent.py`
- **Run:**

```bash
pytest -v                                # offline: DB, MCP round-trip, summarizer (faked LLM)
python -m src.mcp_servers.simple_client  # client <-> hello server round trip
python -m src.complete_pipeline          # full run, needs a key
```

## Rubric

| Row | Needs Work | Complete | Above & Beyond |
|---|---|---|---|
| **MCP servers** | `Tool(..., input_schema=...)` (validation error); server does not start; tools not listed | `Tool(..., inputSchema=...)`; hello + database servers start under stdio and list their tools | Resources or prompts exposed as well as tools |
| **stdio hygiene** | Server `print()`s to stdout (corrupts the JSON-RPC stream; client hangs or errors) | All server logging goes to **stderr** (`logging` configured to stderr, or `print(..., file=sys.stderr)`) | Structured logging with levels |
| **MCP client round trip** | No client, or client only lists tools | `simple_client.py` connects, lists tools, calls `greet` and `add`; database client calls `query`, `search`, `get_sources` | Client error handling for unknown tools / malformed args |
| **Database layer** | Blocking `sqlite3` in `async def`; duplicate URLs crash the insert | `aiosqlite`; schema created idempotently; duplicate URL skipped; `query_articles` filters by source and limit | Full-text search instead of Python-side filtering |
| **SearchSkill** | Constructed but never called (dead code) | Wraps the MCP client; returns `{success, query, total, articles}`; handles server errors | Connection reused across calls instead of one subprocess per search |
| **Agents use MCP** | No agent calls the skill; only the skill's own `__main__` exercises the server | `SummarizerAgent` calls `search_skill.search(topic)` and feeds the results into the summary prompt | Filter stage reads articles through the MCP server too |
| **Summarizer + Writer** | Blocking `completion()`; summaries not grouped | Both `await` the LLM; summarizer groups by topic and summarises per topic; writer produces a dated newsletter | Topic summaries generated concurrently |
| **Complete pipeline** | `FetchOrchestrator()` with no args; one failing stage kills the run; no logging | Reuses `build_orchestrator()`; per-stage `try`/`except` so later stages still run (or are skipped with a logged reason); `LOG_LEVEL` honoured | Stage results persisted so a failed run can resume |
| **Tests** | Only manual scripts; nothing runs under `pytest` | Offline tests: `DatabaseManager` on a temp DB, MCP server round trip via the client, summarizer with faked `_call_llm` | Writer tested; pipeline stage-failure path tested |
| **PR** | No PR description (old doc had none) | PR against the M3 branch; description follows the M4 template; checklist ticked | Newsletter sample attached |

## Grading notes

- **Agents use MCP** is the row Cohort 3 could not meet by following the old
  template: `SummarizerAgent` built a `SearchSkill` and never called it. If only
  the skill's `__main__` touches the server, that row is **Needs Work**. A real
  call from an agent is Complete.
- **stdout is the transport.** Any `print()` in a server file that runs under
  `stdio_server()` is a bug even if it "seems to work" in their terminal. Check
  for `file=sys.stderr` or a `logging` handler pointed at stderr.
- `inputSchema` vs `input_schema`: with `mcp==1.1.2` the snake-case form fails
  validation. If their fork's docs say `input_schema` (curriculum ≤ 3.3), they
  had to discover the fix themselves; rate Complete if the server runs.
- Graceful degradation: the M5 architecture template claims "continue on
  errors". Check it is true here; M5's documentation row depends on it.
