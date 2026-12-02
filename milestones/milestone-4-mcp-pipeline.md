# Milestone 4: MCP-Powered Multi-Agent Pipeline

**⏰ Time Commitment:** 5-7 evenings (10-14 hours)  
**When:** Week 4, Days 16-22  
**Prerequisites:** Milestone 3 submitted (PR open — the review does not need to be done)  
**Checkpoint:** ✓ Checkpoint 4 (after completion)  
**Last updated:** 2026-11-13  
**Next Milestone:** [Milestone 5: Evaluation & Documentation](milestone-5-evaluation.md)

---

> ✋ **Write this code yourself, by hand.** No AI coding agents or assistants
> (Copilot, Claude Code, Cursor and similar) for milestone code. A milestone
> with agent traces fails and is redone. See the
> [README rule](../../README.md#write-your-own-code-no-agentic-coding).

---

## 🎯 Learning Objectives

By the end of this week, you will:
- Understand Model Context Protocol (MCP)
- Build a production MCP server (Database server)
- Create a reusable agent skill (SearchSkill)
- Build 3-agent pipeline (Filter → Summarize → Write)
- Integrate agents with MCP tools
- Understand multi-agent orchestration
- Build complete tool-enhanced AI system

**This is the biggest milestone - everything comes together!** 🚀

---

## 📚 Week 4 Overview

```
Week 4: MCP & Multi-Agent Pipeline
├── Evening 16 (Mon): MCP Protocol Basics
├── Evening 17 (Tue): Database MCP Server (Part 1)
├── Evening 18 (Wed): Database MCP Server (Part 2)
├── Evening 19 (Thu): SearchSkill + MCP Client
├── Evening 20 (Fri): SummarizerAgent + WriterAgent
├── Evening 21 (Mon): Complete Pipeline Integration
└── Evening 22 (Tue): Testing + PR

Total: 10-14 hours over 5-7 evenings
```

---

## 📖 Required Reading (Before Evening 16)

**Read these first (1 hour total):**

1. **MCP Specification Overview (20 min)**
   - https://spec.modelcontextprotocol.io/
   - Read: Introduction, Core Concepts

2. **MCP Python SDK (20 min)**
   - https://github.com/modelcontextprotocol/python-sdk
   - Read: README and basic example

3. **Tool Design Principles (20 min)**
   - Think about: What makes a good tool?
   - Single purpose, clear inputs/outputs, error handling

**Done reading?** Create your branch, then start Evening 16! 🚀

---

## 🌿 Step 0: Create Your Milestone 4 Branch (2 min)

Branch **from your Milestone 3 branch** (see [`git-workflow.md`](git-workflow.md)):

```bash
git switch feature/milestone-3-agent
git switch -c feature/milestone-4-mcp-pipeline
```

> ### ⚠️ MCP servers must never `print()` to stdout
>
> A stdio MCP server talks JSON-RPC **over its stdout**. Any stray `print("ready")`
> lands in that stream, the client tries to parse it as JSON, and the session dies
> with a confusing error. Every log line in a server (and in anything a server
> imports, like `DatabaseManager`) goes to **stderr**:
>
> ```python
> import sys
> print("🗄️  server starting", file=sys.stderr)
> ```
>
> The templates below already do this. Run everything from the **repo root** —
> the servers are started with `python -m src.mcp_servers.<name>`.

---

## 🌙 Evening 16: MCP Protocol Basics

**⏰ Time:** 2 hours  
**Goal:** Understand MCP and build hello world server

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Check MCP SDK + understand the protocol
├── 8:00-8:45 PM (45 min) - Build hello world MCP server
└── 8:45-9:30 PM (45 min) - Test with MCP client
9:30 PM - Done!
```

---

### **Step 1: Check the MCP SDK (2 min)**

`mcp` (the protocol SDK) and `aiosqlite` (async SQLite, used in Evening 17) were
installed from `requirements.txt` in Milestone 0. Confirm:

```bash
python -c "import mcp, aiosqlite; print('✅ MCP + aiosqlite ready')"
```

If that fails, run `pip install -r requirements.txt` inside your venv.

---

### **Step 2: Understand MCP Basics (15 min)**

**Key Concepts:**

```python
# MCP Server provides TOOLS to clients
# Tools are functions that clients can call

# Server = Tool Provider
# Client = Tool Consumer (your agents!)

# Communication via:
# - stdio (standard input/output) - easiest for local
# - HTTP - for remote servers
# - WebSocket - for persistent connections
```

**MCP Flow:**

```
1. Client connects to Server
2. Client asks: "What tools do you have?"
3. Server responds: "I have tool X, Y, Z"
4. Client: "Call tool X with these arguments"
5. Server: "Here's the result"
```

---

### **Step 3: Build Hello World MCP Server (45 min)**

**File:** `src/mcp_servers/hello_server.py`

> **This one is a warm-up.** `hello_server.py` exists so you can see the MCP
> handshake end to end before the real thing. Nothing later in the course
> imports it; the server the pipeline actually uses is `database_server.py`
> (Evening 18). Keep it in the repo as a reference, but don't build on it.

```python
"""Hello World MCP server."""
import asyncio
import sys

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent


# Create server
server = Server("hello-world")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    List available tools.
    
    This is called when client asks "what tools do you have?"
    """
    return [
        Tool(
            name="greet",
            description="Greet someone by name",
            # NOTE: the SDK's Tool model uses camelCase here — `inputSchema`,
            # not `input_schema`. The snake_case spelling fails validation.
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Name of person to greet"
                    }
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="add",
            description="Add two numbers",
            inputSchema={
                "type": "object",
                "properties": {
                    "a": {"type": "number", "description": "First number"},
                    "b": {"type": "number", "description": "Second number"}
                },
                "required": ["a", "b"]
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Execute a tool.
    
    This is called when client says "call tool X".
    """
    if name == "greet":
        person_name = arguments["name"]
        greeting = f"Hello, {person_name}! 👋"
        return [TextContent(type="text", text=greeting)]
    
    elif name == "add":
        a = arguments["a"]
        b = arguments["b"]
        result = a + b
        return [TextContent(type="text", text=f"{a} + {b} = {result}")]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run the server."""
    # stdout is the protocol channel — log to stderr only
    print("👋 hello-world server starting (stdio)", file=sys.stderr)

    # Run with stdio transport (for local use)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
```

**Test your server:**

```bash
# Run server (it will wait for input)
python -m src.mcp_servers.hello_server

# In another terminal, you can test with MCP inspector
# (We'll build a proper client next)
```

---

### **Step 4: Build Simple MCP Client (45 min)**

**File:** `src/mcp_servers/simple_client.py`

```python
"""Simple MCP client for testing."""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_hello_server():
    """Test hello world MCP server."""
    print("🔌 Connecting to hello-world server...")
    
    # Server parameters
    server_params = StdioServerParameters(
        command=sys.executable,   # the SAME interpreter (your venv), never a bare "python"
        args=["-m", "src.mcp_servers.hello_server"]
    )
    
    # Connect to server
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()
            
            # List available tools
            tools = await session.list_tools()
            print("\n📋 Available tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # Call greet tool
            print("\n🔧 Calling 'greet' tool...")
            result = await session.call_tool("greet", {"name": "Alice"})
            print(f"   Result: {result.content[0].text}")
            
            # Call add tool
            print("\n🔧 Calling 'add' tool...")
            result = await session.call_tool("add", {"a": 5, "b": 3})
            print(f"   Result: {result.content[0].text}")
            
            print("\n✅ MCP communication working!")


if __name__ == "__main__":
    asyncio.run(test_hello_server())
```

**Test it:**

```bash
python -m src.mcp_servers.simple_client

# Should connect to server and call tools!
```

---

### **Evening 16 Deliverable:**

✅ MCP SDK installed  
✅ Hello world server working  
✅ MCP client connecting  
✅ Tool calling functional  
✅ Understanding of MCP protocol  

**Time used:** 2 hours

---

## 🌙 Evening 17-18: Database MCP Server

**⏰ Time:** 3-4 hours (split over 2 evenings)  
**Goal:** Build production MCP server for database access

### **Evening 17 Timeline (2 hours):**

```
7:30 PM - Start
├── 7:30-8:15 PM (45 min) - Create SQLite database
├── 8:15-9:00 PM (45 min) - Implement query_articles tool
└── 9:00-9:30 PM (30 min) - Test queries
9:30 PM - Done!
```

---

### **Step 1: Create SQLite Database (45 min)**

**File:** `src/storage/db_manager.py`

```python
"""SQLite database manager for articles."""
import os
import sqlite3
import sys
import aiosqlite
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

DEFAULT_DB_PATH = "data/news_agent.db"


class DatabaseManager:
    """Manages SQLite database for articles."""

    def __init__(self, db_path: Optional[str] = None):
        # Explicit arg > NEWS_DB_PATH env var > default. The env var lets tests
        # (and the MCP server subprocess) point at a throwaway database.
        self.db_path = db_path or os.getenv("NEWS_DB_PATH", DEFAULT_DB_PATH)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    async def initialize(self):
        """Create tables if they don't exist."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    url TEXT UNIQUE NOT NULL,
                    source TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    summary TEXT,
                    score INTEGER DEFAULT 0,
                    relevance_score INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_source ON articles(source)
            """)
            
            await db.execute("""
                CREATE INDEX IF NOT EXISTS idx_published ON articles(published_at)
            """)
            
            await db.commit()
        
        # stderr, not stdout: this class also runs inside the MCP server,
        # whose stdout is the JSON-RPC channel.
        print(f"✅ Database initialized: {self.db_path}", file=sys.stderr)
    
    async def insert_article(self, article: Dict):
        """Insert article into database."""
        async with aiosqlite.connect(self.db_path) as db:
            try:
                await db.execute("""
                    INSERT INTO articles 
                    (title, url, source, published_at, summary, score, relevance_score)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    article['title'],
                    article['url'],
                    article['source'],
                    article['published_at'],
                    article.get('summary', ''),
                    article.get('score', 0),
                    article.get('relevance_score', 0)
                ))
                await db.commit()
            except sqlite3.IntegrityError:
                # URL already exists, skip
                pass
    
    async def query_articles(
        self,
        source: str = None,
        limit: int = 50
    ) -> List[Dict]:
        """Query articles from database."""
        query = "SELECT * FROM articles"
        params = []
        
        if source:
            query += " WHERE source = ?"
            params.append(source)
        
        query += " ORDER BY published_at DESC LIMIT ?"
        params.append(limit)
        
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = sqlite3.Row
            async with db.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]


