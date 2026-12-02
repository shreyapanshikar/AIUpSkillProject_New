# Checkpoint 3 Rubric: First Agent with Tools (Milestone 3)

## What to look at

- **Branch:** `feature/milestone-3-agent` (PR targets `feature/milestone-2-solid`)
- **Key files:** `src/agents/base_agent.py`, `src/agents/news_filter_agent.py`,
  `src/agents/enhanced_filter_agent.py`, `src/tools/calculator.py`, `src/tools/web_search.py`,
  `src/pipeline.py`, `tests/test_news_filter_agent.py`
- **Run:**

```bash
pytest -v                       # offline: _call_llm faked, no key needed
pytest -v -m integration        # optional: real model, needs a key
python -m src.pipeline          # fetch -> filter, needs a key
python -m src.tools.calculator  # last line must be a rejected __import__ call
```

## Rubric

| Row | Needs Work | Complete | Above & Beyond |
|---|---|---|---|
| **Agent architecture** | No base class, or `execute()` re-implemented per agent | `BaseAgent` Template Method (`load → process → save`) with three abstract steps; `NewsFilterAgent` implements them | Agents composable (output of one is typed input of the next) |
| **Async discipline** | Blocking `litellm.completion()` inside `async def`; articles judged one at a time | `await acompletion(...)` (or `asyncio.to_thread(completion, ...)`); `_judge_relevance` is awaited; articles judged concurrently with a bounded semaphore | Retry with backoff on provider rate-limit errors |
| **Prompt + parsing** | JSON parsing crashes on code fences or prose; no examples in the prompt | Few-shot prompt with explicit JSON schema; fenced JSON extracted; validation of required keys | Structured-output / JSON mode used where the provider supports it |
| **Robustness** | One bad model response crashes the run | Unparseable output → article dropped with a logged reason; division-by-zero guarded in the report | Per-article error recorded in the output file |
| **Tool use** | `EnhancedFilterAgent` raises `TypeError` on construction; tools never reach the model | Tool schemas in OpenAI/LiteLLM format; tool-call loop executes registered functions and feeds results back; **any** working way of threading `tools` to `BaseAgent` | Tool results cached; loop limit configurable; tool errors returned to the model instead of raised |
| **Calculator safety** | `eval()` with empty builtins (or any `eval`/`exec`) | AST whitelist (constants, binary/unary arithmetic only); `__import__('os')` is rejected | Exponent/size limits tested |
| **Pipeline integration** | `FetchOrchestrator()` called with no arguments (undoes M2 DI), or fetchers re-wired inside `pipeline.py` | `src/pipeline.py` reuses `build_orchestrator()` from `src/main.py` | Pipeline stages configurable from CLI |
| **Tests** | Tests need a live key; `pytest` fails offline | Offline tests fake `_call_llm` (filter kept/dropped, bad JSON, fence stripping); tool functions unit-tested; live test marked `integration` | `EnhancedFilterAgent` tool loop tested with a faked `acompletion` returning `tool_calls` |
| **Code quality** | `ruff check` errors; missing imports (`json`, `Dict`) | `ruff format` + `ruff check` clean | Type hints + docstrings throughout |
| **PR** | Wrong base; checklist unfilled | PR against the M2 branch; checklist in the template honestly ticked | Sample filtered output attached |

## Grading notes

- **Tool use:** the old template passed `tools=` to a parent `__init__` that took
  no arguments. If the participant found *any* workaround that gets the schemas
  onto the agent and into the model call, that row is Complete.
- **Async:** the old template called the synchronous `completion()` from inside
  the async flow. A participant who kept `completion()` is Needs Work on the
  Async row only if the docs they followed (check their fork's `docs/`) used
  `acompletion`; for a fork on curriculum 3.3 or earlier, rate that row Complete
  and leave a comment.
- **Pipeline:** a no-argument `FetchOrchestrator()` here is Needs Work on the
  Pipeline row of *this* checkpoint. Don't re-grade Checkpoint 2's DIP row for it.
- The live test only asserts the GPT-4 article is kept. Don't fail a participant
  because the model kept the JavaScript article too.
