# Checkpoint 5 Rubric: Evaluation & Documentation (Milestone 5, final)

## What to look at

- **Branch:** `feature/milestone-5-evaluation` (PR targets `feature/milestone-4-mcp-pipeline`)
- **Key files:** `data/evaluation/golden_dataset.json`, `src/evaluation/evaluator.py`,
  `data/evaluation/evaluation_report.md`, `README.md`, `docs/architecture.md`,
  `docs/deployment.md`, `tests/test_evaluator.py`
- **Run:**

```bash
pytest -v                            # offline: evaluator with a faked judge, metrics math
python -m src.evaluation.evaluator   # live, needs a key; writes the report
ruff check src/ tests/
python -m src.complete_pipeline      # end-to-end, needs a key
```

Also open the fork's PR list: five stacked PRs, either landed on `main` or ready to
(see `git-workflow.md`, section 4).

## Rubric

| Row | Needs Work | Complete | Above & Beyond |
|---|---|---|---|
| **Golden dataset** | Labels copied without thought; README claims "5 relevant, 5 not" against a 6/4 file | 10 cases, labels sane, description matches the actual split (6 relevant / 4 not) | 20+ cases with genuine edge cases (AI-adjacent, ambiguous) |
| **Evaluator** | Only runs live; crashes without a key; `_judge_relevance` not awaited | Runs offline with a faked judge **and** live; awaits the agent; cases evaluated concurrently or sequentially with awaits | Confusion matrix; per-topic breakdown; threshold sweep |
| **Metrics math** | Precision/recall swapped or divide-by-zero | Accuracy, precision, recall, F1 correct; zero-division guarded; unit test with a known confusion matrix | Confidence intervals or multiple runs averaged |
| **Report** | Not generated or not committed | `evaluation_report.md` with overall metrics and per-case pass/fail + reasoning | Failure analysis with prompt changes tried |
| **Documentation describes THIS project** | Two or more unedited boilerplate claims (e.g. `logs/app.log`, "Observer: Pipeline coordination", "balanced 5/5", `ENVIRONMENT` variable the code never reads) | README, `architecture.md`, `deployment.md` reflect the code as it is: run commands use `python -m`, paths match, claims verifiable | **API reference** for the public classes; sequence/architecture diagram generated from the code |
| **Code quality** | `ruff check` errors; `black`/`isort`/`pylint` commands left in docs | `ruff format` + `ruff check` clean across `src/` and `tests/` | Pre-commit config |
| **Pipeline end to end** | `python -m src.complete_pipeline` fails | Runs through fetch → DB → filter → summarize → write; newsletter produced | Scheduled run documented and tested (cron / Task Scheduler) |
| **Tests + coverage** | `pytest` fails offline; coverage < 60% | All offline tests pass; coverage ≥ 60% | ≥ 80% |
| **Stacked PRs** | PRs target wrong bases; squash-merged (history broken) | Five PRs in order; either landed on `main` via Option A or B in `git-workflow.md`, or ready to | Clean merge, earlier PRs closed with references |
| **Final PR** | Template unedited | PR against the M4 branch; metrics filled in from the real report | Retrospective: what they'd change |

## Grading notes

- **Documentation row:** the old M5 templates claimed behaviour the pipeline did
  not have. Count unedited boilerplate claims: **two or more = Needs Work**. Known
  boilerplate tells: `logs/app.log` / `logs/error.log`, "Observer" pattern,
  "Balanced (5 relevant, 5 not)", "API reference" listed as delivered when none
  exists, `ENVIRONMENT=production` behaviour.
- **API reference** is listed nowhere in the required steps. If present and real,
  it is Above & Beyond on the Documentation row; its absence is never a deduction.
- Expected live metrics are roughly 80–90% accuracy. Lower is not automatically
  Needs Work: check whether the report shows the participant *understood* why
  (threshold, prompt, label quality). No reflection + low metrics = Needs Work.
- Final checkpoint: the Stacked PRs and Documentation rows depend on how the
  branches landed on `main`, so grade them from the fork's `main` history, not
  only the final PR diff.
