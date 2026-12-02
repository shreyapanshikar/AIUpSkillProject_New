# Milestone 5: Evaluation & Documentation

**⏰ Time Commitment:** 2-3 evenings (4-6 hours)  
**When:** Week 5, Days 23-25  
**Prerequisites:** Milestone 4 submitted (PR open — the review does not need to be done)  
**Checkpoint:** ✓ Checkpoint 5 (FINAL - after completion)  
**Last updated:** 2026-11-13  
**Next:** Project Complete! 🎉

---

> ✋ **Write this code yourself, by hand.** No AI coding agents or assistants
> (Copilot, Claude Code, Cursor and similar) for milestone code. A milestone
> with agent traces fails and is redone. See the
> [README rule](../../README.md#write-your-own-code-no-agentic-coding).

---

## 🎯 Learning Objectives

By the end of this week, you will:
- Create golden evaluation datasets
- Implement basic evaluation metrics
- Measure AI agent quality
- Write comprehensive documentation
- Complete production-ready project
- Have portfolio-quality work

**This is the final polish!** ✨

---

## 📚 Week 5 Overview

```
Week 5: Quality & Completion
├── Evening 23 (Mon): Golden Dataset + Basic Evaluation
├── Evening 24 (Tue): Documentation
└── Evening 25 (Wed): Final PR

Total: 4-6 hours over 2-3 evenings
```

---

## 🌿 Step 0: Create Your Milestone 5 Branch (2 min)

Branch **from your Milestone 4 branch** (see [`git-workflow.md`](git-workflow.md)):

```bash
git switch feature/milestone-4-mcp-pipeline
git switch -c feature/milestone-5-evaluation
```

---

## 🌙 Evening 23: Golden Dataset + Evaluation

**⏰ Time:** 2-2.5 hours  
**Goal:** Create evaluation framework

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:15 PM (45 min) - Create golden dataset
├── 8:15-9:00 PM (45 min) - Implement metrics
└── 9:00-9:30 PM (30 min) - Run evaluation
9:30 PM - Done!
```

---

### **Step 1: Create Golden Dataset (45 min)**

**File:** `data/evaluation/golden_dataset.json`

```json
{
  "description": "Golden dataset for evaluating news filtering",
  "version": "1.0",
  "created": "2026-01-15",
  "test_cases": [
    {
      "id": 1,
      "title": "GPT-4 Released by OpenAI",
      "summary": "OpenAI announces GPT-4, their most advanced language model with improved reasoning and multimodal capabilities.",
      "expected_relevant": true,
      "expected_score": 10,
      "reason": "Core AI/ML development"
    },
    {
      "id": 2,
      "title": "New JavaScript Framework Released",
      "summary": "Vue.js 4 brings improved performance and better TypeScript support.",
      "expected_relevant": false,
      "expected_score": 1,
      "reason": "Web development, not AI"
    },
    {
      "id": 3,
      "title": "Machine Learning in Healthcare Breakthrough",
      "summary": "Researchers use deep learning to predict disease outcomes with 95% accuracy.",
      "expected_relevant": true,
      "expected_score": 9,
      "reason": "ML application in important domain"
    },
    {
      "id": 4,
      "title": "Docker 25 Released",
      "summary": "Container platform adds new features for developers.",
      "expected_relevant": false,
      "expected_score": 2,
      "reason": "DevOps, not directly AI"
    },
    {
      "id": 5,
      "title": "Stable Diffusion 3.0 Improves Image Generation",
      "summary": "New version of text-to-image model produces more realistic results.",
      "expected_relevant": true,
      "expected_score": 10,
      "reason": "Core AI/generative models"
    },
    {
      "id": 6,
      "title": "PostgreSQL 16 Features",
      "summary": "Database adds JSON improvements and performance enhancements.",
      "expected_relevant": false,
      "expected_score": 1,
      "reason": "Database, not AI"
    },
    {
      "id": 7,
      "title": "Neural Network Optimizes Traffic Flow",
      "summary": "City implements AI system to reduce congestion by 30%.",
      "expected_relevant": true,
      "expected_score": 8,
      "reason": "AI application in real-world problem"
    },
    {
      "id": 8,
      "title": "Recipe for Perfect Pizza Dough",
      "summary": "Chef shares secret technique for crispy crust.",
      "expected_relevant": false,
      "expected_score": 0,
      "reason": "Food/cooking, not AI"
    },
    {
      "id": 9,
      "title": "Transformer Architecture Explained",
      "summary": "Deep dive into attention mechanisms and self-attention in modern NLP models.",
      "expected_relevant": true,
      "expected_score": 9,
      "reason": "Core AI/ML architecture"
    },
    {
      "id": 10,
      "title": "AI Ethics Guidelines Published",
      "summary": "Organization releases framework for responsible AI development.",
      "expected_relevant": true,
      "expected_score": 7,
      "reason": "AI governance and ethics"
    }
  ]
}
```

---

### **Step 2: Implement Evaluation (45 min)**

**File:** `src/evaluation/evaluator.py`

`_judge_relevance` is `async` (M3), so the evaluator awaits it. The ten test
cases are independent, so they are judged **concurrently** with
`asyncio.gather`, capped by a semaphore — the same pattern as the filter agent's
`_process`.

```python
"""Evaluation framework for news filtering agent."""
import asyncio
import json
from pathlib import Path
from typing import Dict, List

from src.agents.news_filter_agent import NewsFilterAgent


class FilterEvaluator:
    """
    Evaluates news filtering agent.

    Measures:
    - Accuracy (correct classification)
    - Precision (% of predicted-relevant that are actually relevant)
    - Recall (% of actual relevant found)
    - F1 (harmonic mean of precision and recall)
    """

    def __init__(
        self,
        golden_dataset_path: str,
        agent: NewsFilterAgent | None = None,
        max_concurrent: int = 5,
    ):
        self.golden_dataset_path = Path(golden_dataset_path)
        self.agent = agent or NewsFilterAgent()   # injectable -> testable offline
        self.relevance_threshold = 6
        self.max_concurrent = max_concurrent

    async def evaluate(self) -> Dict:
        """Run evaluation on golden dataset."""
        with open(self.golden_dataset_path) as f:
            dataset = json.load(f)

        test_cases = dataset['test_cases']
        print(f"📊 Evaluating on {len(test_cases)} test cases ({self.max_concurrent} at a time)...")

        semaphore = asyncio.Semaphore(self.max_concurrent)

        async def judge(test_case: Dict) -> Dict:
            async with semaphore:
                return await self.agent._judge_relevance({
                    'title': test_case['title'],
                    'summary': test_case['summary'],
                })

        judgments = await asyncio.gather(*(judge(tc) for tc in test_cases))

        results = []
        for test_case, judgment in zip(test_cases, judgments):
            predicted_relevant = (
                judgment['relevant']
                and judgment['relevance_score'] >= self.relevance_threshold
            )
            expected_relevant = test_case['expected_relevant']
            correct = predicted_relevant == expected_relevant

            results.append({
                'test_case_id': test_case['id'],
                'title': test_case['title'],
                'expected': expected_relevant,
                'predicted': predicted_relevant,
                'correct': correct,
                'score': judgment['relevance_score'],
                'reasoning': judgment['reasoning'],
            })

            status = "✅" if correct else "❌"
            print(f"   [{test_case['id']}] {status} {test_case['title'][:50]}  "
                  f"expected={expected_relevant} predicted={predicted_relevant}")

        metrics = self._calculate_metrics(results)

        return {
            'results': results,
            'metrics': metrics,
            'test_cases': len(test_cases),
        }

    @staticmethod
    def _calculate_metrics(results: List[Dict]) -> Dict:
        """Calculate accuracy, precision, recall and F1 from per-case results."""
        correct = sum(1 for r in results if r['correct'])
        accuracy = correct / len(results) if results else 0.0

        true_positives = sum(1 for r in results if r['expected'] and r['predicted'])
        false_positives = sum(1 for r in results if not r['expected'] and r['predicted'])
        false_negatives = sum(1 for r in results if r['expected'] and not r['predicted'])

        precision = (
            true_positives / (true_positives + false_positives)
            if (true_positives + false_positives) > 0
            else 0.0
        )
        recall = (
            true_positives / (true_positives + false_negatives)
            if (true_positives + false_negatives) > 0
            else 0.0
        )
        f1 = (
            2 * (precision * recall) / (precision + recall)
            if (precision + recall) > 0
            else 0.0
        )

        return {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'correct': correct,
            'total': len(results),
        }

    async def save_report(self, evaluation: Dict, output_path: str):
        """Save evaluation report."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            f.write("# News Filter Agent - Evaluation Report\n\n")

            metrics = evaluation['metrics']
            f.write("## Overall Metrics\n\n")
            f.write(f"- **Accuracy:** {metrics['accuracy']:.1%}\n")
            f.write(f"- **Precision:** {metrics['precision']:.1%}\n")
            f.write(f"- **Recall:** {metrics['recall']:.1%}\n")
            f.write(f"- **F1 Score:** {metrics['f1_score']:.3f}\n")
            f.write(f"- **Test Cases:** {metrics['correct']}/{metrics['total']} correct\n\n")

            f.write("## Test Results\n\n")
            for result in evaluation['results']:
                status = "✅ PASS" if result['correct'] else "❌ FAIL"
                f.write(f"### [{result['test_case_id']}] {status}\n\n")
                f.write(f"**Title:** {result['title']}\n\n")
                f.write(f"- Expected: {'Relevant' if result['expected'] else 'Not Relevant'}\n")
                f.write(f"- Predicted: {'Relevant' if result['predicted'] else 'Not Relevant'} (score: {result['score']})\n")
                f.write(f"- Reasoning: {result['reasoning']}\n\n")
                f.write("---\n\n")

        print(f"💾 Evaluation report saved to {output_path}")


# Run evaluation
async def run_evaluation():
    """Run evaluation and save report."""
    print("=" * 60)
    print("  News Filter Agent Evaluation")
    print("=" * 60)

    evaluator = FilterEvaluator("data/evaluation/golden_dataset.json")
    evaluation = await evaluator.evaluate()

    print("\n📊 Results:")
    print(f"   Accuracy:  {evaluation['metrics']['accuracy']:.1%}")
    print(f"   Precision: {evaluation['metrics']['precision']:.1%}")
    print(f"   Recall:    {evaluation['metrics']['recall']:.1%}")
    print(f"   F1 Score:  {evaluation['metrics']['f1_score']:.3f}")

    await evaluator.save_report(evaluation, "data/evaluation/evaluation_report.md")

    print("\n✅ Evaluation complete!")
    print("   Report: data/evaluation/evaluation_report.md")


if __name__ == "__main__":
    asyncio.run(run_evaluation())
```

**Tests.** The metrics math is pure, so test it with hand-built results where
you know the answer. The `evaluate()` loop is tested offline by injecting an
agent whose `_judge_relevance` is faked — no API key, no network.

**File:** `tests/test_evaluator.py`

```python
"""Offline tests for FilterEvaluator."""
import json

import pytest

from src.agents.news_filter_agent import NewsFilterAgent
from src.evaluation.evaluator import FilterEvaluator


def test_calculate_metrics_known_values():
    # 2 TP, 1 FP, 1 FN, 1 TN  ->  precision 2/3, recall 2/3, accuracy 3/5
    results = [
        {"expected": True,  "predicted": True,  "correct": True},
        {"expected": True,  "predicted": True,  "correct": True},
        {"expected": False, "predicted": True,  "correct": False},
        {"expected": True,  "predicted": False, "correct": False},
        {"expected": False, "predicted": False, "correct": True},
    ]
    m = FilterEvaluator._calculate_metrics(results)

    assert m["accuracy"] == pytest.approx(3 / 5)
    assert m["precision"] == pytest.approx(2 / 3)
    assert m["recall"] == pytest.approx(2 / 3)
    assert m["f1_score"] == pytest.approx(2 / 3)
    assert m["correct"] == 3 and m["total"] == 5


def test_calculate_metrics_handles_no_positives():
    results = [{"expected": False, "predicted": False, "correct": True}]
    m = FilterEvaluator._calculate_metrics(results)
    assert m["precision"] == 0.0 and m["recall"] == 0.0 and m["f1_score"] == 0.0


@pytest.mark.asyncio
async def test_evaluate_offline(tmp_path, monkeypatch):
    dataset = {"test_cases": [
        {"id": 1, "title": "GPT-5 announced", "summary": "LLM news", "expected_relevant": True},
        {"id": 2, "title": "Pizza dough recipe", "summary": "cooking", "expected_relevant": False},
        {"id": 3, "title": "Vision model beats humans", "summary": "AI", "expected_relevant": True},
    ]}
    golden = tmp_path / "golden.json"
    golden.write_text(json.dumps(dataset))

    agent = NewsFilterAgent(model="fake-model")

    async def fake_judge(article):
        relevant = "GPT" in article["title"]   # deliberately misses case 3
        return {"relevant": relevant, "relevance_score": 9 if relevant else 1,
                "reasoning": "fake", "key_topics": []}

    monkeypatch.setattr(agent, "_judge_relevance", fake_judge)

    evaluation = await FilterEvaluator(str(golden), agent=agent).evaluate()

    assert evaluation["test_cases"] == 3
    assert evaluation["metrics"]["correct"] == 2
    assert evaluation["metrics"]["recall"] == pytest.approx(0.5)   # 1 of 2 relevant found
    assert evaluation["metrics"]["precision"] == pytest.approx(1.0)

    await FilterEvaluator(str(golden), agent=agent).save_report(evaluation, str(tmp_path / "report.md"))
    assert "Evaluation Report" in (tmp_path / "report.md").read_text()
```

```bash
pytest tests/test_evaluator.py -v
# 3 passed — no API key needed ✅
```

The live run against the real model is `python -m src.evaluation.evaluator`
(next step).

---

### **Step 3: Run Evaluation (30 min)**

```bash
# Create golden dataset (already created above)
mkdir data/evaluation    # same command on macOS/Linux/Windows

# Copy golden_dataset.json to data/evaluation/

# Run evaluation
python -m src.evaluation.evaluator

# Check report
cat data/evaluation/evaluation_report.md
```

**Expected output:**

```
Accuracy:  80-90%
Precision: 85-95%
Recall:    75-85%
F1 Score:  0.800-0.900
```

If metrics are low, you can:
- Improve prompts
- Adjust threshold
- Add more examples

---

### **Evening 23 Deliverable:**

✅ Golden dataset created (10 test cases)  
✅ Evaluation framework implemented  
✅ Metrics calculated (accuracy, precision, recall, F1)  
✅ Evaluation report generated  
✅ Quality measured  

**Time used:** 2-2.5 hours

---

## 🌙 Evening 24: Documentation

**⏰ Time:** 1.5-2 hours  
**Goal:** Write comprehensive documentation

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:15 PM (45 min) - Update README
├── 8:15-9:00 PM (45 min) - Write architecture doc
└── 9:00-9:30 PM (30 min) - Quick deployment guide
9:30 PM - Done!
```

---

### **Step 1: Update README (45 min)**

**File:** `README.md`

```markdown
# AI Upskill Project

**Multi-agent news aggregation system with MCP integration**

A production-ready AI agent pipeline that fetches, filters, summarizes, and writes AI/ML news newsletters.

## Features

- 🚀 **Async News Fetching** from multiple sources (HackerNews, RSS)
- 🤖 **AI-Powered Filtering** via LiteLLM (default: Claude Haiku 4.5; swap providers via env var)
- 🔧 **MCP Integration** with reusable tools
- 📝 **Multi-Agent Pipeline** (Filter → Summarize → Write)
- 💾 **SQLite Database** for article storage
- 📊 **Evaluation Framework** for quality measurement
- ✅ **60%+ Test Coverage**

## Quick Start

### Prerequisites

- Python 3.11+
- One LLM provider API key (Anthropic recommended; OpenAI, Gemini, or any other [LiteLLM-supported provider](https://docs.litellm.ai/docs/providers) also works)

### Installation

```bash
# Clone your fork
git clone https://github.com/<your-github-username>/AIUpskillProject.git
cd AIUpskillProject

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows PowerShell: venv\Scripts\activate | Git Bash: source venv/Scripts/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your provider API key
```

### Run Complete Pipeline

```bash
# Run the complete pipeline
python -m src.complete_pipeline

# Output will be in:
# - data/output/newsletter.md (final newsletter)
# - data/context/ (intermediate outputs)
# - data/news_agent.db (article database)
```

### Run Individual Components

```bash
# Fetch articles only
python -m src.main

# Filter articles with AI
python -m src.pipeline

# Evaluate filtering quality
python -m src.evaluation.evaluator
```

## Architecture

```
┌─────────────────────────────────────────────┐
│         News Sources                         │
│  HackerNews | RSS Feeds | GitHub Trending   │
└──────────────────┬──────────────────────────┘
                   │
                   ▼
        ┌──────────────────┐
        │ Fetch Orchestrator│
        │   (Milestone 1)   │
        └──────────┬────────┘
                   │
                   ▼
            ┌──────────┐
            │ Database │ ← MCP Server
            │ (SQLite) │
            └──────────┘
                   │
                   ▼
        ┌──────────────────┐
        │  FilterAgent      │
        │   (LLM + Tools)   │
        └──────────┬────────┘
                   │
                   ▼
        ┌──────────────────┐
        │ SummarizerAgent   │
        │  (+ SearchSkill)  │
        └──────────┬────────┘
                   │
                   ▼
        ┌──────────────────┐
        │  WriterAgent      │
        │   (Newsletter)    │
        └──────────┬────────┘
                   │
                   ▼
           📄 Newsletter.md
```

## Project Structure

```
AIUpskillProject/
├── src/
│   ├── models/          # Article dataclass
│   ├── fetchers/        # HackerNews, RSS, GitHub Trending (BaseFetcher)
│   ├── transformers/    # ArticleTransformer (raw data -> Article)
│   ├── factories/       # FetcherFactory
│   ├── strategies/      # Rate-limit strategies
│   ├── utils/           # RateLimiter (M1)
│   ├── storage/         # MarkdownStorage, ArticleStorage, db_manager.py (SQLite)
│   ├── orchestration/   # FetchOrchestrator (DI)
│   ├── agents/          # AI agents
│   │   ├── base_agent.py
│   │   ├── news_filter_agent.py
│   │   ├── summarizer_agent.py
│   │   └── writer_agent.py
│   ├── mcp_servers/     # MCP servers + client
│   │   ├── hello_server.py
│   │   ├── database_server.py
│   │   └── simple_client.py
│   ├── skills/          # Reusable skills
│   │   └── search_skill.py
│   ├── tools/           # LLM-callable tools (calculator, web_search)
│   ├── evaluation/      # Evaluation framework
│   ├── main.py          # build_orchestrator() — composition root
│   ├── pipeline.py      # Fetch -> Filter
│   └── complete_pipeline.py
├── tests/               # Test suite
├── data/
│   ├── articles/        # Fetched articles
│   ├── context/         # Agent outputs
│   ├── output/          # Final newsletter
│   └── evaluation/      # Evaluation data
└── docs/                # Documentation
```

## Key Technologies

- **Python 3.11+** - Core language
- **aiohttp** - Async HTTP requests
- **LiteLLM** - LLM provider abstraction (default: Claude Haiku 4.5)
- **MCP** - Model Context Protocol
- **SQLite** - Local database
- **pytest** - Testing framework
- **ruff** - Formatting + linting

## Milestones Completed

- ✅ Milestone 0: Setup
- ✅ Milestone 1: Async News Fetcher
- ✅ Milestone 2: SOLID Refactoring
- ✅ Milestone 3: First Agent with Tools
- ✅ Milestone 4: MCP-Powered Pipeline
- ✅ Milestone 5: Evaluation & Documentation

## Evaluation Metrics

- **Accuracy:** 85%+
- **Precision:** 90%+
- **Recall:** 80%+
- **F1 Score:** 0.850+

See: `data/evaluation/evaluation_report.md`

## Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=term-missing

# Target: 60%+ coverage ✅
```

## Development

### Code Style

```bash
# Format code + sort imports
ruff format src/ tests/

# Lint (auto-fix what's safe)
ruff check src/ tests/ --fix
```

### Adding New Sources

1. Create fetcher in `src/fetchers/`
2. Inherit from `BaseFetcher`
3. Implement `fetch_articles()` and `get_source_name()`
4. Register in `FetchOrchestrator`

### Adding New MCP Tools

1. Add tool schema to MCP server
2. Implement tool function
3. Register in `@server.call_tool()`
4. Test with MCP client

## License

MIT

## Acknowledgments

Built as part of AI Agent Onboarding curriculum (v3.3).
```

---

### **Step 2: Architecture Documentation (45 min)**

**File:** `docs/architecture.md`

```markdown
# Architecture Documentation

## System Overview

Multi-agent AI system for news aggregation and newsletter generation.

## Design Principles

1. **SOLID Principles**
   - Single Responsibility: Each agent has one job
   - Open/Closed: Easy to add new sources/agents
   - Dependency Inversion: Agents depend on abstractions

2. **Design Patterns**
   - Template Method: BaseAgent
   - Factory: FetcherFactory
   - Strategy: Rate limiting

3. **Async-First**
   - All I/O is async
   - Concurrent fetching
   - Non-blocking operations

## Component Details

### 1. Fetchers (Milestone 1)

**Purpose:** Fetch articles from external sources

**Sources:**
- HackerNews API
- RSS feeds

**Key Features:**
- Async concurrent fetching
- Rate limiting (10 concurrent max)
- Error handling
- Markdown output

### 2. Agents (Milestones 3-4)

**BaseAgent:**
- Template Method pattern
- Consistent lifecycle: load → process → save
- LLM integration
- Tool support

**NewsFilterAgent:**
- Filters AI/ML relevant articles
- Uses the configured LLM (via LiteLLM) for classification
- Returns relevance scores
- JSON output parsing

**SummarizerAgent:**
- Groups articles by topic
- Generates topic summaries
- Uses SearchSkill to pull related articles from the database via MCP

**WriterAgent:**
- Writes engaging newsletter
- Professional tone
- Structured format

### 3. MCP Integration (Milestone 4)

**Database MCP Server:**
- Provides 3 tools: query, search, get_sources
- SQLite backend
- Stdio transport

**SearchSkill:**
- High-level abstraction over MCP
- Combines database search
- Reusable across agents

### 4. Pipeline Orchestration

**Flow:**
```
Fetch → Database → Filter → Summarize → Write
```

**Error Handling:**
- Each stage wrapped in try/except
- A failed stage is logged and the pipeline degrades gracefully
- Later stages that can't run without the failed output are skipped

### 5. Evaluation (Milestone 5)

**Golden Dataset:**
- 10 hand-labeled examples
- Covers edge cases
- 6 relevant, 4 not relevant

**Metrics:**
- Accuracy: Overall correctness
- Precision: Relevant accuracy
- Recall: Find all relevant
- F1: Harmonic mean

## Data Flow

```
1. External APIs
   ↓
2. Fetchers (async)
   ↓
3. Markdown Files + Database
   ↓
4. FilterAgent (LLM via LiteLLM)
   ↓
5. Filtered Markdown
   ↓
6. SummarizerAgent (LLM + SearchSkill)
   ↓
7. Summary Markdown
   ↓
8. WriterAgent (LLM)
   ↓
9. Newsletter Markdown
```

## Technology Choices

**Why Python?**
- Excellent async support
- Rich AI/ML ecosystem
- Easy to learn and maintain

**Why LiteLLM + Claude Haiku 4.5?**
- LiteLLM lets us swap providers via env var — no code changes
- Claude Haiku is cheap (~$1.50 for the whole curriculum at typical usage)
- Anthropic's $5 trial credit covers it without paying
- Solid function-calling and JSON output support
- Aligns with Blend's broader Claude tooling

**Why SQLite?**
- No server required
- Perfect for local development
- Easy to deploy

**Why MCP?**
- Industry standard emerging
- Tool reusability
- LLM-agnostic

**Why Markdown?**
- Human-readable
- Git-friendly
- Easy to debug
- Flexible format

## Performance

**Metrics:**
- Fetch 30 articles: ~2-3 seconds
- Filter 30 articles: ~10-15 seconds (5 concurrent LLM calls)
- Complete pipeline: ~2-3 minutes

**Bottlenecks:**
- LLM API calls (rate limited)
- Network I/O

**Optimizations:**
- Concurrent fetching
- Rate limiting
- Caching (future)

## Security

**API Keys:**
- Stored in .env (not committed)
- Loaded at runtime
- Never logged

**Input Validation:**
- URL validation
- SQL injection prevention (parameterized queries)
- LLM output parsing (safe JSON)

**Rate Limiting:**
- Prevents API abuse
- Semaphore-based
- Configurable

## Future Enhancements

1. **More Sources**
   - Twitter API
   - Reddit
   - Research papers (arXiv)

2. **Better Evaluation**
   - Larger golden dataset
   - A/B testing framework
   - Human feedback loop

3. **Deployment**
   - Docker container
   - Scheduled runs (cron)
   - Web interface

4. **Advanced Features**
   - Semantic search
   - Personalization
   - Multi-language support
```

---

### **Step 3: Quick Deployment Guide (30 min)**

**File:** `docs/deployment.md`

```markdown
# Deployment Guide

## Local Deployment (Recommended for Learning)

This project is designed to run locally. No cloud deployment needed!

### Requirements

- macOS, Linux, or Windows
- Python 3.11+
- 2GB RAM
- 1GB disk space

### Setup

See README.md for installation.

### Running

```bash
# Activate environment
source venv/bin/activate  # Windows PowerShell: venv\Scripts\activate | Git Bash: source venv/Scripts/activate

# Run pipeline
python -m src.complete_pipeline
```

### Scheduling

**macOS/Linux (cron):**

```bash
# Edit crontab
crontab -e

# Add line to run daily at 9 AM
0 9 * * * cd /path/to/project && /path/to/venv/bin/python -m src.complete_pipeline 2>> logs/pipeline.log
```

**Windows (Task Scheduler):**

1. Open Task Scheduler
2. Create Basic Task
3. Set trigger: Daily at 9 AM
4. Action: Start a program
5. Program: `C:\path\to\venv\Scripts\python.exe`
6. Arguments: `-m src.complete_pipeline`
7. Start in: `C:\path\to\project`

## Docker (Optional)

**Dockerfile:**

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "-m", "src.complete_pipeline"]
```

**Build and run:**

```bash
docker build -t aiupskillproject .
docker run -v "$(pwd)/data:/app/data" aiupskillproject     # PowerShell: use ${PWD} instead of $(pwd)
```

## Configuration

**Environment Variables:**

- `LITELLM_MODEL` - Required (default: `claude-haiku-4-5-20251001`)
- `ANTHROPIC_API_KEY` (or `OPENAI_API_KEY` / `GEMINI_API_KEY` / etc.) - Required, must match the provider in `LITELLM_MODEL`
- `LOG_LEVEL` - INFO (default) / DEBUG / WARNING; read by `complete_pipeline`'s logging setup

## Monitoring

**Logs:** the pipeline and the MCP servers log to **stderr** (stdout is reserved
for MCP's stdio transport). Nothing writes log files by itself; redirect when you
schedule it:

```bash
mkdir logs
python -m src.complete_pipeline 2>> logs/pipeline.log

# Then
tail -f logs/pipeline.log                    # macOS/Linux
# Get-Content logs/pipeline.log -Wait        # Windows PowerShell
```

**Database size:**

```bash
# Check database
sqlite3 data/news_agent.db "SELECT COUNT(*) FROM articles;"
```

## Troubleshooting

**API rate limits:**
- Reduce fetch frequency
- Increase delays between calls

**Out of disk space:**
- Clean old articles
- Reduce retention period

**LLM errors:**
- Check API key
- Verify internet connection
- Check API quotas
```

---

### **Evening 24 Deliverable:**

✅ README updated  
✅ Architecture documented  
✅ Deployment guide written  
✅ Professional documentation  

**Time used:** 1.5-2 hours

---

## 🌙 Evening 25: Final PR

**⏰ Time:** 1 hour  
**Goal:** Final polish and submit

### **Checklist:**

```bash
# 1. Run the offline suite (what the grader runs — no key needed)
pytest tests/ -v
# All should pass ✅

# 1b. Run the live tests once (network + API key)
pytest tests/ -v -m integration

# 2. Check coverage
pytest tests/ --cov=src
# Should be 60%+ ✅

# 3. Format + lint
ruff format src/ tests/
ruff check src/ tests/ --fix

# 4. Verify documentation
cat README.md
cat docs/architecture.md

# 5. Test complete pipeline
python -m src.complete_pipeline
# Should complete successfully ✅

# 6. Check evaluation
cat data/evaluation/evaluation_report.md
# Metrics should be good ✅
```

---

### **Create Final PR**

```markdown
# Milestone 5: Evaluation & Documentation

## Summary

Added evaluation framework and comprehensive documentation to complete the AI agent project.

## What I Added

✅ **Golden Dataset**
- 10 hand-labeled test cases
- 6 relevant, 4 not relevant
- Covers edge cases

✅ **Evaluation Framework**
- Automated evaluation
- Metrics: Accuracy, Precision, Recall, F1
- Evaluation reports

✅ **Documentation**
- Comprehensive README
- Architecture documentation
- Deployment guide
- Usage examples

## Evaluation Results

- **Accuracy:** 85%+
- **Precision:** 90%+
- **Recall:** 80%+
- **F1 Score:** 0.850+

See: `data/evaluation/evaluation_report.md`

## Files Added

**Evaluation:**
- data/evaluation/golden_dataset.json
- src/evaluation/evaluator.py
- data/evaluation/evaluation_report.md

**Documentation:**
- README.md (updated)
- docs/architecture.md
- docs/deployment.md

## Project Complete! 🎉

This completes all 5 milestones of the AI Agent Onboarding project.

**Final Stats:**
- 5 weeks of work
- 6 milestones
- 38-54 hours total
- 60%+ test coverage
- Production-ready system

**What was built:**
- Multi-agent AI system
- MCP integration
- Complete news pipeline
- Evaluation framework
- Comprehensive docs

Ready for portfolio! ✨

---

**Time spent:** 4-6 hours over 2-3 evenings  
**Total project time:** 38-54 hours
```

**Push and open the PR (in your fork):**

```bash
git add .
git commit -m "feat: evaluation framework and project documentation"
git push -u origin feature/milestone-5-evaluation
```

On GitHub, in **your fork**: *New pull request*, **base:
`feature/milestone-4-mcp-pipeline`**, compare: `feature/milestone-5-evaluation`.
Paste the description above, open the PR, add the link to the Cohort Tracker Excel — that is the submission. (Details: [`git-workflow.md`](git-workflow.md).)

**Review is non-blocking:** go ahead and land the stack on `main` per `git-workflow.md` section 4. Want feedback before the final check-in? Message your facilitator on Teams.

### **Landing everything on `main`**

Your fork now has five stacked PRs. Once the M5 PR is open, land the whole
stack using **Option A** from [`git-workflow.md`, section 4](git-workflow.md#4-landing-everything-on-main-at-the-end):
edit the M5 PR and change its base to `main`, merge it with **"Create a merge
commit"**, then close the M1–M4 PRs with a comment "superseded by #<M5 PR>".
Their commits are already on `main` through M5. **Never "Squash and merge"** a
stacked PR — it rewrites history and breaks every PR above it.

---

## 🎉 MILESTONE 5 COMPLETE - PROJECT DONE!

### **What You Accomplished Overall:**

✅ **Week 1:** Async news fetching  
✅ **Week 2:** SOLID principles & refactoring  
✅ **Week 3:** AI agents with tool use  
✅ **Week 4:** MCP servers & multi-agent pipeline  
✅ **Week 5:** Evaluation & documentation  

### **Complete Skill Set (130+ skills):**

**Software Engineering (30 skills):**
- Async programming, SOLID, design patterns, refactoring, testing

**AI Engineering (40 skills):**
- LLM integration, prompt engineering, agents, multi-agent systems

**MCP & Tools (25 skills):**
- MCP protocol, servers, clients, tools, skills

**Production (20 skills):**
- Databases, evaluation, documentation, deployment

**Plus:** Project management, PR reviews, code quality

---

## 📊 Final Project Stats

**Code:**
- ~2000 lines of production code
- ~800 lines of tests
- 60%+ test coverage

**Components:**
- 2 fetchers
- 4 AI agents
- 1 MCP server (3 tools)
- 1 reusable skill
- Complete pipeline

**Documentation:**
- README
- Architecture docs
- Deployment guide
- Evaluation reports

---

## 🏆 Achievements Unlocked

✅ Built production AI system  
✅ MCP expertise (rare skill!)  
✅ Multi-agent orchestration  
✅ Clean architecture (SOLID)  
✅ Comprehensive testing  
✅ Professional documentation  
✅ Portfolio-ready project  

---

## 📝 Checkpoint 5 (FINAL): PR Review

**Your PR will be reviewed for:**

✅ **Evaluation Framework**
- `FilterEvaluator` runs offline (faked agent, `tests/test_evaluator.py` passes) and live (`python -m src.evaluation.evaluator`)
- Accuracy, precision, recall and F1 computed correctly (unit-tested against known values)
- Test cases judged concurrently via `await` + `asyncio.gather`

✅ **Golden Dataset**
- 10 labelled cases with sane `expected_relevant` labels and reasons
- Report lists per-case expected vs predicted
- Live metrics reasonable (roughly 80%+ accuracy)

✅ **Documentation Describes THIS Project**
- README, `docs/architecture.md` and `docs/deployment.md` match the code you actually have
- No boilerplate claims the code doesn't back up (error handling, logging, patterns, dataset balance)
- Run commands work as written (`python -m ...`)

✅ **Code Quality**
- `ruff format` + `ruff check` clean
- Offline suite (`pytest`) green; live suite (`pytest -m integration`) green with a key
- 60%+ coverage

✅ **End to End**
- `python -m src.complete_pipeline` runs through to a newsletter
- Final stack lands on `main` per `git-workflow.md`

**Grading:** automatic, against the Checkpoint 5 rubric, before the final check-in meeting; feedback arrives as a comment on your PR from your facilitator (it doesn't block you)

**See:** [Checkpoint 5 Rubric](../rubrics/checkpoint-5-rubric.md)

---

## 🎓 What's Next?

**You are now:**
- Production-ready AI engineer
- MCP expert
- Multi-agent specialist
- Clean code practitioner

**Career ready for:**
- AI engineering roles
- Agent development
- Tool building
- Architecture design

**Portfolio:**
- Showcase this project
- Highlight MCP skills
- Emphasize multi-agent work
- Show evaluation expertise

---

## 🎉 CONGRATULATIONS! 

**You completed the AI Agent Onboarding Project!**

**Time invested:** 38-54 hours over 5 weeks  
**Return:** Production-ready AI engineering skills  

**Share your success:**
- Post in the Orientation Teams event channel
- Update LinkedIn
- Add to resume
- Show in interviews

**You did it!** 🚀

---

**Questions?** Celebrate in the Orientation Teams event channel

**PROJECT COMPLETE** ✅  
**Date:** [Your completion date]  
**Next:** Use these skills in real projects!