# Test it
async def test_db():
    """Test database."""
    db = DatabaseManager()
    await db.initialize()
    
    # Insert test article
    await db.insert_article({
        'title': 'Test Article',
        'url': 'https://test.com/article1',
        'source': 'test',
        'published_at': datetime.now().isoformat(),
        'summary': 'Test summary'
    })
    
    # Query
    articles = await db.query_articles(limit=10)
    print(f"✅ Found {len(articles)} articles")
    for article in articles:
        print(f"  - {article['title']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_db())
```

**Test database:**

```bash
python -m src.storage.db_manager

# Creates database and tests queries
```

---

### **Step 2: Implement Database MCP Server (45 min)**

**File:** `src/mcp_servers/database_server.py`

```python
"""Database MCP server - provides tools to query article database."""
import asyncio
import sys

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from src.storage.db_manager import DatabaseManager
import json


# Create server
server = Server("database-server")

# Database manager
db_manager = None


async def init_db():
    """Initialize database."""
    global db_manager
    db_manager = DatabaseManager()
    await db_manager.initialize()


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List database tools."""
    return [
        Tool(
            name="query_articles",
            description="Query articles from database with optional filters",
            inputSchema={
                "type": "object",
                "properties": {
                    "source": {
                        "type": "string",
                        "description": "Filter by source (optional, e.g., 'hackernews', 'rss')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of articles to return",
                        "default": 50
                    }
                }
            }
        ),
        Tool(
            name="search_articles",
            description="Search articles by keyword in title or summary",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query (searches in title and summary)"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum results",
                        "default": 20
                    }
                },
                "required": ["query"]
            }
        ),
        Tool(
            name="get_sources",
            description="Get list of all available sources in database",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Execute database tool."""
    if not db_manager:
        await init_db()
    
    if name == "query_articles":
        articles = await db_manager.query_articles(
            source=arguments.get("source"),
            limit=arguments.get("limit", 50)
        )
        
        result = {
            "total": len(articles),
            "articles": articles[:10]  # Return first 10 full, rest just count
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "search_articles":
        # Simple search implementation
        query = arguments["query"].lower()
        limit = arguments.get("limit", 20)
        
        # Get all articles and filter
        all_articles = await db_manager.query_articles(limit=1000)
        
        matches = [
            article for article in all_articles
            if query in article['title'].lower() or 
               query in article.get('summary', '').lower()
        ]
        
        result = {
            "total": len(matches),
            "query": query,
            "articles": matches[:limit]
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "get_sources":
        # Get unique sources
        articles = await db_manager.query_articles(limit=1000)
        sources = list(set(a['source'] for a in articles))
        
        result = {
            "sources": sources,
            "total": len(sources)
        }
        
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    else:
        raise ValueError(f"Unknown tool: {name}")


async def main():
    """Run database MCP server."""
    await init_db()
    # stderr only — stdout belongs to the protocol
    print("🗄️  Database MCP Server starting...", file=sys.stderr)
    print("   Tools: query_articles, search_articles, get_sources", file=sys.stderr)
    
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())
```

---

### **Step 3: Test Database Server (30 min)**

**File:** `test_db_server.py`

```python
"""Test database MCP server."""
import asyncio
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test_database_server():
    """Test database MCP server."""
    print("🔌 Connecting to database server...")
    
    server_params = StdioServerParameters(
        command=sys.executable,   # the SAME interpreter (your venv), never a bare "python"
        args=["-m", "src.mcp_servers.database_server"]
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            # List tools
            tools = await session.list_tools()
            print("\n📋 Database tools:")
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description}")
            
            # Get sources
            print("\n🔧 Getting sources...")
            result = await session.call_tool("get_sources", {})
            print(f"   {result.content[0].text[:200]}")
            
            # Query articles
            print("\n🔧 Querying articles...")
            result = await session.call_tool("query_articles", {"limit": 5})
            print(f"   {result.content[0].text[:300]}")
            
            # Search
            print("\n🔧 Searching for 'AI'...")
            result = await session.call_tool("search_articles", {
                "query": "AI",
                "limit": 3
            })
            print(f"   {result.content[0].text[:300]}")
            
            print("\n✅ Database MCP server working!")


if __name__ == "__main__":
    asyncio.run(test_database_server())
```

**But first, populate database with your articles:**

```python
# populate_db.py
import asyncio
from src.storage.db_manager import DatabaseManager
from pathlib import Path
import re
from datetime import datetime


async def populate_from_markdown():
    """Populate database from markdown files."""
    db = DatabaseManager()
    await db.initialize()
    
    # Read articles from markdown
    articles_dir = Path("data/articles")
    
    for md_file in articles_dir.glob("*.md"):
        print(f"Reading {md_file.name}...")
        content = md_file.read_text()
        
        # Simple parsing
        sections = content.split('---')
        
        for section in sections:
            if '##' not in section:
                continue
            
            # Extract title
            title_match = re.search(r'## (.+)', section)
            if not title_match:
                continue
            title = title_match.group(1).strip()
            
            # Extract URL
            url_match = re.search(r'\*\*URL:\*\* (.+)', section)
            if not url_match:
                continue
            url = url_match.group(1).strip()
            
            # Extract source
            source_match = re.search(r'\*\*Source:\*\* (.+)', section)
            source = source_match.group(1).strip() if source_match else 'unknown'
            
            # Extract summary
            lines = [l for l in section.split('\n') if l.strip() and not l.startswith('**')]
            summary = lines[-1] if lines else ""
            
            # Insert
            await db.insert_article({
                'title': title,
                'url': url,
                'source': source,
                'published_at': datetime.now().isoformat(),
                'summary': summary
            })
    
    # Check count
    articles = await db.query_articles(limit=1000)
    print(f"\n✅ Database populated with {len(articles)} articles")


if __name__ == "__main__":
    asyncio.run(populate_from_markdown())
```

**Run it:**

```bash
# First, populate database
python populate_db.py

# Then test server
python test_db_server.py

# Should work! ✅
```

---

### **Evening 17 Deliverable:**

✅ SQLite database created  
✅ Database MCP server implemented  
✅ 3 tools working (query, search, get_sources)  
✅ Database populated with articles  
✅ Server tested  

**Time used:** 2 hours

---

### **Evening 18 Timeline (1.5-2 hours):**

```
7:30 PM - Start
├── 7:30-8:15 PM (45 min) - Create SearchSkill
├── 8:15-9:00 PM (45 min) - Build MCP client wrapper
└── 9:00-9:30 PM (30 min) - Test skill with MCP
9:30 PM - Done!
```

---

### **Step 4: Create SearchSkill (45 min)**

**File:** `src/skills/search_skill.py`

```python
"""Reusable search skill using MCP."""
import sys
from typing import Any, Dict
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
import json


class SearchSkill:
    """
    Reusable skill for searching articles.
    
    Uses MCP database server to search.
    Demonstrates skill pattern: higher-level abstraction over tools.
    """
    
    def __init__(self):
        self.server_params = StdioServerParameters(
            command=sys.executable,   # the SAME interpreter (your venv), never a bare "python"
            args=["-m", "src.mcp_servers.database_server"]
        )
    
    async def search(
        self,
        query: str,
        limit: int = 10
    ) -> Dict[str, Any]:
        """
        Search for articles.
        
        Args:
            query: Search query
            limit: Max results
            
        Returns:
            Dict with results and metadata
        """
        print(f"🔍 SearchSkill: Searching for '{query}'...")
        
        try:
            # Connect to MCP server
            async with stdio_client(self.server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    
                    # Call search tool
                    result = await session.call_tool(
                        "search_articles",
                        {"query": query, "limit": limit}
                    )
                    
                    # Parse result
                    data = json.loads(result.content[0].text)
                    
                    print(f"   Found {data['total']} matches")
                    
                    return {
                        'success': True,
                        'query': query,
                        'total': data['total'],
                        'articles': data['articles']
                    }
        
        except Exception as e:
            print(f"   ❌ Search failed: {e}")
            return {
                'success': False,
                'query': query,
                'error': str(e),
                'articles': []
            }


# Test it
async def test_search_skill():
    """Test search skill."""
    skill = SearchSkill()
    
    result = await skill.search("machine learning", limit=5)
    
    print("\n✅ SearchSkill tested")
    print(f"   Success: {result['success']}")
    print(f"   Total: {result['total']}")
    print(f"   Articles: {len(result['articles'])}")
    
    if result['articles']:
        print("\n   First result:")
        print(f"   - {result['articles'][0]['title']}")


if __name__ == "__main__":
    asyncio.run(test_search_skill())
```

**Test it:**

```bash
python -m src.skills.search_skill

# Should search database!
```

---

### **Evening 18 Deliverable:**

✅ SearchSkill implemented  
✅ MCP client integration  
✅ Skill pattern demonstrated  
✅ Tested and working  

**Time used:** 1.5-2 hours

---

## 🌙 Evening 19-20: Multi-Agent Pipeline

**⏰ Time:** 3-4 hours (split over 2 evenings)  
**Goal:** Build SummarizerAgent and WriterAgent

### **Evening 19: SummarizerAgent (2 hours)**

**File:** `src/agents/summarizer_agent.py`

This is where an agent **uses MCP**: before summarizing a topic, the agent asks
the database server (through `SearchSkill`) for related articles and feeds their
titles to the model as context. `SearchSkill` starts the server as a subprocess
(`python -m src.mcp_servers.database_server`), so run the agent from the repo root.

```python
"""Agent that summarizes filtered articles."""
import re
from pathlib import Path
from typing import Any, Dict, List

from src.agents.base_agent import BaseAgent
from src.skills.search_skill import SearchSkill


class SummarizerAgent(BaseAgent):
    """
    Summarizes filtered articles into daily digest.

    Uses SearchSkill (MCP database server) to pull related context per topic.
    """

    def __init__(self, model: str | None = None, search_skill: SearchSkill | None = None):
        super().__init__(model=model)
        # Injected so tests can swap in a fake (DIP, from M2)
        self.search_skill = search_skill or SearchSkill()

    async def _load_context(self, input_path: str) -> Dict[str, Any]:
        """Load filtered articles."""
        print(f"📖 Loading filtered articles from {input_path}")

        content = Path(input_path).read_text()

        # Parse articles
        articles = self._parse_markdown(content)

        print(f"   Found {len(articles)} filtered articles")
        return {"articles": articles}

    def _parse_markdown(self, content: str) -> List[Dict]:
        """Parse markdown to extract articles."""
        articles = []
        sections = content.split('---')

        for section in sections:
            if '##' not in section:
                continue

            title_match = re.search(r'## (.+)', section)
            if not title_match:
                continue

            title = title_match.group(1).strip()

            # Extract relevance score
            score_match = re.search(r'\*\*Relevance Score:\*\* (\d+)', section)
            relevance = int(score_match.group(1)) if score_match else 0

            # Extract reasoning
            reason_match = re.search(r'\*\*Reasoning:\*\* (.+)', section)
            reasoning = reason_match.group(1).strip() if reason_match else ""

            # Extract topics
            topics_match = re.search(r'\*\*Key Topics:\*\* (.+)', section)
            topics = topics_match.group(1).strip() if topics_match else ""

            articles.append({
                'title': title,
                'relevance': relevance,
                'reasoning': reasoning,
                'topics': topics
            })

        return articles

    async def _process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize articles."""
        articles = context['articles']

        print(f"📝 Summarizing {len(articles)} articles...")

        # Group by topic
        topics: Dict[str, List[Dict]] = {}
        for article in articles:
            topic = article['topics'].split(',')[0] if article['topics'] else 'Other'
            topic = topic.strip()

            if topic not in topics:
                topics[topic] = []
            topics[topic].append(article)

        # Generate summary for each topic
        summaries = {}
        for topic, topic_articles in topics.items():
            print(f"   Summarizing {topic}: {len(topic_articles)} articles")
            summary = await self._summarize_topic(topic, topic_articles)
            summaries[topic] = summary

        return {
            'topics': topics,
            'summaries': summaries,
            'total_articles': len(articles)
        }

    async def _summarize_topic(self, topic: str, articles: List[Dict]) -> str:
        """Generate summary for a topic, with related context from the MCP database."""
        articles_text = "\n".join([
            f"- {a['title']}: {a['reasoning']}"
            for a in articles
        ])

        # Ask the database (via MCP) what else we already know about this topic.
        related = await self.search_skill.search(topic, limit=3)
        context = ""
        if related['success'] and related['articles']:
            titles = "\n".join(f"- {a['title']}" for a in related['articles'])
            context = f"\n\nRelated articles already in the database:\n{titles}"

        prompt = f"""Summarize these {topic} articles into 2-3 sentences for a daily digest:

{articles_text}{context}

Focus on main themes and key developments. Be concise and informative."""

        summary = await self._call_llm(prompt)
        return summary.strip()

    async def _save_result(self, result: Dict[str, Any], output_path: str):
        """Save summary."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_path, 'w') as f:
            f.write("# AI/ML Daily Digest - Summary\n\n")
            f.write(f"**Total Articles:** {result['total_articles']}\n\n")

            for topic, summary in result['summaries'].items():
                articles_count = len(result['topics'][topic])
                f.write(f"## {topic} ({articles_count} articles)\n\n")
                f.write(f"{summary}\n\n")
                f.write("---\n\n")

        print(f"💾 Saved summary to {output_path}")
```

**Test it:**

```python
# test_summarizer.py
import asyncio
from src.agents.summarizer_agent import SummarizerAgent


async def test():
    agent = SummarizerAgent()
    await agent.execute(
        input_path="data/context/filtered_articles.md",
        output_path="data/context/summary.md"
    )


asyncio.run(test())
```

---

### **Evening 20: WriterAgent (2 hours)**

**File:** `src/agents/writer_agent.py`

```python
"""Agent that writes newsletter from summary."""
from typing import Dict, Any
from pathlib import Path
from src.agents.base_agent import BaseAgent
from datetime import datetime


class WriterAgent(BaseAgent):
    """
    Writes newsletter from summary.
    
    Final step in pipeline.
    """
    
    async def _load_context(self, input_path: str) -> Dict[str, Any]:
        """Load summary."""
        print(f"📖 Loading summary from {input_path}")
        content = Path(input_path).read_text()
        return {"summary": content}
    
    async def _process(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Write newsletter."""
        summary = context['summary']
        
        print("✍️  Writing newsletter...")
        
        prompt = f"""You are writing a daily AI/ML newsletter.

Here's the summary of today's articles:

{summary}

Write an engaging newsletter with:
1. Catchy introduction (2-3 sentences)
2. Main content organized by topic (keep the summaries, add context)
3. Brief conclusion

Use a professional but friendly tone. Include emoji sparingly."""

        newsletter = await self._call_llm(prompt)
        
        return {
            'newsletter': newsletter,
            'date': datetime.now().strftime('%Y-%m-%d')
        }
    
    async def _save_result(self, result: Dict[str, Any], output_path: str):
        """Save newsletter."""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(f"# AI/ML Daily Newsletter - {result['date']}\n\n")
            f.write(result['newsletter'])
            f.write("\n\n---\n\n")
            f.write("*Generated by AI Agent Pipeline*\n")
        
        print(f"💾 Newsletter saved to {output_path}")
```

---

## 🌙 Evening 21: Complete Pipeline Integration

**⏰ Time:** 2 hours  
**Goal:** Connect all agents into complete pipeline

**File:** `src/complete_pipeline.py`

Two things to notice. The fetch stage reuses `build_orchestrator()` from M2 (the
orchestrator takes its fetchers, storage and transformer through its constructor —
don't rebuild that wiring here). And every stage is wrapped so a failure is
**logged and handled**: the database is optional (the markdown hand-off still
works without it), while each agent stage needs the previous stage's file, so a
failure there stops the run with a clear message instead of a traceback from the
next stage.

```python
"""Complete multi-agent pipeline with MCP."""
import asyncio
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from src.agents.news_filter_agent import NewsFilterAgent
from src.agents.summarizer_agent import SummarizerAgent
from src.agents.writer_agent import WriterAgent
from src.main import build_orchestrator
from src.storage.db_manager import DatabaseManager

load_dotenv()
# LOG_LEVEL comes from .env (INFO by default; set DEBUG to see everything)
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("pipeline")


class StageFailed(Exception):
    """A stage failed and nothing downstream can run without its output."""


async def run_complete_pipeline():
    """
    Run complete pipeline:
    1. Fetch articles (Milestone 1 + 2)
    2. Save to database            (optional — pipeline continues without it)
    3. Filter with AI (Milestone 3)
    4. Summarize (Milestone 4, uses MCP SearchSkill)
    5. Write newsletter (Milestone 4)
    """
    print("=" * 70)
    print("  Complete AI Agent Pipeline with MCP")
    print("=" * 70)

    # Step 1: Fetch — required. Dependencies are wired in build_orchestrator().
    print("\n📰 Step 1: Fetching articles from sources...")
    orchestrator = build_orchestrator()
    articles = await orchestrator.fetch_all()
    if not articles:
        raise StageFailed("no articles fetched from any source")
    fetch_output = orchestrator.storage.save(articles, "all_articles.md")
    print(f"✅ Fetched {len(articles)} articles → {fetch_output}")

    # Step 2: Database — optional. The markdown file is the real hand-off
    # between stages, so if SQLite misbehaves we log it and carry on.
    print("\n💾 Step 2: Saving to database...")
    db_count = 0
    try:
        db = DatabaseManager()
        await db.initialize()
        for article in articles:
            await db.insert_article({
                'title': article.title,
                'url': article.url,
                'source': article.source,
                'published_at': article.published_at.isoformat(),
                'summary': article.summary,
                'score': getattr(article, 'score', 0)
            })
        db_count = len(await db.query_articles(limit=1000))
        print(f"✅ Database has {db_count} articles")
    except Exception as e:
        logger.warning("Database stage failed (%s) — continuing; SearchSkill will find nothing", e)

    # Steps 3-5: each agent needs the previous agent's file, so a failure here
    # stops the run with a clear message rather than a traceback two stages later.
    filter_output = Path("data/context/filtered_articles.md")
    summary_output = Path("data/context/summary.md")
    newsletter_output = Path("data/output/newsletter.md")

    stages = [
        ("Filtering with AI agent", NewsFilterAgent(), fetch_output, filter_output),
        ("Summarizing (with MCP search)", SummarizerAgent(), filter_output, summary_output),
        ("Writing newsletter", WriterAgent(), summary_output, newsletter_output),
    ]
    for number, (name, agent, input_path, output_path) in enumerate(stages, start=3):
        print(f"\n🤖 Step {number}: {name}...")
        try:
            await agent.execute(input_path=str(input_path), output_path=str(output_path))
        except Exception as e:
            logger.error("%s failed: %s", name, e)
            raise StageFailed(f"{name} failed; later stages need {output_path}") from e
        print(f"✅ {name} → {output_path}")

    print("\n" + "=" * 70)
    print("🎉 Complete Pipeline Success!")
    print("=" * 70)
    print("\n📊 Pipeline Summary:")
    print(f"   1. Fetched: {len(articles)} articles")
    print(f"   2. Database: {db_count} total articles")
    print(f"   3. Filtered: {filter_output}")
    print(f"   4. Summarized: {summary_output}")
    print(f"   5. Newsletter: {newsletter_output}")
    print("\n📖 Read your newsletter:")
    print(f"   cat {newsletter_output}")
    print("=" * 70)


if __name__ == "__main__":
    try:
        asyncio.run(run_complete_pipeline())
    except StageFailed as e:
        print(f"\n❌ Pipeline stopped: {e}")
        raise SystemExit(1)
```

**Run it:**

```bash
python -m src.complete_pipeline

# Complete pipeline! 🎉
```

---

## 🌙 Evening 22: Testing + PR

**⏰ Time:** 1-2 hours  
**Goal:** Test and submit PR

### **Step 1: Write Tests (45 min)**

Everything in this milestone runs **locally** — SQLite, the MCP server
subprocess, the stdio client — so these tests need no network and no API key.
The only thing faked is the LLM call, exactly as in M3.

```python
# tests/test_database.py
"""Offline tests for DatabaseManager (SQLite in a temp dir)."""
import pytest

from src.storage.db_manager import DatabaseManager

ARTICLE = {
    "title": "Transformers explained",
    "url": "https://example.com/transformers",
    "source": "hackernews",
    "published_at": "2026-01-01T00:00:00",
    "summary": "attention is all you need",
    "score": 42,
}


@pytest.mark.asyncio
async def test_insert_and_query(tmp_path):
    db = DatabaseManager(str(tmp_path / "test.db"))
    await db.initialize()

    await db.insert_article(ARTICLE)
    await db.insert_article(ARTICLE)  # same URL -> silently ignored (UNIQUE)
    await db.insert_article({**ARTICLE, "url": "https://example.com/other", "source": "rss"})

    assert len(await db.query_articles()) == 2

    hn = await db.query_articles(source="hackernews")
    assert len(hn) == 1
    assert hn[0]["title"] == "Transformers explained"
    assert hn[0]["score"] == 42


@pytest.mark.asyncio
async def test_env_var_sets_default_path(tmp_path, monkeypatch):
    monkeypatch.setenv("NEWS_DB_PATH", str(tmp_path / "env.db"))
    db = DatabaseManager()
    await db.initialize()
    assert (tmp_path / "env.db").exists()
```

```python
# tests/test_mcp_database_server.py
"""Round trip: real stdio client -> real database server subprocess.

Local only (no network, no LLM), so it is NOT marked integration.
Run pytest from the repo root — the server starts with `python -m src...`.
"""
import json
import os
import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from src.storage.db_manager import DatabaseManager


@pytest.mark.asyncio
async def test_search_round_trip(tmp_path):
    # Seed a throwaway database
    db_path = tmp_path / "test.db"
    db = DatabaseManager(str(db_path))
    await db.initialize()
    await db.insert_article({
        "title": "Transformers explained",
        "url": "https://example.com/t",
        "source": "test",
        "published_at": "2026-01-01T00:00:00",
        "summary": "attention",
    })

    # Point the server subprocess at it via NEWS_DB_PATH.
    # sys.executable = this venv's python; the subprocess env is explicit
    # because stdio_client does NOT pass your whole environment through.
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "src.mcp_servers.database_server"],
        env={"PATH": os.environ.get("PATH", ""), "NEWS_DB_PATH": str(db_path)},
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = {t.name for t in (await session.list_tools()).tools}
            assert {"query_articles", "search_articles", "get_sources"} <= tools

            result = await session.call_tool("search_articles", {"query": "transformers"})
            data = json.loads(result.content[0].text)
            assert data["total"] == 1
            assert data["articles"][0]["title"] == "Transformers explained"

            sources = json.loads((await session.call_tool("get_sources", {})).content[0].text)
            assert sources["sources"] == ["test"]
```

```python
# tests/test_summarizer_agent.py
"""Offline tests for SummarizerAgent (LLM and SearchSkill are faked)."""
import pytest

from src.agents.summarizer_agent import SummarizerAgent

FILTERED_INPUT = """# Filtered AI/ML Articles

**Total Input:** 2
**Total Output:** 1

---

## GPT-4 Released by OpenAI

**URL:** https://example.com/gpt4
**Relevance Score:** 9/10
**Reasoning:** Major LLM release
**Key Topics:** LLM, GPT

OpenAI announces GPT-4.

---
"""


class FakeSearchSkill:
    """Records the queries it gets and returns one canned related article."""

    def __init__(self):
        self.queries = []

    async def search(self, query, limit=10):
        self.queries.append(query)
        return {"success": True, "query": query, "total": 1,
                "articles": [{"title": "Earlier GPT coverage"}]}


@pytest.fixture
def offline_agent(monkeypatch):
    skill = FakeSearchSkill()
    agent = SummarizerAgent(model="fake-model", search_skill=skill)
    prompts = []

    async def fake_call_llm(prompt, system=None):
        prompts.append(prompt)
        return "A tidy two-sentence summary."

    monkeypatch.setattr(agent, "_call_llm", fake_call_llm)
    agent._test_prompts = prompts  # so the test can inspect what the model saw
    return agent


@pytest.mark.asyncio
async def test_summarizer_uses_mcp_search_and_writes_file(offline_agent, tmp_path):
    input_file = tmp_path / "filtered.md"
    output_file = tmp_path / "summary.md"
    input_file.write_text(FILTERED_INPUT)

    await offline_agent.execute(str(input_file), str(output_file))

    # SearchSkill was asked about the article's first topic
    assert offline_agent.search_skill.queries == ["LLM"]
    # ...and its result reached the model as context
    assert "Earlier GPT coverage" in offline_agent._test_prompts[0]

    content = output_file.read_text()
    assert "## LLM (1 articles)" in content
    assert "A tidy two-sentence summary." in content
```

```bash
pytest tests/ -v
# All offline tests pass — no key, no network ✅
```

### **Step 2: Clean Up and Push (30 min)**

```bash
# Format + lint
ruff format src/ tests/
ruff check src/ tests/ --fix

# Full run once, with a real key
python -m src.complete_pipeline

# Push (to your fork)
git add .
git commit -m "feat: MCP-powered multi-agent pipeline"
git push -u origin feature/milestone-4-mcp-pipeline
```

On GitHub, in **your fork**: *New pull request*, **base: `feature/milestone-3-agent`**,
compare: `feature/milestone-4-mcp-pipeline`. Open it, add the link to the Cohort Tracker Excel — that is the submission. (Details: [`git-workflow.md`](git-workflow.md).)

**Review is non-blocking:** start Milestone 5 now, branching from `feature/milestone-4-mcp-pipeline` (not `main`). Want feedback sooner? Message your facilitator on Teams.

**PR Description:**

```markdown
# Milestone 4: MCP-Powered Multi-Agent Pipeline

## Summary

Built a database MCP server, a reusable SearchSkill over it, and a three-agent
pipeline (Filter → Summarize → Write) where the summarizer uses MCP for context.

## What I Built

✅ **MCP Servers** (`src/mcp_servers/`)
- hello_server (greet, add) — protocol warm-up
- database_server (query_articles, search_articles, get_sources) over SQLite

✅ **SearchSkill** (`src/skills/search_skill.py`)
- MCP client wrapper: starts the server as a subprocess, calls search_articles
- Used by SummarizerAgent to pull related articles per topic

✅ **Agents**
- SummarizerAgent — groups by topic, enriches with MCP search, summarizes
- WriterAgent — turns the summary into a newsletter

✅ **Complete Pipeline** (`src/complete_pipeline.py`)
- Reuses `build_orchestrator()` from M2 (DI preserved)
- Per-stage error handling: DB failure is logged and skipped; agent failures stop with a clear message
- `LOG_LEVEL` from `.env` honoured

## Files Created

- src/mcp_servers/hello_server.py, simple_client.py, database_server.py
- src/storage/db_manager.py
- src/skills/search_skill.py
- src/agents/summarizer_agent.py, writer_agent.py
- src/complete_pipeline.py
- tests/test_database.py, test_mcp_database_server.py, test_summarizer_agent.py

## Testing

- `pytest` — DB, MCP round-trip, and summarizer tests pass offline (no key, no network)
- `python -m src.complete_pipeline` — full run completes, newsletter in data/output/

## Checklist

- [x] Servers use `inputSchema` and start cleanly (`python -m src.mcp_servers.database_server`)
- [x] Nothing in a server prints to stdout (logs go to stderr)
- [x] Client round-trip test passes against the real server subprocess
- [x] SummarizerAgent really calls SearchSkill (MCP) — not just constructs it
- [x] Pipeline reuses `build_orchestrator()`; M2 DI not undone
- [x] Per-stage error handling in the pipeline
- [x] LLM calls awaited (`acompletion`), as in M3
- [x] Offline tests pass without an API key
- [x] Ready for Checkpoint 4 review

## Next Steps

Ready for Milestone 5: Evaluation & Documentation
```

---

## 🎉 Milestone 4 Complete!

### **What You Accomplished:**

✅ Built production MCP server (Database)  
✅ Created SearchSkill pattern  
✅ Built 3-agent pipeline (Filter → Summarize → Write)  
✅ Integrated MCP tools with agents  
✅ Complete working system!  

### **Skills Gained (25 skills):**

1-6. MCP protocol, server/client implementation  
7-9. Database tools (query, search, sources)  
10-12. Skill abstraction pattern  
13-15. Multi-agent orchestration  
16-18. Pipeline design  
19-21. Agent coordination  
22-25. Production integration  

---

## 📝 Checkpoint 4: PR Review

**Your PR will be reviewed for:**

✅ **MCP Server**
- Tools declared with `inputSchema`; server starts and lists tools
- Clean stdout (all logging to stderr) — the round-trip test is the proof
- Database tools return JSON and handle the empty-DB case

✅ **MCP Client / Skill**
- `SearchSkill` connects over stdio, calls `search_articles`, parses the result
- Errors return `success: False` instead of crashing the agent

✅ **Agents Use MCP**
- `SummarizerAgent` calls `search_skill.search(...)` and feeds the result into its prompt
- `WriterAgent` produces the newsletter from the summary

✅ **Pipeline**
- Fetch → DB → Filter → Summarize → Write runs end to end
- Reuses `build_orchestrator()`; M2 dependency injection not undone
- Per-stage error handling (DB optional; agent failure stops with a clear message)
- LLM calls awaited (M3 lesson kept)

✅ **Testing**
- Offline DB, server round-trip, and summarizer tests pass with no key
- Full pipeline run demonstrated once

**Grading:** automatic, against the Checkpoint 4 rubric, before your next check-in meeting; feedback arrives as a comment on your PR from your facilitator (it doesn't block you — keep going)

**See:** [Checkpoint 4 Rubric](../rubrics/checkpoint-4-rubric.md)

---

## ➡️ Next Steps

**As soon as your PR is submitted** (don't wait for the review):

Proceed to [Milestone 5: Evaluation & Documentation](milestone-5-evaluation.md).
Its Step 0 creates the M5 branch **from `feature/milestone-4-mcp-pipeline`**.

**Time:** 2-3 evenings (4-6 hours)

---

**Milestone 4 Complete** ✅  
**Time Spent:** 10-14 hours over 5-7 evenings  
**Next:** Milestone 5 (Week 5)
