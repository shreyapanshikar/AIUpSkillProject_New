# Milestone 3: First Agent with Tools

**⏰ Time Commitment:** 4-5 evenings (8-10 hours)  
**When:** Week 3, Days 11-15  
**Prerequisites:** Milestone 2 submitted (PR open — the review does not need to be done)  
**Checkpoint:** ✓ Checkpoint 3 (after completion)  
**Last updated:** 2026-11-13  
**Next Milestone:** [Milestone 4: MCP-Powered Pipeline](milestone-4-mcp-pipeline.md)

---

> ✋ **Write this code yourself, by hand.** No AI coding agents or assistants
> (Copilot, Claude Code, Cursor and similar) for milestone code. A milestone
> with agent traces fails and is redone. See the
> [README rule](../../README.md#write-your-own-code-no-agentic-coding).

---

## 🎯 Learning Objectives

By the end of this week, you will:
- Understand AI agent architecture
- Integrate LiteLLM (provider-agnostic LLM client — Anthropic / OpenAI / Gemini / etc.)
- Engineer effective prompts
- Implement function calling / tool use
- Build NewsFilterAgent that uses tools
- Handle LLM errors gracefully
- Test AI agent behavior

**This is your first real AI code!** 🤖

---

## 📚 Week 3 Overview

```
Week 3: AI Agents
├── Evening 11 (Mon): LiteLLM Setup + Agent Architecture
├── Evening 12 (Tue): NewsFilterAgent + Prompt Engineering
├── Evening 13 (Wed): Add Tool Use (Calculator, Search)
├── Evening 14 (Thu): Test Agent Behavior
└── Evening 15 (Fri): Integration + PR

Total: 8-10 hours over 4-5 evenings
```

---

## 📖 Required Reading (Before Evening 11)

**Read these first (45 minutes total):**

1. **Prompt Engineering Guide (20 min)**
   - https://www.promptingguide.ai/introduction/basics
   - Focus on: Few-shot prompting, Output formatting

2. **LiteLLM Quickstart (15 min)**
   - https://docs.litellm.ai/docs/
   - Read: "Basic Usage" and "Supported Providers" (skim)

3. **Function Calling Overview (10 min)**
   - https://docs.litellm.ai/docs/completion/function_call
   - Understand the concept — LiteLLM uses OpenAI-style function definitions
     that work across providers.

**Done reading?** Create your branch, then start Evening 11! 🚀

---

## 🌿 Step 0: Create Your Milestone 3 Branch (2 min)

Branch **from your Milestone 2 branch** (see [`git-workflow.md`](git-workflow.md)):

```bash
git switch feature/milestone-2-solid
git switch -c feature/milestone-3-agent
```

> ### ⚠️ Keep the async lesson alive
>
> LiteLLM has two entry points: `completion()` (blocking) and `acompletion()`
> (awaitable). Inside an `async def`, a blocking `completion()` call freezes the
> event loop for the whole round-trip — the exact mistake M1 taught you to avoid
> with `feedparser`. Every template this week uses **`await acompletion(...)`**,
> and the filter agent judges articles **concurrently** because of it.

---

## 🌙 Evening 11: LiteLLM Setup + Agent Architecture

**⏰ Time:** 1.5-2 hours  
**Goal:** Verify your LLM access works and design the agent architecture

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - LiteLLM smoke test
├── 8:00-8:30 PM (30 min) - LLM prompting basics
├── 8:30-9:00 PM (30 min) - Design agent architecture
└── 9:00-9:20 PM (20 min) - Create BaseAgent
9:20 PM - Done!
```

---

### **Step 1: LiteLLM Smoke Test (15 min)**

LiteLLM is already installed (it's in `requirements.txt` from M0). You should
also have `LITELLM_MODEL` and a provider key set in `.env` — `verify_setup.py`
in M0 confirmed this works end-to-end.

**Quick sanity check:**

```bash
python -c "import litellm; print('✅ LiteLLM installed')"
```

**Test connection:**

```python
# test_llm.py
import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()

model = os.getenv("LITELLM_MODEL")  # e.g. claude-haiku-4-5-20251001

response = completion(
    model=model,
    messages=[{"role": "user", "content": "Say hello!"}],
)

print(response.choices[0].message.content)
print("✅ LiteLLM working!")
```

```bash
python test_llm.py

# Should print a greeting!
```

**Why LiteLLM?** It normalizes API differences between providers behind a
single function call. The same code runs against Anthropic, OpenAI, Gemini,
or any of [100+ providers](https://docs.litellm.ai/docs/providers) — you swap
providers by changing `LITELLM_MODEL` in `.env`.

---

### **Step 2: LLM Prompting Basics (15 min)**

**Try a few examples:**

```python
# llm_examples.py
import os
from dotenv import load_dotenv
from litellm import completion

load_dotenv()
model = os.getenv("LITELLM_MODEL")


def ask(prompt: str) -> str:
    response = completion(
        model=model,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content


# Example 1: Simple completion
print("Example 1:", ask("Explain async/await in Python in one sentence"))

# Example 2: JSON output
print("\nExample 2:", ask("""
Given this article title: "New AI Model Released"
Output JSON with these fields: relevant (boolean), reason (string)

{"relevant": true/false, "reason": "explanation"}
"""))

# Example 3: Few-shot learning
print("\nExample 3:", ask("""
Classify articles as AI-related or not.

Examples:
Title: "GPT-4 Released" -> AI-related: Yes
Title: "Recipe for Pasta" -> AI-related: No
Title: "Machine Learning in Healthcare" -> AI-related: Yes

Now classify:
Title: "New JavaScript Framework"
"""))
```

```bash
python llm_examples.py

# See how the model responds!
```

---

### **Step 3: Design Agent Architecture (30 min)**

**Create agent base class:**

**File:** `src/agents/base_agent.py`

```python
"""Base class for AI agents."""
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from litellm import acompletion


class BaseAgent(ABC):
    """
    Base class for all AI agents.

    Implements Template Method pattern:
    - execute() orchestrates the workflow
    - Subclasses implement specific steps
    """

    def __init__(self, model: Optional[str] = None):
        """
        Initialize agent.

        Args:
            model: LiteLLM model string. Defaults to LITELLM_MODEL from env.
        """
        self.model = model or os.getenv("LITELLM_MODEL")
        if not self.model:
            raise ValueError(
                "No model configured. Set LITELLM_MODEL in .env "
                "or pass `model=` to the agent constructor."
            )

    async def execute(self, input_path: str, output_path: str) -> Dict[str, Any]:
        """
        Execute agent workflow (Template Method).

        Steps:
        1. Load input context
        2. Process with LLM
        3. Save results

        Args:
            input_path: Path to input markdown file
            output_path: Path to save output

        Returns:
            Result metadata
        """
        print(f"\n🤖 {self.__class__.__name__} starting...")

        # Step 1: Load
        context = await self._load_context(input_path)

        # Step 2: Process
        result = await self._process(context)

        # Step 3: Save
        await self._save_result(result, output_path)

        print(f"✅ {self.__class__.__name__} complete")

        return {
            "input_path": input_path,
            "output_path": output_path,
            "success": True,
        }

    @abstractmethod
    async def _load_context(self, input_path: str) -> Dict[str, Any]:
        """Load input context. Subclasses implement how to read their input."""
        pass

    @abstractmethod
    async def _process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process context with LLM. Subclasses implement their specific logic."""
        pass

    @abstractmethod
    async def _save_result(self, result: Dict[str, Any], output_path: str):
        """Save processing result. Subclasses implement how to save their output."""
        pass

    async def _call_llm(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Call the configured LLM via LiteLLM — without blocking the event loop.

        `acompletion` is the awaitable twin of `completion`. While this agent
        waits for the model, other coroutines (other LLM calls, fetches) run.

        Args:
            prompt: User prompt.
            system: Optional system prompt.

        Returns:
            LLM response text.
        """
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = await acompletion(model=self.model, messages=messages)
            return response.choices[0].message.content
        except Exception as e:
            print(f"❌ LLM call failed: {e}")
            raise
```

**Quick test:**

```python
# test_base_agent.py  (repo root — throwaway)
import asyncio
from src.agents.base_agent import BaseAgent


class HelloAgent(BaseAgent):
    async def _load_context(self, input_path):
        return {"test": "data"}

    async def _process(self, context):
        response = await self._call_llm("Say hello")   # note the await
        return {"response": response}

    async def _save_result(self, result, output_path):
        print(f"Would save: {result}")


asyncio.run(HelloAgent().execute("input.md", "output.md"))
```

```bash
python test_base_agent.py
```

---

### **Evening 11 Deliverable:**

✅ LiteLLM smoke test passing  
✅ Provider key configured and reachable  
✅ BaseAgent architecture defined  
✅ Template Method pattern implemented  
✅ Ready to build real agents  

**Time used:** 1.5-2 hours

---

## 🌙 Evening 12: NewsFilterAgent + Prompt Engineering

**⏰ Time:** 2 hours  
**Goal:** Build agent that filters AI-relevant articles

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Design filtering logic
├── 8:00-8:45 PM (45 min) - Implement NewsFilterAgent
├── 8:45-9:15 PM (30 min) - Engineer prompts
└── 9:15-9:30 PM (15 min) - Test filtering
9:30 PM - Done!
```

---

### **Step 1: Design Filtering Logic (30 min)**

**What makes an article AI-relevant?**

```
Relevant:
✅ Machine learning
✅ Large language models
✅ AI research papers
✅ AI applications
✅ Neural networks
✅ Computer vision
✅ NLP

Not Relevant:
❌ General programming
❌ Web development
❌ DevOps
❌ Databases (unless AI-related)
```

**Output format:**

```json
{
  "relevant": true,
  "relevance_score": 8,
  "reasoning": "Discusses LLM training techniques",
  "key_topics": ["LLM", "training", "optimization"]
}
```

---

### **Step 2: Implement NewsFilterAgent (45 min)**

**File:** `src/agents/news_filter_agent.py`

```python
"""Agent that filters AI-relevant articles."""
import asyncio
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.agents.base_agent import BaseAgent


class NewsFilterAgent(BaseAgent):
    """
    Filters articles for AI/ML relevance.

    Reads articles from markdown, uses LLM to judge relevance,
    saves filtered articles.
    """

    def __init__(self, model: Optional[str] = None, max_concurrent: int = 5):
        super().__init__(model=model)
        self.relevance_threshold = 6  # Out of 10
        self.max_concurrent = max_concurrent  # LLM calls in flight at once

    async def _load_context(self, input_path: str) -> Dict[str, Any]:
        """
        Load articles from markdown file.

        Args:
            input_path: Path to markdown file with articles

        Returns:
            Dict with articles list
        """
        print(f"📖 Loading articles from {input_path}")

        # Read markdown file
        content = Path(input_path).read_text()

        # Parse articles (simple parsing)
        articles = self._parse_markdown(content)

        print(f"   Found {len(articles)} articles")
        return {"articles": articles}

    def _parse_markdown(self, content: str) -> List[Dict]:
        """Parse markdown content to extract articles."""
        articles = []

        # Split by article separator
        sections = content.split('---')

        for section in sections:
            if '##' not in section:
                continue

            # Extract title (line starting with ##)
            title_match = re.search(r'## (.+)', section)
            if not title_match:
                continue

            title = title_match.group(1).strip()

            # Extract URL
            url_match = re.search(r'\*\*URL:\*\* (.+)', section)
            url = url_match.group(1).strip() if url_match else ""

            # Extract summary (last paragraph)
            lines = [l for l in section.split('\n') if l.strip() and not l.startswith('**')]
            summary = lines[-1] if lines else ""

            articles.append({
                'title': title,
                'url': url,
                'summary': summary
            })

        return articles

    async def _process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Filter articles using LLM — concurrently.

        Same idea as M1's story fetching: every judgement is an independent
        network call, so run them with asyncio.gather. A semaphore caps how
        many are in flight so we don't trip the provider's rate limit.
        """
        articles = context['articles']
        print(f"🔍 Filtering {len(articles)} articles ({self.max_concurrent} at a time)...")

        semaphore = asyncio.Semaphore(self.max_concurrent)

        async def judge(article: Dict) -> Dict:
            async with semaphore:
                return await self._judge_relevance(article)

        judgments = await asyncio.gather(*(judge(a) for a in articles))

        filtered = []
        for article, judgment in zip(articles, judgments):
            score = judgment['relevance_score']
            if judgment['relevant'] and score >= self.relevance_threshold:
                filtered.append({
                    **article,
                    'relevance_score': score,
                    'reasoning': judgment['reasoning'],
                    'key_topics': judgment.get('key_topics', [])
                })
                print(f"   ✅ {article['title'][:50]} (score: {score})")
            else:
                print(f"   ❌ {article['title'][:50]} (score: {score})")

        print(f"\n📊 Filtered: {len(filtered)}/{len(articles)} articles")

        return {
            'filtered_articles': filtered,
            'total_input': len(articles),
            'total_output': len(filtered)
        }

    async def _judge_relevance(self, article: Dict) -> Dict:
        """
        Use LLM to judge article relevance.

        Args:
            article: Article dict with title, url, summary

        Returns:
            Dict with relevant, relevance_score, reasoning
        """
        prompt = f"""You are an expert AI/ML news analyst. Judge if this article is relevant to AI/ML.

Article:
Title: {article['title']}
Summary: {article['summary']}

Relevant topics include: Machine Learning, LLMs, Neural Networks, Computer Vision, NLP, AI Research, AI Applications, Deep Learning, Transformers, GPT, Stable Diffusion, AI Ethics, AI Safety

Output ONLY valid JSON with this exact format:
{{
  "relevant": true or false,
  "relevance_score": 1-10,
  "reasoning": "brief explanation",
  "key_topics": ["topic1", "topic2"]
}}

Examples:
- "GPT-4 Released" -> {{"relevant": true, "relevance_score": 10, "reasoning": "Major LLM release", "key_topics": ["LLM", "GPT"]}}
- "New JavaScript Framework" -> {{"relevant": false, "relevance_score": 1, "reasoning": "Web dev, not AI", "key_topics": []}}

Your JSON response:"""

        try:
            response = await self._call_llm(prompt)
            judgment = self._parse_json(response)

            # Validate
            assert 'relevant' in judgment
            assert 'relevance_score' in judgment
            assert 'reasoning' in judgment

            return judgment

        except Exception as e:
            print(f"      ⚠️  Failed to parse LLM response: {e}")
            # Default to not relevant on error
            return {
                'relevant': False,
                'relevance_score': 0,
                'reasoning': f'Failed to judge: {e}',
                'key_topics': []
            }

    @staticmethod
    def _parse_json(response: str) -> Dict:
        """Extract JSON from a response the model may have wrapped in ``` fences."""
        json_text = response
        if '```json' in response:
            json_text = response.split('```json')[1].split('```')[0]
        elif '```' in response:
            json_text = response.split('```')[1].split('```')[0]
        return json.loads(json_text.strip())

    async def _save_result(self, result: Dict[str, Any], output_path: str):
        """
        Save filtered articles to markdown.

        Args:
            result: Dict with filtered_articles
            output_path: Path to save markdown
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        articles = result['filtered_articles']
        total_in = result['total_input']
        rate = (result['total_output'] / total_in * 100) if total_in else 0.0

        with open(output_path, 'w') as f:
            f.write("# Filtered AI/ML Articles\n\n")
            f.write(f"**Total Input:** {total_in}\n")
            f.write(f"**Total Output:** {result['total_output']}\n")
            f.write(f"**Filter Rate:** {rate:.1f}%\n\n")
            f.write("---\n\n")

            for article in articles:
                f.write(f"## {article['title']}\n\n")
                f.write(f"**URL:** {article['url']}\n")
                f.write(f"**Relevance Score:** {article['relevance_score']}/10\n")
                f.write(f"**Reasoning:** {article['reasoning']}\n")
                f.write(f"**Key Topics:** {', '.join(article['key_topics'])}\n\n")
                f.write(f"{article['summary']}\n\n")
                f.write("---\n\n")

        print(f"💾 Saved {len(articles)} filtered articles to {output_path}")
```

> **Why `_judge_relevance` is `async`:** it awaits the LLM. With 30 articles and
> ~1.5s per call, a blocking loop takes ~45s; five in flight takes ~10s. That's
> the M1 speed-up applied to agents.

---

### **Step 3: Test NewsFilterAgent (15 min)**

```python
# test_filter_agent.py
import asyncio
from src.agents.news_filter_agent import NewsFilterAgent


async def test_filter():
    """Test filtering agent."""
    agent = NewsFilterAgent()
    
    # Use articles from Milestone 1
    result = await agent.execute(
        input_path="data/articles/all_articles.md",
        output_path="data/context/filtered_articles.md"
    )
    
    print(f"\n✅ Filtering complete!")
    print(f"   Input: {result['input_path']}")
    print(f"   Output: {result['output_path']}")


if __name__ == "__main__":
    asyncio.run(test_filter())
```

```bash
python test_filter_agent.py

# Should filter your articles!
# Check data/context/filtered_articles.md
```

---

### **Evening 12 Deliverable:**

✅ NewsFilterAgent implemented  
✅ Prompt engineering working  
✅ JSON parsing robust  
✅ Filtering logic tested  
✅ Filtered articles saved  

**Time used:** 2 hours

---

## 🌙 Evening 13: Add Tool Use

**⏰ Time:** 2 hours  
**Goal:** Add function calling / tools to agent

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Understand function calling
├── 8:00-8:45 PM (45 min) - Implement tools (calculator, search)
└── 8:45-9:30 PM (45 min) - Integrate tools with agent
9:30 PM - Done!
```

---

### **Step 1: Create Simple Tools (30 min)**

**File:** `src/tools/calculator.py`

> **Why not `eval()`?** `eval(expr, {"__builtins__": {}})` is a well-known trap:
> an expression like `().__class__.__base__.__subclasses__()` can still reach
> arbitrary code through attribute chains. Tool inputs come from the model, so
> treat them as untrusted. The safe approach is to **parse** the expression and
> only evaluate the handful of node types you allow.

```python
"""Simple calculator tool — arithmetic only, no eval()."""
import ast
import operator
from typing import Any, Dict

# The ONLY operations allowed. Anything else is rejected before evaluation.
_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.USub: operator.neg, ast.UAdd: operator.pos}
_MAX_EXPONENT = 1000  # 2 ** 10_000_000 would hang the agent


def _eval_node(node: ast.AST) -> float:
    """Recursively evaluate a whitelisted arithmetic AST."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value

    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > _MAX_EXPONENT:
            raise ValueError(f"exponent too large (max {_MAX_EXPONENT})")
        return _BINARY_OPS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))

    raise ValueError(f"unsupported expression element: {type(node).__name__}")


def calculator(expression: str) -> Dict[str, Any]:
    """
    Evaluate an arithmetic expression safely.

    Args:
        expression: Math expression (e.g., "2 + 2", "10 * 5", "(1 + 2) ** 3")

    Returns:
        Dict with result or error
    """
    try:
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree.body)
        return {
            "success": True,
            "result": result,
            "expression": expression
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "expression": expression
        }


# Tool schema for LLM — OpenAI / LiteLLM format
CALCULATOR_SCHEMA = {
    "type": "function",
    "function": {
        "name": "calculator",
        "description": "Evaluate arithmetic expressions (+ - * / // % ** and parentheses).",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Arithmetic expression to evaluate (e.g., '2 + 2', '10 * 5')"
                }
            },
            "required": ["expression"]
        }
    }
}


# Test
if __name__ == "__main__":
    print(calculator("2 + 2"))
    print(calculator("10 * 5 + 3"))
    print(calculator("(1 + 2) ** 3"))
    print(calculator("invalid"))
    print(calculator("__import__('os').system('echo pwned')"))  # rejected
```

**File:** `src/tools/web_search.py`

```python
"""Simple web search tool (mock for now)."""
from typing import Any, Dict


def web_search(query: str, num_results: int = 3) -> Dict[str, Any]:
    """
    Search the web (mocked for now).
    
    In reality, would use real search API.
    For learning, returns mock results.
    
    Args:
        query: Search query
        num_results: Number of results
        
    Returns:
        Dict with results
    """
    # Mock results for demonstration
    mock_results = [
        {
            "title": f"Result for: {query}",
            "url": f"https://example.com/search?q={query}",
            "snippet": f"This is a mock search result for '{query}'"
        }
    ] * num_results
    
    return {
        "success": True,
        "query": query,
        "num_results": num_results,
        "results": mock_results
    }


# Tool schema — OpenAI / LiteLLM format
WEB_SEARCH_SCHEMA = {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": "Search the web for current information. Use when you need real-time data.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return (1-10)",
                    "default": 3
                }
            },
            "required": ["query"]
        }
    }
}


# Test
if __name__ == "__main__":
    print(web_search("latest AI news"))
```

---

### **Step 2: Add Function Calling to Agent (45 min)**

**LiteLLM normalizes function calling to the OpenAI shape:** you pass a `tools`
list to `completion()`, and the response includes `tool_calls` when the model
wants to call one. You execute the function, append the result back into the
`messages` list as a `role: "tool"` turn, and call `completion()` again until
the model returns a normal text response.

**Update BaseAgent with tool support.** Replace the constructor and add two
methods. `_call_llm_with_tools` is `async` for the same reason `_call_llm` is:
the tool-call loop makes several model round-trips, and none of them should
block the event loop.

```python
# src/agents/base_agent.py — changed/added parts
import json
import os
from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Optional

from litellm import acompletion


class BaseAgent(ABC):
    def __init__(
        self,
        model: Optional[str] = None,
        tools: Optional[List[Dict]] = None,
    ):
        self.model = model or os.getenv("LITELLM_MODEL")
        if not self.model:
            raise ValueError(
                "No model configured. Set LITELLM_MODEL in .env "
                "or pass `model=` to the agent constructor."
            )
        self.tools = tools or []                      # tool SCHEMAS sent to the model
        self.tool_functions: Dict[str, Callable] = {}  # name -> Python function

    def register_tool_function(self, name: str, function: Callable) -> None:
        """Register the actual Python function backing a tool schema."""
        self.tool_functions[name] = function

    # execute(), the three abstract methods and _call_llm() are unchanged.

    async def _call_llm_with_tools(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Call the LLM with tool support, looping until the model returns text.

        Tool-call protocol:
          1. Send prompt + tool schemas.
          2. If response contains tool_calls, execute each tool locally.
          3. Append the assistant message and each tool result back into messages.
          4. Call the model again.
          5. Repeat until the model returns plain text.
        """
        messages: List[Dict] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        # Hard cap on tool-call rounds — protects against infinite loops.
        for _ in range(10):
            response = await acompletion(
                model=self.model,
                messages=messages,
                tools=self.tools or None,
            )
            msg = response.choices[0].message

            # No tool calls -> we're done.
            if not getattr(msg, "tool_calls", None):
                return msg.content

            # Record the assistant turn (must come before tool results).
            messages.append(msg.model_dump())

            # Execute each tool call and append its result.
            for tool_call in msg.tool_calls:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments or "{}")
                print(f"   🔧 Tool call: {name}({args})")

                if name not in self.tool_functions:
                    raise ValueError(f"Tool {name!r} not registered")

                result = self.tool_functions[name](**args)
                print(f"   📊 Tool result: {result}")

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": name,
                    "content": json.dumps(result),
                })

        raise RuntimeError("Tool-call loop exceeded 10 rounds — model is stuck.")
```

**Then thread `tools` through `NewsFilterAgent`.** A subclass can only pass
`tools` to `BaseAgent` if the class in between forwards it. Update
`NewsFilterAgent.__init__` (Evening 12) so it accepts and forwards `tools`:

```python
# src/agents/news_filter_agent.py — constructor only
from typing import Any, Dict, List, Optional


class NewsFilterAgent(BaseAgent):
    def __init__(
        self,
        model: Optional[str] = None,
        tools: Optional[List[Dict]] = None,
        max_concurrent: int = 5,
    ):
        super().__init__(model=model, tools=tools)   # forward to BaseAgent
        self.relevance_threshold = 6
        self.max_concurrent = max_concurrent
```

Without this, `EnhancedFilterAgent`'s `super().__init__(tools=...)` would raise
`TypeError: unexpected keyword argument 'tools'`.

---

### **Step 3: Create Tool-Enhanced Agent (45 min)**

**File:** `src/agents/enhanced_filter_agent.py`

```python
"""News filter agent with tool use."""
from typing import Dict, Optional

from src.agents.news_filter_agent import NewsFilterAgent
from src.tools.calculator import CALCULATOR_SCHEMA, calculator
from src.tools.web_search import WEB_SEARCH_SCHEMA, web_search


class EnhancedFilterAgent(NewsFilterAgent):
    """
    Filter agent that can use tools.

    Extends NewsFilterAgent with calculator and search.
    """

    def __init__(self, model: Optional[str] = None):
        # tools flows NewsFilterAgent -> BaseAgent, so they're sent on every LLM call.
        super().__init__(model=model, tools=[CALCULATOR_SCHEMA, WEB_SEARCH_SCHEMA])

        # Register the actual Python functions backing each tool schema.
        self.register_tool_function("calculator", calculator)
        self.register_tool_function("web_search", web_search)

    async def _judge_relevance(self, article: Dict) -> Dict:
        """
        Judge relevance with tool access.

        LLM can now call calculator or search if needed.
        """
        prompt = f"""You are an AI/ML news analyst with access to tools.

Article:
Title: {article['title']}
Summary: {article['summary']}

Judge if this is AI/ML relevant. You can use:
- calculator: for any math calculations
- web_search: to verify claims or get context

Output JSON:
{{
  "relevant": true/false,
  "relevance_score": 1-10,
  "reasoning": "explanation (mention if you used tools)",
  "key_topics": ["topic1", "topic2"]
}}
"""

        try:
            # Use tool-enabled LLM call
            response = await self._call_llm_with_tools(prompt)
            return self._parse_json(response)   # inherited from NewsFilterAgent

        except Exception as e:
            print(f"      ⚠️  Error: {e}")
            return {
                'relevant': False,
                'relevance_score': 0,
                'reasoning': f'Error: {e}',
                'key_topics': []
            }
```

**Test it:**

```python
# test_enhanced_agent.py
import asyncio
from src.agents.enhanced_filter_agent import EnhancedFilterAgent


async def test_tools():
    """Test agent with tools."""
    agent = EnhancedFilterAgent()
    
    result = await agent.execute(
        input_path="data/articles/all_articles.md",
        output_path="data/context/enhanced_filtered.md"
    )
    
    print(f"\n✅ Enhanced filtering complete!")
    print(f"   Check output for tool usage mentions")


if __name__ == "__main__":
    asyncio.run(test_tools())
```

---

### **Evening 13 Deliverable:**

✅ Calculator tool implemented  
✅ Web search tool (mock) created  
✅ Function calling integrated  
✅ EnhancedFilterAgent with tools  
✅ Tool execution tested  

**Time used:** 2 hours

---

## 🌙 Evening 14: Testing & Integration

**⏰ Time:** 1.5-2 hours  
**Goal:** Comprehensive testing and integration

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:15 PM (45 min) - Write agent tests
├── 8:15-9:00 PM (45 min) - Integration with Milestone 1
└── 9:00-9:20 PM (20 min) - End-to-end test
9:20 PM - Done!
```

---

### **Step 1: Write Agent Tests (45 min)**

**LLM calls are the slowest, flakiest, most expensive thing in a test suite.** So
the default tests fake `_call_llm` — the agent's one seam to the outside world —
and check everything *around* the model: parsing, thresholds, output format,
error handling. One live test, marked `integration`, checks the real model
behaves sensibly.

```python
# tests/test_news_filter_agent.py
"""Tests for NewsFilterAgent — offline by default (the LLM call is faked)."""
import json

import pytest

from src.agents.news_filter_agent import NewsFilterAgent

SAMPLE_INPUT = """
## GPT-4 Released by OpenAI

**URL:** https://example.com/gpt4

OpenAI announces GPT-4 with enhanced capabilities.

---

## New JavaScript Framework

**URL:** https://example.com/js

React alternative for web development.
"""


def fake_judgment(prompt: str) -> str:
    """Stand-in for the model: relevant iff the article's TITLE mentions GPT.

    (Check the title line, not the whole prompt — the prompt's few-shot
    examples mention GPT for every article.)
    """
    relevant = "Title: GPT" in prompt
    return json.dumps({
        "relevant": relevant,
        "relevance_score": 9 if relevant else 2,
        "reasoning": "fake judgement",
        "key_topics": ["LLM"] if relevant else [],
    })


@pytest.fixture
def offline_agent(monkeypatch) -> NewsFilterAgent:
    agent = NewsFilterAgent(model="fake-model")  # BaseAgent only needs a non-empty string

    async def fake_call_llm(prompt, system=None):
        return fake_judgment(prompt)

    monkeypatch.setattr(agent, "_call_llm", fake_call_llm)
    return agent


@pytest.mark.asyncio
async def test_agent_filters_articles(offline_agent, tmp_path):
    """Relevant article kept, irrelevant one dropped, report written."""
    input_file = tmp_path / "input.md"
    output_file = tmp_path / "output.md"
    input_file.write_text(SAMPLE_INPUT)

    result = await offline_agent.execute(str(input_file), str(output_file))

    assert result["success"]
    content = output_file.read_text()
    assert "GPT-4" in content
    assert "JavaScript" not in content
    assert "**Total Output:** 1" in content


@pytest.mark.asyncio
async def test_agent_survives_bad_json(offline_agent, monkeypatch, tmp_path):
    """Garbage from the model must not crash the agent — article is just dropped."""
    async def garbage(prompt, system=None):
        return "I refuse to answer in JSON"

    monkeypatch.setattr(offline_agent, "_call_llm", garbage)
    input_file = tmp_path / "input.md"
    input_file.write_text(SAMPLE_INPUT)

    await offline_agent.execute(str(input_file), str(tmp_path / "out.md"))

    assert "**Total Output:** 0" in (tmp_path / "out.md").read_text()


def test_parse_json_strips_code_fences():
    raw = '```json\n{"relevant": true, "relevance_score": 8, "reasoning": "x"}\n```'
    assert NewsFilterAgent._parse_json(raw)["relevance_score"] == 8


def test_tool_usage():
    """Tools are plain functions — no LLM needed to test them."""
    from src.tools.calculator import calculator
    from src.tools.web_search import web_search

    assert calculator("2 + 2")["result"] == 4
    assert calculator("(1 + 2) ** 3")["result"] == 27
    assert calculator("__import__('os')")["success"] is False   # rejected, not executed

    result = web_search("AI news")
    assert result["success"]
    assert len(result["results"]) > 0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_agent_filters_articles_live(tmp_path):
    """Real model, real key. Run with: pytest -m integration"""
    input_file = tmp_path / "input.md"
    input_file.write_text(SAMPLE_INPUT)
    output_file = tmp_path / "output.md"

    await NewsFilterAgent().execute(str(input_file), str(output_file))

    content = output_file.read_text()
    assert "GPT-4" in content           # any sane model keeps this one
    # The JS article *should* be dropped, but LLM behaviour can vary — don't assert it.
```

```bash
pytest tests/test_news_filter_agent.py -v
# 4 passed, 1 deselected ✅  (no API key needed)
```

---

### **Step 2: Integration (45 min)**

**Create end-to-end pipeline:**

**File:** `src/pipeline.py`

The orchestrator takes its fetchers, storage and transformer through the
constructor (that's M2's Dependency Inversion work). Don't rebuild that wiring
here — reuse `build_orchestrator()` from `src/main.py`, the composition root you
wrote in M2 Evening 9.

```python
"""Complete pipeline: Fetch -> Filter."""
import asyncio
from pathlib import Path

from src.agents.news_filter_agent import NewsFilterAgent
from src.main import build_orchestrator


async def run_pipeline():
    """
    Run complete pipeline.

    1. Fetch articles (Milestone 1 + 2)
    2. Filter with AI agent (Milestone 3)
    """
    print("=" * 60)
    print("  Complete Pipeline: Fetch + Filter")
    print("=" * 60)

    # Step 1: Fetch articles (dependencies injected in build_orchestrator)
    print("\n📰 Step 1: Fetching articles...")
    orchestrator = build_orchestrator()
    articles = await orchestrator.fetch_all()

    fetch_output = Path("data/articles/all_articles.md")
    orchestrator.storage.save(articles, fetch_output.name)
    print(f"✅ Fetched {len(articles)} articles")
    print(f"   Saved to: {fetch_output}")

    # Step 2: Filter with AI
    print("\n🤖 Step 2: Filtering with AI...")
    agent = NewsFilterAgent()
    filter_output = Path("data/context/filtered_articles.md")

    await agent.execute(
        input_path=str(fetch_output),
        output_path=str(filter_output)
    )

    print("✅ Filtering complete")
    print(f"   Filtered articles: {filter_output}")

    print("\n" + "=" * 60)
    print("🎉 Pipeline complete!")
    print(f"   1. Fetched: {fetch_output}")
    print(f"   2. Filtered: {filter_output}")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(run_pipeline())
```

**Test full pipeline:**

```bash
python -m src.pipeline

# Should fetch then filter!
```

---

### **Evening 14 Deliverable:**

✅ Agent tests written  
✅ Tool tests passing  
✅ End-to-end pipeline working  
✅ Integration tested  

**Time used:** 1.5-2 hours

---

## 🌙 Evening 15: Polish & PR

**⏰ Time:** 1 hour  
**Goal:** Clean up and submit PR

### **Quick cleanup and PR creation:**

```bash
# Format + lint
ruff format src/ tests/
ruff check src/ tests/ --fix

# Run all offline tests (no key needed), then the live ones once
pytest tests/ -v
pytest tests/ -v -m integration

# Push (to your fork)
git add .
git commit -m "feat: AI agent with tool use and filtering"
git push -u origin feature/milestone-3-agent
```

On GitHub, in **your fork**: *New pull request*, **base: `feature/milestone-2-solid`**,
compare: `feature/milestone-3-agent`. Open it, add the link to the Cohort Tracker Excel — that is the submission. (Details: [`git-workflow.md`](git-workflow.md).)

**Review is non-blocking:** start Milestone 4 now, branching from `feature/milestone-3-agent` (not `main`). Want feedback sooner? Message your facilitator on Teams.

**PR Description:**

```markdown
# Milestone 3: First Agent with Tools

## Summary

Built AI agent that filters articles via LiteLLM with tool calling support.

## What I Built

✅ **NewsFilterAgent**
- Uses the configured LLM (default: Claude Haiku 4.5 via LiteLLM) to judge article relevance
- Filters for AI/ML content
- Returns relevance scores and reasoning

✅ **Tool Use**
- Calculator tool
- Web search tool (mock)
- Function calling integration

✅ **BaseAgent Architecture**
- Template Method pattern
- Reusable for future agents
- Tool registration system

## Skills Learned

- LiteLLM integration (provider-agnostic LLM access)
- Prompt engineering
- Function calling / tool use
- LLM error handling
- Agent architecture patterns

## Testing

- Agent filtering tested
- Tool execution verified
- End-to-end pipeline working

## Files Created

**Agents:**
- src/agents/base_agent.py
- src/agents/news_filter_agent.py
- src/agents/enhanced_filter_agent.py

**Tools:**
- src/tools/calculator.py
- src/tools/web_search.py

**Pipeline:**
- src/pipeline.py

**Tests:**
- tests/test_news_filter_agent.py

## Checklist

- [x] `NewsFilterAgent` filters articles and writes the report
- [x] LLM calls use `acompletion` (nothing blocks the event loop)
- [x] Articles judged concurrently (bounded by a semaphore)
- [x] Calculator + web_search tools with schemas; `EnhancedFilterAgent` registers them
- [x] Calculator does not use `eval`
- [x] Offline agent tests pass without an API key; live test passes with one
- [x] `src/pipeline.py` reuses `build_orchestrator()` (no re-wiring of M2 DI)
- [x] Ready for Checkpoint 3 review

## Next Steps

Ready for Milestone 4: MCP-Powered Pipeline
```

---

## 🎉 Milestone 3 Complete!

### **What You Accomplished:**

✅ Built first AI agent  
✅ Integrated LiteLLM (provider-agnostic LLM client)  
✅ Engineered effective prompts  
✅ Implemented function calling  
✅ Created reusable agent architecture  
✅ End-to-end pipeline working  

### **Skills Gained (15 skills):**

1. LiteLLM setup and configuration
2. Provider-agnostic LLM API integration
3. Prompt engineering basics
4. Few-shot learning
5. JSON output formatting
6. Function calling / tool use
7. Tool schema design
8. Agent architecture (Template Method)
9. LLM error handling
10. Async agent execution
11. Context loading/saving
12. Agent testing strategies
13. Tool registration systems
14. Integration patterns
15. Pipeline orchestration

---

## 📝 Checkpoint 3: PR Review

**Your PR will be reviewed for:**

✅ **Agent Architecture**
- `BaseAgent` Template Method (load → process → save) with abstract steps
- `NewsFilterAgent` reads the M1 markdown, judges, writes the filtered report

✅ **Async Discipline (M1 lesson kept)**
- LLM calls awaited (`acompletion`), not blocking `completion()`
- Articles judged concurrently with a bounded semaphore

✅ **Tool Use**
- Tool schemas in OpenAI/LiteLLM format
- Tool-call loop executes registered functions and feeds results back
- `EnhancedFilterAgent` actually sends tools (constructor threads `tools` to `BaseAgent`)
- Calculator is safe (AST whitelist, no `eval`)

✅ **Robustness**
- Bad/unparseable model output is handled, not crashed on
- JSON extraction tolerates code fences

✅ **Testing**
- Offline tests fake `_call_llm` and pass without a key
- Live test marked `integration`
- Tool functions unit-tested

✅ **Integration**
- `src/pipeline.py` reuses M2's `build_orchestrator()`; M2 DI not undone

**Grading:** automatic, against the Checkpoint 3 rubric, before your next check-in meeting; feedback arrives as a comment on your PR from your facilitator (it doesn't block you — keep going)

**See:** [Checkpoint 3 Rubric](../rubrics/checkpoint-3-rubric.md)

---

## ➡️ Next Steps

**As soon as your PR is submitted** (don't wait for the review):

Proceed to [Milestone 4: MCP-Powered Pipeline](milestone-4-mcp-pipeline.md).
Its Step 0 creates the M4 branch **from `feature/milestone-3-agent`**.

You'll build MCP servers and create a multi-agent pipeline!

**Time:** 5-7 evenings (10-14 hours)

---

**Questions?** Ask in the Orientation Teams event channel

**Milestone 3 Complete** ✅  
**Time Spent:** 8-10 hours over 4-5 evenings  
**Next:** Milestone 4 (Week 4)
