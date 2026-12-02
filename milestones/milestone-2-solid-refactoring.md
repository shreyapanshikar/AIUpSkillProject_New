# Milestone 2: SOLID Refactoring

**⏰ Time Commitment:** 4-5 evenings (8-10 hours)  
**When:** Week 2, Days 6-10  
**Prerequisites:** Milestone 1 submitted (PR open — the review does not need to be done)  
**Checkpoint:** ✓ Checkpoint 2 (after completion)  
**Last updated:** 2026-11-13  
**Next Milestone:** [Milestone 3: First Agent with Tools](milestone-3-first-agent.md)

---

> ✋ **Write this code yourself, by hand.** No AI coding agents or assistants
> (Copilot, Claude Code, Cursor and similar) for milestone code. A milestone
> with agent traces fails and is redone. See the
> [README rule](../../README.md#write-your-own-code-no-agentic-coding).

---

## 🎯 Learning Objectives

By the end of this week, you will:
- Apply all 5 SOLID principles to real code
- Refactor your Milestone 1 code to be professional-grade
- Implement 3 design patterns (Factory, Strategy, Template Method)
- **Prove extensibility:** Add GitHub Trending source WITHOUT modifying existing code
- Understand dependency injection
- Write more testable code

**This week transforms your "works" code into "professional" code!**

---

## 📚 Week 2 Overview

```
Week 2: Software Design Principles
├── Evening 6 (Mon): Single Responsibility Principle
│   └── Extract classes, one job per class
├── Evening 7 (Tue): Open/Closed Principle  
│   └── Create abstractions, add GitHub without changes
├── Evening 8 (Wed): Liskov + Interface Segregation
│   └── Substitutability + focused interfaces
├── Evening 9 (Thu): Dependency Inversion
│   └── Inject dependencies, loose coupling
├── Evening 10 (Fri): Design Patterns
│   └── Factory, Strategy, Template Method
└── Evening 11 (Mon): Documentation & PR
    └── Write design decisions, create PR

Total: 8-10 hours over 5-6 evenings
```

---

## 📖 Required Reading (Do First!)

**Before Evening 6, read these (1 hour total):**

1. **SOLID Principles Overview (20 min)**
   - https://www.digitalocean.com/community/conceptual_articles/s-o-l-i-d-the-first-five-principles-of-object-oriented-design
   - Quick, clear explanations

2. **Python SOLID Examples (20 min)**
   - https://realpython.com/solid-principles-python/
   - Python-specific examples

3. **Refactoring Catalog (20 min - skim)**
   - https://refactoring.guru/refactoring/techniques
   - Reference for when you refactor

**Done reading?** Create your branch, then start Evening 6! 🚀

---

## 🌿 Step 0: Create Your Milestone 2 Branch (2 min)

Branch **from your Milestone 1 branch**, not from `main` (M1 isn't merged yet,
and it doesn't need to be). See [`git-workflow.md`](git-workflow.md).

```bash
git switch feature/milestone-1-async-fetcher
git switch -c feature/milestone-2-solid
```

> ### ⚠️ Preserve Milestone 1 behaviour while you refactor
>
> Refactoring changes *structure*, not *behaviour*. Two things from M1 must survive
> every step this week, and the templates below keep them:
>
> 1. **Concurrent story fetching** — `asyncio.gather` over the HackerNews items.
> 2. **No blocking in the event loop** — `feedparser.parse` runs in a thread.
>
> Your M1 `test_fetch_concurrent` is the alarm: keep it in the suite (updated for the
> new constructor in Evening 7), and if it ever starts failing, you've refactored
> away the thing M1 taught. Checkpoint 2 checks for this explicitly.

---

## 🌙 Evening 6: Single Responsibility Principle

**⏰ Time:** 1.5-2 hours  
**Goal:** One class = one job

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Analyze current code
├── 8:00-8:40 PM (40 min) - Extract ArticleTransformer
├── 8:40-9:10 PM (30 min) - Extract MarkdownStorage
└── 9:10-9:30 PM (20 min) - Update tests
9:30 PM - Done!
```

---

### **Step 1: Analyze Your Current Code (30 min)**

**Open your Milestone 1 code:**

```bash
# Look at your fetchers
code src/fetchers/hackernews_fetcher.py
code src/fetchers/rss_fetcher.py
```

**Identify responsibilities in HackerNewsFetcher:**

Current code probably looks like:

```python
class HackerNewsFetcher:
    """Fetches from HackerNews."""
    
    async def fetch(self) -> List[Article]:
        # 1. Fetch raw data from API
        raw_data = await self._fetch_from_hn_api()
        
        # 2. Transform data to Article objects
        articles = self._transform_hn_data(raw_data)
        
        # 3. Save to markdown files
        self._save_to_markdown(articles)
        
        return articles
    
    def _transform_hn_data(self, data):
        # Transform logic here
        ...
    
    def _save_to_markdown(self, articles):
        # File I/O logic here
        ...
```

**Problem:** This class has 3 responsibilities!
1. Fetching from HackerNews API
2. Transforming data
3. Saving to files

**SRP violation!** If file format changes, you edit the fetcher. Bad!

---

### **Step 2: Extract ArticleTransformer (40 min)**

**Create new file:** `src/transformers/article_transformer.py`

```python
"""Transform raw data to Article objects."""
import re
from typing import List, Dict, Any
from datetime import datetime
from src.models.article import Article


class ArticleTransformer:
    """
    Transforms raw data from various sources to Article objects.
    
    Single Responsibility: Data transformation only.
    """
    
    def transform_hackernews(self, raw_data: List[Dict]) -> List[Article]:
        """
        Transform HackerNews API response to Articles.
        
        Args:
            raw_data: List of HN items from API
            
        Returns:
            List of Article objects
        """
        articles = []
        
        for item in raw_data:
            if not item.get('url'):
                continue
                
            article = Article(
                title=item.get('title') or 'No Title',
                url=item['url'],
                published_at=datetime.fromtimestamp(item.get('time', 0)),
                source='hackernews',
                summary=item.get('text', '')[:200] if item.get('text') else '',
                score=item.get('score', 0)
            )
            articles.append(article)
        
        return articles
    
    def transform_rss(self, entries: List[Any]) -> List[Article]:
        """
        Transform RSS feed entries to Articles.

        Keeps M1's two safety rules: skip entries with no link (Article
        rejects an empty URL), and strip HTML tags from the summary.

        Args:
            entries: List of RSS entries from feedparser

        Returns:
            List of Article objects
        """
        articles = []

        for entry in entries:
            url = entry.get('link', '')
            if not url:
                continue

            summary = entry.get('summary', entry.get('description', ''))
            summary = re.sub('<.*?>', '', summary)[:200]

            article = Article(
                title=entry.get('title') or 'No Title',
                url=url,
                published_at=self._parse_date(
                    entry.get('published', entry.get('updated', ''))
                ),
                source='rss',
                summary=summary,
            )
            articles.append(article)

        return articles

    def _parse_date(self, date_str: str) -> datetime:
        """Parse various date formats."""
        # Date parsing logic here
        # You can copy from your existing code
        try:
            from dateutil import parser
            return parser.parse(date_str)
        except:
            return datetime.now()
```

**Your task:**
1. Create this file (15 min)
2. Copy transformation logic from your fetchers (15 min)
3. Test it (10 min):

```python
# Quick test
from src.transformers.article_transformer import ArticleTransformer

transformer = ArticleTransformer()
raw_hn = [{'title': 'Test', 'url': 'http://example.com', 'time': 1234567890}]
articles = transformer.transform_hackernews(raw_hn)
assert len(articles) == 1
assert articles[0].title == 'Test'
print("✅ Transformer works!")
```

---

### **Step 3: Keep MarkdownStorage, Pull Storage Out of the Fetchers (30 min)**

You already wrote `src/storage/markdown_storage.py` in M1, and it already has a
single responsibility. Compare it with the version below and keep whichever you
prefer. The real SRP change is on the *fetcher* side: delete `self.storage` and
`fetch_and_save()` from `HackerNewsFetcher` and `RSSFetcher`. Saving is no longer
their job (Evening 7 moves it into a shared base class).

**File:** `src/storage/markdown_storage.py`

```python
"""Save articles to markdown files."""
from typing import List
from pathlib import Path
from datetime import datetime
from src.models.article import Article


class MarkdownStorage:
    """
    Saves articles to markdown files.
    
    Single Responsibility: File storage only.
    """
    
    def __init__(self, base_path: str = "data/articles"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
    
    def save(self, articles: List[Article], filename: str = None) -> Path:
        """
        Save articles to markdown file.
        
        Args:
            articles: List of articles to save
            filename: Optional filename, defaults to dated file
            
        Returns:
            Path to saved file
        """
        if filename is None:
            date_str = datetime.now().strftime("%Y-%m-%d")
            filename = f"articles_{date_str}.md"
        
        filepath = self.base_path / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(f"# Articles - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            
            for article in articles:
                f.write(self._format_article(article))
                f.write("\n---\n\n")
        
        return filepath
    
    def _format_article(self, article: Article) -> str:
        """Format single article as markdown."""
        return f"""## {article.title}

**Source:** {article.source}
**URL:** {article.url}
**Published:** {article.published_at}
**Score:** {article.score if hasattr(article, 'score') else 'N/A'}

{article.summary}
"""
```

**Your task:**
1. Create this file (10 min)
2. Copy file I/O logic from your fetchers (10 min)
3. Test it (10 min):

```python
# Quick test
from src.storage.markdown_storage import MarkdownStorage
from src.models.article import Article
from datetime import datetime

storage = MarkdownStorage("data/test_articles")
test_article = Article(
    title="Test Article",
    url="http://test.com",
    published_at=datetime.now(),
    source="test",
    summary="Test summary"
)
path = storage.save([test_article], "test.md")
assert path.exists()
print(f"✅ Saved to {path}")
```

---

### **Step 4: Update Tests (20 min)**

Your fetchers now take `transformer` and `storage` in the constructor, and
`_fetch_story` returns the **raw API dict** (the transformer turns it into an
`Article`). Update the M1 fixture in `tests/test_hackernews_fetcher.py` to match.
The two tests themselves (`test_fetch_returns_articles`, `test_fetch_concurrent`)
stay exactly as they were:

```python
# tests/test_hackernews_fetcher.py  (only the fixture changes tonight)
from src.transformers.article_transformer import ArticleTransformer
from src.storage.markdown_storage import MarkdownStorage


def fake_item(story_id: int) -> dict:
    """What the HN API returns for one story (before transformation)."""
    return {
        "title": f"Story {story_id}",
        "url": f"https://example.com/{story_id}",
        "time": 1_700_000_000,
        "score": story_id,
    }


@pytest.fixture
def offline_fetcher(monkeypatch, tmp_path) -> HackerNewsFetcher:
    fetcher = HackerNewsFetcher(ArticleTransformer(), MarkdownStorage(str(tmp_path)))

    async def fake_top_ids():
        return list(range(1, 101))

    async def fake_story(story_id: int):
        await asyncio.sleep(0.2)
        return fake_item(story_id)   # raw dict now, not an Article

    monkeypatch.setattr(fetcher, "_fetch_top_story_ids", fake_top_ids)
    monkeypatch.setattr(fetcher, "_fetch_story", fake_story)
    return fetcher
```

Add a unit test for the transformer while you're here. It needs no fakes at all:

```python
# tests/test_article_transformer.py
from src.transformers.article_transformer import ArticleTransformer


def test_transform_hackernews_skips_items_without_url():
    raw = [
        {"title": "Has URL", "url": "https://example.com/a", "time": 1_700_000_000, "score": 5},
        {"title": "Ask HN: no url", "time": 1_700_000_000},
    ]
    articles = ArticleTransformer().transform_hackernews(raw)
    assert [a.title for a in articles] == ["Has URL"]
    assert articles[0].source == "hackernews"
    assert articles[0].score == 5
```

**Run tests:**

```bash
pytest tests/test_hackernews_fetcher.py tests/test_article_transformer.py -v

# Should pass — including test_fetch_concurrent ✅
```

---

### **Evening 6 Deliverable:**

✅ ArticleTransformer class (single responsibility: transform)  
✅ MarkdownStorage class (single responsibility: save)  
✅ Fetchers now only fetch (single responsibility)  
✅ Tests updated and passing  

**SRP Applied!** Each class has one job.

---

## 🌙 Evening 7: Open/Closed Principle

**⏰ Time:** 1.5-2 hours  
**Goal:** Open for extension, closed for modification

### **Timeline:**

```
7:30 PM - Start
├── 7:30-7:50 PM (20 min) - Create BaseFetcher ABC
├── 7:50-8:20 PM (30 min) - Refactor existing fetchers
├── 8:20-8:50 PM (30 min) - Add GitHub Trending (no changes!)
└── 8:50-9:10 PM (20 min) - Test and verify OCP
9:10 PM - Done!
```

---

### **Step 1: Create Abstract Base (20 min)**

**Create file:** `src/fetchers/base_fetcher.py`

```python
"""Base fetcher interface."""
from abc import ABC, abstractmethod
from typing import List
from src.models.article import Article


class BaseFetcher(ABC):
    """
    Abstract base class for all article fetchers.
    
    Defines the contract that all fetchers must follow.
    Enables Open/Closed Principle.
    """
    
    def __init__(self, transformer, storage):
        """
        Initialize fetcher with dependencies.
        
        Args:
            transformer: ArticleTransformer instance
            storage: MarkdownStorage instance
        """
        self.transformer = transformer
        self.storage = storage
    
    @abstractmethod
    async def fetch_articles(self) -> List[Article]:
        """
        Fetch articles from source.
        
        Must be implemented by subclasses.
        This is the ONLY method that varies by source.
        
        Returns:
            List of Article objects
        """
        pass
    
    @abstractmethod
    def get_source_name(self) -> str:
        """
        Get the name of this source.
        
        Returns:
            Source name (e.g., 'hackernews', 'rss', 'github')
        """
        pass
    
    # Common methods (same for all fetchers)
    
    async def fetch_and_save(self) -> List[Article]:
        """
        Fetch articles and save to storage.
        
        Template method - same for all fetchers.
        """
        articles = await self.fetch_articles()
        
        if articles:
            filename = f"{self.get_source_name()}_articles.md"
            self.storage.save(articles, filename)
        
        return articles
```

**Key points:**
- `@abstractmethod` = subclasses MUST implement
- Common logic in base class
- Specific logic in subclasses
- This is the **Template Method pattern**!

---

### **Step 2: Refactor Existing Fetchers (30 min)**

**Update HackerNewsFetcher.** The structure changes (inherits `BaseFetcher`,
transforms through the injected transformer); the M1 behaviour does not: stories
are still fetched **concurrently** with `asyncio.gather`, each request still goes
through the **rate limiter**, and the method names are the same so your M1 test
fakes still fit.

```python
# src/fetchers/hackernews_fetcher.py
"""Fetch top stories from HackerNews."""
import asyncio
from typing import List, Optional

import aiohttp

from src.fetchers.base_fetcher import BaseFetcher
from src.models.article import Article
from src.utils.rate_limiter import RateLimiter


class HackerNewsFetcher(BaseFetcher):
    """
    Fetch top stories from HackerNews.

    Inherits from BaseFetcher. Only implements source-specific logic;
    transformation and storage are injected.
    """

    BASE_URL = "https://hacker-news.firebaseio.com/v0"

    def __init__(self, transformer, storage, limit: int = 30, rate_limiter=None):
        super().__init__(transformer, storage)
        self.limit = limit
        # Same per-request limit as M1 (Evening 10 swaps this for a Strategy)
        self.rate_limiter = rate_limiter or RateLimiter(max_concurrent=10)

    async def fetch_articles(self) -> List[Article]:
        """Fetch from HackerNews API — concurrently, as in M1."""
        story_ids = await self._fetch_top_story_ids()

        # M1 behaviour preserved: all stories in flight at once
        raw_items = await asyncio.gather(
            *(self._fetch_story(sid) for sid in story_ids[: self.limit])
        )
        raw_items = [item for item in raw_items if item]  # drop failed fetches

        # Transform using injected transformer (SRP)
        return self.transformer.transform_hackernews(raw_items)

    def get_source_name(self) -> str:
        """Return source name."""
        return "hackernews"

    async def _fetch_top_story_ids(self) -> List[int]:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.BASE_URL}/topstories.json") as response:
                return await response.json()

    async def _fetch_story(self, story_id: int) -> Optional[dict]:
        """Fetch ONE story's raw JSON. Rate-limited per request, as in M1."""
        url = f"{self.BASE_URL}/item/{story_id}.json"
        try:
            async with self.rate_limiter:
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as response:
                        return await response.json()
        except Exception as e:
            print(f"⚠️  Failed to fetch story {story_id}: {e}")
            return None
```

**Do the same for RSSFetcher** (10 min). `feedparser.parse` is synchronous, so it
must still run in a thread or it blocks the whole event loop while it downloads
(the M1 lesson). `asyncio.to_thread` is the modern spelling of M1's
`run_in_executor`:

```python
# src/fetchers/rss_fetcher.py
"""Fetch articles from RSS feeds."""
import asyncio
from typing import List

import feedparser

from src.fetchers.base_fetcher import BaseFetcher
from src.models.article import Article


class RSSFetcher(BaseFetcher):
    """Fetch from RSS feed."""

    def __init__(self, feed_url: str, transformer, storage):
        super().__init__(transformer, storage)
        self.feed_url = feed_url

    async def fetch_articles(self) -> List[Article]:
        """Fetch from RSS feed without blocking the event loop (M1 behaviour)."""
        feed = await asyncio.to_thread(feedparser.parse, self.feed_url)
        return self.transformer.transform_rss(feed.entries)

    def get_source_name(self) -> str:
        """Return source name."""
        return "rss"
```

### **Step 2b: Update the Fetcher Tests (10 min)**

The constructor changed again (`fetch` is now `fetch_articles`), so update the
tests. Everything is still offline, and **`test_fetch_concurrent` stays**:

```python
# tests/test_hackernews_fetcher.py
"""Tests for HackerNewsFetcher — offline by default, live test marked integration."""
import asyncio
import time

import pytest

from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.models.article import Article
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer


def fake_item(story_id: int) -> dict:
    return {
        "title": f"Story {story_id}",
        "url": f"https://example.com/{story_id}",
        "time": 1_700_000_000,
        "score": story_id,
    }


@pytest.fixture
def offline_fetcher(monkeypatch, tmp_path) -> HackerNewsFetcher:
    fetcher = HackerNewsFetcher(ArticleTransformer(), MarkdownStorage(str(tmp_path)), limit=10)

    async def fake_top_ids():
        return list(range(1, 101))

    async def fake_story(story_id: int):
        await asyncio.sleep(0.2)
        return fake_item(story_id)

    monkeypatch.setattr(fetcher, "_fetch_top_story_ids", fake_top_ids)
    monkeypatch.setattr(fetcher, "_fetch_story", fake_story)
    return fetcher


@pytest.mark.asyncio
async def test_fetch_returns_articles(offline_fetcher):
    articles = await offline_fetcher.fetch_articles()
    assert len(articles) == 10
    assert all(isinstance(a, Article) for a in articles)
    assert all(a.source == "hackernews" for a in articles)


@pytest.mark.asyncio
async def test_fetch_concurrent(offline_fetcher):
    """M1 behaviour preserved: 10 x 0.2s stories must take ~0.2s, not ~2s."""
    start = time.perf_counter()
    articles = await offline_fetcher.fetch_articles()
    elapsed = time.perf_counter() - start

    assert len(articles) == 10
    assert elapsed < 1.0, f"took {elapsed:.2f}s — stories were fetched sequentially"


@pytest.mark.asyncio
async def test_fetch_and_save_writes_file(offline_fetcher, tmp_path):
    """The Template Method in BaseFetcher saves through the injected storage."""
    await offline_fetcher.fetch_and_save()
    assert (tmp_path / "hackernews_articles.md").exists()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_fetch_live(tmp_path):
    fetcher = HackerNewsFetcher(ArticleTransformer(), MarkdownStorage(str(tmp_path)), limit=5)
    articles = await fetcher.fetch_articles()
    assert 0 < len(articles) <= 5
```

And in `tests/test_rss_fetcher.py` from M1, change the constructor call to
`RSSFetcher("https://example.com/feed", ArticleTransformer(), MarkdownStorage(str(tmp_path)))`
and `fetch()` to `fetch_articles()`. The `feedparser.parse` fake still works
because `asyncio.to_thread` looks the function up at call time.

Last, M1's live tests in `tests/test_fetchers_integration.py` use the old
constructors and `fetch()`. Plain `pytest` skips them (they are marked
`integration`), but `pytest -m integration` would fail. Replace the file with:

```python
# tests/test_fetchers_integration.py
"""Live tests — run with: pytest -m integration"""
import asyncio
import time

import pytest

from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer

pytestmark = pytest.mark.integration  # marks every test in this file


@pytest.mark.asyncio
async def test_concurrent_fetching(tmp_path):
    """Both live sources, fetched at the same time."""
    transformer = ArticleTransformer()
    storage = MarkdownStorage(str(tmp_path))
    hn = HackerNewsFetcher(transformer, storage, limit=5)
    rss = RSSFetcher("https://hnrss.org/frontpage", transformer, storage)

    start = time.time()
    hn_articles, rss_articles = await asyncio.gather(
        hn.fetch_articles(),
        rss.fetch_articles(),
    )
    elapsed = time.time() - start

    assert len(hn_articles) > 0
    assert len(rss_articles) > 0
    assert elapsed < 10.0
```

```bash
pytest tests/ -v
# All offline tests pass, including test_fetch_concurrent ✅
```

---

### **Step 3: Add GitHub Trending WITHOUT Modifying Existing Code (30 min)**

**This is the OCP test!**

**Create NEW file:** `src/fetchers/github_trending_fetcher.py`

```python
"""Fetch from GitHub Trending."""
from src.fetchers.base_fetcher import BaseFetcher
from typing import List
import aiohttp
from bs4 import BeautifulSoup
from datetime import datetime
from src.models.article import Article


class GitHubTrendingFetcher(BaseFetcher):
    """
    Fetch trending repositories from GitHub.
    
    NEW fetcher - demonstrates Open/Closed Principle.
    Added WITHOUT modifying any existing code!
    """
    
    async def fetch_articles(self) -> List[Article]:
        """Scrape GitHub trending page."""
        url = "https://github.com/trending"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                html = await response.text()
        
        soup = BeautifulSoup(html, 'html.parser')
        repos = soup.select('article.Box-row')
        
        articles = []
        for repo in repos[:20]:  # Top 20
            # Extract repo info
            title_elem = repo.select_one('h2 a')
            if not title_elem:
                continue
            
            title = title_elem.text.strip().replace('\n', '').replace(' ', '')
            href = title_elem['href']
            url = f"https://github.com{href}"
            
            description_elem = repo.select_one('p')
            description = description_elem.text.strip() if description_elem else ''
            
            stars_elem = repo.select_one('span.d-inline-block.float-sm-right')
            stars = stars_elem.text.strip() if stars_elem else '0'
            
            article = Article(
                title=title,
                url=url,
                published_at=datetime.now(),
                source='github_trending',
                summary=f"{description} (⭐ {stars})",
                score=0
            )
            articles.append(article)
        
        return articles
    
    def get_source_name(self) -> str:
        """Return source name."""
        return "github_trending"
```

**Install beautifulsoup4:**

```bash
pip install beautifulsoup4
```

**Test the new fetcher:**

```python
# Quick test
from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher
from src.transformers.article_transformer import ArticleTransformer
from src.storage.markdown_storage import MarkdownStorage

async def test_github():
    transformer = ArticleTransformer()
    storage = MarkdownStorage()
    
    fetcher = GitHubTrendingFetcher(transformer, storage)
    articles = await fetcher.fetch_and_save()
    
    print(f"✅ Fetched {len(articles)} trending repos!")
    print(f"First: {articles[0].title}")

# Run it
import asyncio
asyncio.run(test_github())
```

---

### **Step 4: Verify OCP (20 min)**

**The check: did adding GitHub Trending require editing any existing file?**

Open your `git diff` for *this step only* (the GitHub step). To add the new
source you should have **created** `github_trending_fetcher.py` and touched
nothing else. In particular, adding GitHub should not have needed any edit to:

- `hackernews_fetcher.py`
- `rss_fetcher.py`
- `base_fetcher.py`
- `article_transformer.py`
- `markdown_storage.py`

**If adding GitHub needed no edits to those files, you've proven OCP!** ✅

> **Scope of this check:** it's about *adding a source*. Other steps this week
> deliberately edit some of these files for other reasons (Evening 9 makes
> `MarkdownStorage` implement an interface; Evening 10 gives `HackerNewsFetcher`
> a rate-limit strategy). That's normal refactoring, not an OCP violation. The
> principle says you shouldn't have to modify existing code **to extend
> behaviour**, and that is exactly what the GitHub step tests.

**Why this matters:**
- Added new functionality
- Zero risk of breaking existing code
- Can add unlimited new sources
- No regression testing needed for old code

**Update orchestrator to use new fetcher** (this file is *supposed* to change —
it's the composition root):

```python
# src/orchestration/orchestrator.py

from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher

class FetchOrchestrator:
    def __init__(self, transformer, storage):
        self.fetchers = [
            HackerNewsFetcher(transformer, storage),
            RSSFetcher("https://hnrss.org/frontpage", transformer, storage),
            GitHubTrendingFetcher(transformer, storage),  # Just add it!
        ]
```

**Run full fetch:**

```bash
python -m src.main

# Should fetch from all 3 sources!
# Check data/articles/ for markdown files
```

---

### **Evening 7 Deliverable:**

✅ BaseFetcher abstract class created  
✅ HackerNews and RSS inherit from BaseFetcher  
✅ **GitHub Trending added with ZERO changes to existing code** 🎯  
✅ All fetchers work identically  
✅ OCP proven!  

**Open/Closed Principle Applied!**

---

## 🌙 Evening 8: Liskov Substitution + Interface Segregation

**⏰ Time:** 2 hours  
**Goal:** Substitutability + focused interfaces

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:30 PM (60 min) - Liskov Substitution
└── 8:30-9:30 PM (60 min) - Interface Segregation
9:30 PM - Done!
```

---

### **Part 1: Liskov Substitution Principle (60 min)**

**Concept:** Any fetcher should work anywhere a BaseFetcher is expected.

### **Step 1: Write Substitutability Test (20 min)**

**Create test:** `tests/test_substitutability.py`

The contract has two halves. The *shape* (every fetcher IS-A `BaseFetcher` with
the same methods) can be checked offline. The *behaviour* (each one really
returns `List[Article]` from its source) needs the network, so it's an
integration test.

```python
"""Test Liskov Substitution Principle."""
import pytest

from src.fetchers.base_fetcher import BaseFetcher
from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher
from src.models.article import Article
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer


def make_fetchers(tmp_path) -> list[BaseFetcher]:
    transformer = ArticleTransformer()
    storage = MarkdownStorage(str(tmp_path))
    return [
        HackerNewsFetcher(transformer, storage),
        RSSFetcher("https://hnrss.org/frontpage", transformer, storage),
        GitHubTrendingFetcher(transformer, storage),
    ]


def test_all_fetchers_share_the_contract(tmp_path):
    """Offline: same base class, same interface, same source-name contract."""
    for fetcher in make_fetchers(tmp_path):
        assert isinstance(fetcher, BaseFetcher)
        assert callable(fetcher.fetch_articles)
        assert callable(fetcher.fetch_and_save)

        source = fetcher.get_source_name()
        assert isinstance(source, str)
        assert len(source) > 0


@pytest.mark.integration
@pytest.mark.asyncio
async def test_all_fetchers_substitutable_live(tmp_path):
    """Live: every fetcher returns List[Article] when used interchangeably."""
    for fetcher in make_fetchers(tmp_path):
        articles = await fetcher.fetch_articles()
        assert isinstance(articles, list)
        assert all(isinstance(a, Article) for a in articles)

    print("✅ All fetchers are substitutable!")
```

**Run the test:**

```bash
pytest tests/test_substitutability.py -v
# offline half passes ✅

pytest tests/test_substitutability.py -v -m integration
# live half — needs internet
```

---

### **Step 2: Fix Any LSP Violations (20 min)**

**Common violations to check:**

**Violation 1: Different return types**
```python
# BAD - violates LSP
class BadFetcher(BaseFetcher):
    async def fetch_articles(self):
        return None  # Wrong! Should return List[Article]
```

**Fix:** Always return List[Article], even if empty
```python
# GOOD
async def fetch_articles(self) -> List[Article]:
    return []  # Empty list, not None
```

**Violation 2: Throwing unexpected errors**
```python
# BAD
async def fetch_articles(self):
    raise NotImplementedError()  # Violates contract!
```

**Fix:** Handle errors internally
```python
# GOOD
async def fetch_articles(self) -> List[Article]:
    try:
        # fetch logic
        ...
    except Exception as e:
        logger.error(f"Fetch failed: {e}")
        return []  # Return empty list on error
```

**Check your fetchers** - fix any violations.

---

### **Step 3: Test Polymorphism (20 min)**

**Add this test** (to `tests/test_substitutability.py`; it's offline):

```python
def test_polymorphic_usage(tmp_path):
    """Test using fetchers polymorphically."""
    transformer = ArticleTransformer()
    storage = MarkdownStorage(str(tmp_path))

    def process_fetcher(fetcher: BaseFetcher) -> str:
        """This function accepts ANY fetcher."""
        return fetcher.get_source_name()

    # All fetchers work with the same function!
    assert process_fetcher(HackerNewsFetcher(transformer, storage)) == "hackernews"
    assert process_fetcher(GitHubTrendingFetcher(transformer, storage)) == "github_trending"

    print("✅ Polymorphism works!")
```

---

### **Part 2: Interface Segregation Principle (60 min)**

**Concept:** Don't force classes to implement methods they don't need.

### **Step 1: Identify Fat Interfaces (15 min)**

**Question:** Do all fetchers need the same methods?

Currently:
- `fetch_articles()` - Yes, all need this
- `get_source_name()` - Yes, all need this
- `fetch_and_save()` - Yes, all need this

**What about:**
- `authenticate()` - Only some sources need auth
- `paginate()` - Only some sources paginate
- `rate_limit()` - Only some sources rate limit

**Don't add these to BaseFetcher!** Only add what ALL fetchers need.

---

### **Step 2: Optional Interfaces — Read, Don't Build (10 min)**

> **This step is optional and not graded.** None of your three sources need
> authentication or pagination, so there is nothing to split off yet. ISP is
> satisfied by *keeping `BaseFetcher` small* (Step 3). Read the example so you
> know the pattern for when a future source does need it.

**How you'd handle an auth-required source, if one existed:**

```python
# src/fetchers/interfaces.py  (example — only create this if you need it)
from abc import ABC, abstractmethod
from typing import List

from src.models.article import Article


class AuthenticatedFetcher(ABC):
    """Interface for fetchers that require authentication."""

    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate with the source. Returns True on success."""
        pass


class PaginatedFetcher(ABC):
    """Interface for fetchers that support pagination."""

    @abstractmethod
    async def fetch_page(self, page: int) -> List[Article]:
        """Fetch one page of results (1-indexed)."""
        pass
```

**Usage:**

```python
# Future fetcher that needs auth
class TwitterFetcher(BaseFetcher, AuthenticatedFetcher):
    """Implements both BaseFetcher and AuthenticatedFetcher."""

    async def fetch_articles(self):
        if not await self.authenticate():
            return []
        ...

    async def authenticate(self):
        ...  # Twitter-specific auth
```

**Key point:** Twitter gets auth, but HackerNews doesn't have to implement unused
methods. That's ISP: small, focused interfaces that classes opt into.

---

### **Step 3: Verify ISP (20 min)**

**Check your BaseFetcher:**

```python
# Count methods in BaseFetcher
# Should be minimal - only what ALL fetchers need

class BaseFetcher(ABC):
    # These 3 methods - ALL fetchers need them ✅
    async def fetch_articles(self) -> List[Article]: ...
    def get_source_name(self) -> str: ...
    async def fetch_and_save(self) -> List[Article]: ...
    
    # DON'T add these unless ALL fetchers need them:
    # ❌ async def authenticate(self): ...
    # ❌ async def fetch_page(self, page: int): ...
    # ❌ async def rate_limit(self): ...
```

**If your BaseFetcher only has 3-4 methods, you're following ISP!** ✅

---

### **Evening 8 Deliverable:**

✅ Substitutability test passing  
✅ All fetchers can be used interchangeably  
✅ LSP violations fixed  
✅ BaseFetcher has minimal interface (3 methods)  
✅ ISP applied!  

**LSP + ISP Applied!**

---

## 🌙 Evening 9: Dependency Inversion Principle

**⏰ Time:** 1.5-2 hours  
**Goal:** Depend on abstractions, inject dependencies

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Create storage interface
├── 8:00-8:30 PM (30 min) - Refactor orchestrator with DI
├── 8:30-9:00 PM (30 min) - Test with dependency injection
└── 9:00-9:30 PM (30 min) - Write tests with mocks
9:30 PM - Done!
```

---

### **Step 1: Create Storage Interface (30 min)**

**Current problem:** Code depends on concrete `MarkdownStorage` class.

**Solution:** Depend on abstraction.

**Create:** `src/storage/base_storage.py`

```python
"""Storage interface."""
from abc import ABC, abstractmethod
from typing import List
from pathlib import Path
from src.models.article import Article


class ArticleStorage(ABC):
    """
    Abstract interface for article storage.
    
    Allows different storage implementations without changing fetchers.
    """
    
    @abstractmethod
    def save(self, articles: List[Article], filename: str = None) -> Path:
        """
        Save articles to storage.
        
        Args:
            articles: Articles to save
            filename: Optional filename
            
        Returns:
            Path or identifier where articles were saved
        """
        pass
```

**Update MarkdownStorage** (yes, this edits a file from the Evening 7 OCP list —
that's fine, see the scope note there):

```python
# src/storage/markdown_storage.py

from src.storage.base_storage import ArticleStorage

class MarkdownStorage(ArticleStorage):  # Inherit from interface
    """Markdown implementation of ArticleStorage."""
    
    def save(self, articles: List[Article], filename: str = None) -> Path:
        # Same implementation as before
        ...
```

**Now you could create other implementations:**

```python
class JSONStorage(ArticleStorage):
    """Save articles as JSON."""
    def save(self, articles, filename=None):
        # JSON implementation
        ...

class DatabaseStorage(ArticleStorage):
    """Save articles to database."""
    def save(self, articles, filename=None):
        # Database implementation
        ...
```

**Fetchers don't care!** They just use `ArticleStorage` interface.

---

### **Step 2: Refactor Orchestrator with Dependency Injection (30 min)**

**Before (tight coupling):**

```python
class FetchOrchestrator:
    def __init__(self):
        # Depends on concrete classes! ❌
        self.transformer = ArticleTransformer()
        self.storage = MarkdownStorage()
        self.fetchers = [
            HackerNewsFetcher(self.transformer, self.storage),
            ...
        ]
```

**After (dependency injection):**

```python
# src/orchestration/orchestrator.py

import asyncio
from typing import List

from src.fetchers.base_fetcher import BaseFetcher
from src.models.article import Article
from src.storage.base_storage import ArticleStorage
from src.transformers.article_transformer import ArticleTransformer


class FetchOrchestrator:
    """
    Orchestrates multiple fetchers.
    
    Follows Dependency Inversion Principle:
    - Depends on abstractions (BaseFetcher, ArticleStorage)
    - Dependencies injected via constructor
    """
    
    def __init__(
        self,
        fetchers: List[BaseFetcher],
        storage: ArticleStorage,
        transformer: ArticleTransformer
    ):
        """
        Initialize with injected dependencies.
        
        Args:
            fetchers: List of fetcher instances
            storage: Storage implementation
            transformer: Transformer instance
        """
        self.fetchers = fetchers
        self.storage = storage
        self.transformer = transformer
    
    async def fetch_all(self) -> List[Article]:
        """
        Fetch from all sources concurrently (M1 behaviour preserved).

        One slow or failing source must not delay or abort the others, so
        sources run under asyncio.gather with return_exceptions=True and
        failures are reported, not raised.
        """
        results = await asyncio.gather(
            *(fetcher.fetch_and_save() for fetcher in self.fetchers),
            return_exceptions=True,
        )

        all_articles: List[Article] = []
        for fetcher, result in zip(self.fetchers, results):
            name = fetcher.get_source_name()
            if isinstance(result, Exception):
                print(f"⚠️  {name} failed: {result}")
            else:
                print(f"✅ {name}: {len(result)} articles")
                all_articles.extend(result)

        return all_articles
```

> Note what did **not** change from M1: the sources still run concurrently and a
> failing source still doesn't take the others down. DI changed *where the
> fetchers come from*, not *how they run*.

**Usage in main.py.** Put the wiring in a `build_orchestrator()` function. This
is the one place in the codebase that knows about concrete classes (the
"composition root"), and later milestones reuse it instead of re-wiring:

```python
# src/main.py

import asyncio

from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher
from src.orchestration.orchestrator import FetchOrchestrator
from src.storage.markdown_storage import MarkdownStorage
from src.transformers.article_transformer import ArticleTransformer


def build_orchestrator(articles_dir: str = "data/articles") -> FetchOrchestrator:
    """Composition root: the ONLY place that names concrete classes.

    Milestone 3's pipeline and Milestone 4's complete pipeline call this,
    so the dependency wiring lives in exactly one spot.
    """
    transformer = ArticleTransformer()
    storage = MarkdownStorage(articles_dir)

    fetchers = [
        HackerNewsFetcher(transformer, storage),
        RSSFetcher("https://hnrss.org/frontpage", transformer, storage),
        GitHubTrendingFetcher(transformer, storage),
    ]

    # Inject dependencies into orchestrator
    return FetchOrchestrator(fetchers=fetchers, storage=storage, transformer=transformer)


async def main():
    """Main entry point with dependency injection."""
    orchestrator = build_orchestrator()
    articles = await orchestrator.fetch_all()
    print(f"✅ Fetched {len(articles)} articles total")


if __name__ == "__main__":
    asyncio.run(main())
```

**Benefits:**
- Easy to swap implementations
- Easy to test with mocks
- Loose coupling
- Flexible

---

### **Step 3: Test Dependency Injection (30 min)**

**Run your main:**

```bash
python -m src.main

# Should work exactly as before!
# But now with better architecture
```

**Test flexibility - swap storage:**

```python
# Can easily switch storage implementation
from src.storage.json_storage import JSONStorage  # If you made it

# Just change one line:
storage = JSONStorage("data/articles_json")

# Everything else stays the same!
```

---

### **Step 4: Write Tests with Mocks (30 min)**

**This is where DIP really shines!**

```python
# tests/test_orchestrator.py

import pytest
from unittest.mock import Mock, AsyncMock
from src.orchestration.orchestrator import FetchOrchestrator
from src.models.article import Article
from datetime import datetime


@pytest.mark.asyncio
async def test_orchestrator_with_mocks():
    """
    Test orchestrator with mocked dependencies.
    
    DIP makes this easy - just inject mocks!
    """
    # Create mock fetcher
    mock_fetcher = Mock()
    mock_fetcher.fetch_and_save = AsyncMock(return_value=[
        Article(
            title="Test",
            url="http://test.com",
            published_at=datetime.now(),
            source="test",
            summary="Test"
        )
    ])
    
    # Create mock storage
    mock_storage = Mock()
    
    # Create mock transformer
    mock_transformer = Mock()
    
    # Inject mocks into orchestrator
    orchestrator = FetchOrchestrator(
        fetchers=[mock_fetcher],
        storage=mock_storage,
        transformer=mock_transformer
    )
    
    # Test
    articles = await orchestrator.fetch_all()
    
    # Verify
    assert len(articles) == 1
    assert articles[0].title == "Test"
    assert mock_fetcher.fetch_and_save.called


@pytest.mark.asyncio
async def test_multiple_fetchers():
    """Test with multiple mock fetchers."""
    mock_fetcher1 = Mock()
    mock_fetcher1.fetch_and_save = AsyncMock(return_value=[
        Article(title="Article 1", url="http://1.com", 
                published_at=datetime.now(), source="test", summary="Test")
    ])
    
    mock_fetcher2 = Mock()
    mock_fetcher2.fetch_and_save = AsyncMock(return_value=[
        Article(title="Article 2", url="http://2.com",
                published_at=datetime.now(), source="test", summary="Test")
    ])
    
    orchestrator = FetchOrchestrator(
        fetchers=[mock_fetcher1, mock_fetcher2],
        storage=Mock(),
        transformer=Mock()
    )
    
    articles = await orchestrator.fetch_all()
    
    assert len(articles) == 2
    print("✅ Multiple fetchers work!")


@pytest.mark.asyncio
async def test_one_failing_fetcher_does_not_abort_the_rest():
    """M1 behaviour preserved: a broken source is reported, the others still count."""
    good = Mock()
    good.get_source_name.return_value = "good"
    good.fetch_and_save = AsyncMock(return_value=[
        Article(title="OK", url="http://ok.com", published_at=datetime.now(), source="good")
    ])
    bad = Mock()
    bad.get_source_name.return_value = "bad"
    bad.fetch_and_save = AsyncMock(side_effect=RuntimeError("site down"))

    orchestrator = FetchOrchestrator(fetchers=[bad, good], storage=Mock(), transformer=Mock())
    articles = await orchestrator.fetch_all()

    assert [a.title for a in articles] == ["OK"]
```

**Run tests:**

```bash
pytest tests/test_orchestrator.py -v

# Should pass!
# Notice: No real HTTP calls needed
# No real file I/O needed
# Fast, isolated tests!
```

---

### **Evening 9 Deliverable:**

✅ ArticleStorage interface created  
✅ Dependencies injected via constructors  
✅ Orchestrator depends on abstractions  
✅ Easy to swap implementations  
✅ Tests use mocks (fast, isolated)  
✅ DIP applied!  

**Dependency Inversion Principle Applied!**

---

## 🌙 Evening 10: Design Patterns

**⏰ Time:** 1.5-2 hours  
**Goal:** Apply Factory, Strategy, and Template Method patterns

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Factory Pattern
├── 8:00-8:30 PM (30 min) - Strategy Pattern
├── 8:30-9:00 PM (30 min) - Template Method (review)
└── 9:00-9:30 PM (30 min) - Test all patterns
9:30 PM - Done!
```

---

### **Pattern 1: Factory Pattern (30 min)**

**Problem:** Creating fetchers manually is repetitive.

**Solution:** Factory creates them for you.

**Create:** `src/factories/fetcher_factory.py`

```python
"""Factory for creating fetchers."""
from typing import Dict, List, Type

from src.fetchers.base_fetcher import BaseFetcher
from src.fetchers.github_trending_fetcher import GitHubTrendingFetcher
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher


class FetcherFactory:
    """
    Factory for creating fetcher instances.

    Implements Factory pattern.
    """

    # Registry of fetchers that only need (transformer, storage)
    _fetchers: Dict[str, Type[BaseFetcher]] = {
        'hackernews': HackerNewsFetcher,
        'github': GitHubTrendingFetcher,
    }

    @classmethod
    def create(
        cls,
        source_type: str,
        transformer,
        storage,
        **kwargs
    ) -> BaseFetcher:
        """
        Create fetcher by type.

        Args:
            source_type: 'hackernews', 'github', or 'rss'
            transformer: Transformer instance
            storage: Storage instance
            **kwargs: Extra args for specific fetchers (rss needs feed_url=...)

        Raises:
            ValueError: If source_type unknown, or rss is missing feed_url
        """
        # Special case FIRST: RSS needs a feed URL and isn't in the registry
        if source_type == 'rss':
            feed_url = kwargs.get('feed_url')
            if not feed_url:
                raise ValueError("RSS fetcher requires feed_url=...")
            return RSSFetcher(feed_url, transformer, storage)

        if source_type not in cls._fetchers:
            raise ValueError(
                f"Unknown fetcher type: {source_type!r}. "
                f"Available: {cls.get_available_types()}"
            )

        return cls._fetchers[source_type](transformer, storage)

    @classmethod
    def register(cls, name: str, fetcher_class: Type[BaseFetcher]) -> None:
        """
        Register new fetcher type.

        Allows extending factory without modifying it (OCP!).
        """
        cls._fetchers[name] = fetcher_class

    @classmethod
    def get_available_types(cls) -> List[str]:
        """Get list of available fetcher types."""
        return sorted(cls._fetchers.keys()) + ['rss']
```

**Usage:**

```python
# Before (manual creation):
hn_fetcher = HackerNewsFetcher(transformer, storage)
gh_fetcher = GitHubTrendingFetcher(transformer, storage)

# After (factory):
hn_fetcher = FetcherFactory.create('hackernews', transformer, storage)
gh_fetcher = FetcherFactory.create('github', transformer, storage)

# Even better - create from config:
config_sources = ['hackernews', 'github']
fetchers = [
    FetcherFactory.create(source, transformer, storage)
    for source in config_sources
]
```

---

### **Pattern 2: Strategy Pattern for Rate Limiting (30 min)**

**Problem:** Different sources need different rate limiting strategies.

**Solution:** Strategy pattern - swap rate limiting strategies.

**Create:** `src/strategies/rate_limit_strategy.py`

```python
"""Rate limiting strategies."""
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime


class RateLimitStrategy(ABC):
    """Abstract strategy for rate limiting.

    Also works as an async context manager, so a fetcher can write
    `async with self.rate_limiter:` exactly like M1's RateLimiter.
    """

    @abstractmethod
    async def acquire(self):
        """Acquire permission to make ONE request."""
        pass

    @abstractmethod
    def release(self):
        """Release permission after the request."""
        pass

    async def __aenter__(self):
        await self.acquire()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self.release()


class SemaphoreStrategy(RateLimitStrategy):
    """
    Simple semaphore-based rate limiting.

    Limits concurrent requests. (This is what M1's RateLimiter did.)
    """

    def __init__(self, max_concurrent: int = 10):
        self.semaphore = asyncio.Semaphore(max_concurrent)

    async def acquire(self):
        await self.semaphore.acquire()

    def release(self):
        self.semaphore.release()


class TokenBucketStrategy(RateLimitStrategy):
    """
    Token bucket rate limiting.

    Allows bursts but limits over time.
    """

    def __init__(self, rate: int, per: float):
        """
        Initialize token bucket.

        Args:
            rate: Number of requests
            per: Time period in seconds
        """
        self.rate = rate
        self.per = per
        self.allowance = rate
        self.last_check = datetime.now()

    async def acquire(self):
        current = datetime.now()
        time_passed = (current - self.last_check).total_seconds()
        self.last_check = current

        self.allowance += time_passed * (self.rate / self.per)
        if self.allowance > self.rate:
            self.allowance = self.rate

        if self.allowance < 1.0:
            sleep_time = (1.0 - self.allowance) * (self.per / self.rate)
            await asyncio.sleep(sleep_time)
            self.allowance = 0.0
        else:
            self.allowance -= 1.0

    def release(self):
        pass  # Not needed for token bucket
```

**Usage in fetcher.** The limit must wrap **each request**, not the whole
`fetch_articles()` call — wrapping the whole fetch in one `acquire()` would let
all 30 story requests fly at once and limit nothing. Your Evening 7
`HackerNewsFetcher` already does this per request in `_fetch_story`, so the only
change is the default strategy:

```python
# src/fetchers/hackernews_fetcher.py
from src.strategies.rate_limit_strategy import RateLimitStrategy, SemaphoreStrategy


class HackerNewsFetcher(BaseFetcher):
    def __init__(self, transformer, storage, limit: int = 30,
                 rate_limiter: RateLimitStrategy | None = None):
        super().__init__(transformer, storage)
        self.limit = limit
        # Strategy injected; default is the same semaphore behaviour as M1
        self.rate_limiter = rate_limiter or SemaphoreStrategy(10)

    async def _fetch_story(self, story_id: int):
        """Unchanged: ONE request, ONE acquire/release."""
        url = f"{self.BASE_URL}/item/{story_id}.json"
        try:
            async with self.rate_limiter:            # per request
                async with aiohttp.ClientSession() as session:
                    async with session.get(url) as response:
                        return await response.json()
        except Exception as e:
            print(f"⚠️  Failed to fetch story {story_id}: {e}")
            return None
```

(You can now delete `src/utils/rate_limiter.py` from M1, or keep it — the
strategy replaces it.)

**Flexibility:**

```python
# Use different strategies for different sources
hn_fetcher = HackerNewsFetcher(
    transformer, storage,
    rate_limiter=SemaphoreStrategy(5)  # 5 concurrent
)

gh_fetcher = GitHubTrendingFetcher(
    transformer, storage,
    rate_limiter=TokenBucketStrategy(100, 60)  # 100 per minute
)
```

---

### **Pattern 3: Template Method (Review) (30 min)**

**You already implemented this!** Let's review.

**In BaseFetcher:**

```python
class BaseFetcher(ABC):
    # Template method
    async def fetch_and_save(self) -> List[Article]:
        """
        Template method - defines algorithm skeleton.
        
        Steps:
        1. Fetch (varies by subclass)
        2. Save (same for all)
        
        Subclasses customize step 1 via fetch_articles().
        """
        # Step 1: Fetch (customizable)
        articles = await self.fetch_articles()
        
        # Step 2: Save (same for all)
        if articles:
            filename = f"{self.get_source_name()}_articles.md"
            self.storage.save(articles, filename)
        
        return articles
    
    @abstractmethod
    async def fetch_articles(self):
        """Customization point - varies by source."""
        pass
```

**This is Template Method pattern:**
- Base class defines algorithm structure
- Subclasses fill in specific steps
- Ensures consistent behavior

---

### **Step 4: Test All Patterns (30 min)**

**Create:** `tests/test_patterns.py` (all offline):

```python
"""Tests for Factory and Strategy patterns."""
import asyncio
import time

import pytest

from src.factories.fetcher_factory import FetcherFactory
from src.fetchers.hackernews_fetcher import HackerNewsFetcher
from src.fetchers.rss_fetcher import RSSFetcher
from src.storage.markdown_storage import MarkdownStorage
from src.strategies.rate_limit_strategy import SemaphoreStrategy
from src.transformers.article_transformer import ArticleTransformer


def test_factory(tmp_path):
    """Test factory pattern."""
    transformer = ArticleTransformer()
    storage = MarkdownStorage(str(tmp_path))

    fetcher = FetcherFactory.create('hackernews', transformer, storage)
    assert isinstance(fetcher, HackerNewsFetcher)
    assert fetcher.get_source_name() == 'hackernews'

    rss = FetcherFactory.create('rss', transformer, storage, feed_url="https://example.com/feed")
    assert isinstance(rss, RSSFetcher)

    with pytest.raises(ValueError):
        FetcherFactory.create('rss', transformer, storage)       # missing feed_url
    with pytest.raises(ValueError):
        FetcherFactory.create('nope', transformer, storage)      # unknown type

    types = FetcherFactory.get_available_types()
    assert {'hackernews', 'github', 'rss'} <= set(types)

    print("✅ Factory works!")


@pytest.mark.asyncio
async def test_rate_limiting():
    """Semaphore strategy allows only N requests in flight."""
    sem_strategy = SemaphoreStrategy(2)

    async def task():
        async with sem_strategy:          # context-manager form
            await asyncio.sleep(0.1)

    start = time.perf_counter()
    await asyncio.gather(*[task() for _ in range(4)])
    elapsed = time.perf_counter() - start

    # 4 tasks, 2 at a time, 0.1s each -> ~0.2s
    assert 0.2 <= elapsed < 0.4

    print("✅ Rate limiting works!")
```

**Run:**

```bash
pytest tests/test_patterns.py -v
```

---

### **Evening 10 Deliverable:**

✅ Factory pattern implemented  
✅ Strategy pattern for rate limiting  
✅ Template Method reviewed  
✅ All patterns tested  
✅ Code is extensible and maintainable  

**Design Patterns Applied!**

---

## 🌙 Evening 11: Documentation & PR

**⏰ Time:** 1 hour  
**Goal:** Document your work and create PR

### **Timeline:**

```
7:30 PM - Start
├── 7:30-8:00 PM (30 min) - Write design decisions
└── 8:00-8:30 PM (30 min) - Create PR
8:30 PM - Done!
```

---

### **Step 1: Write Design Decisions (30 min)**

**Create:** `docs/design-decisions.md`

````markdown
# Design Decisions - Milestone 2 Refactoring

## Summary

Refactored Milestone 1 codebase to follow SOLID principles and design patterns.

## Changes Made

### 1. Single Responsibility Principle

**Problem:** Fetchers had multiple responsibilities (fetch, transform, save)

**Solution:**
- Extracted `ArticleTransformer` class (responsibility: transform data)
- Extracted `MarkdownStorage` class (responsibility: save to files)
- Fetchers now only fetch (single responsibility)

**Benefit:** Changes to transformation logic don't affect fetchers

### 2. Open/Closed Principle

**Problem:** Adding new source required modifying existing code

**Solution:**
- Created `BaseFetcher` abstract base class
- All fetchers inherit from BaseFetcher
- New sources extend without modifying existing

**Proof:** Added GitHub Trending with ZERO changes to existing code

**Benefit:** New sources can be added safely, no regression risk

### 3. Liskov Substitution Principle

**Problem:** Fetchers had inconsistent interfaces

**Solution:**
- Defined clear contract in BaseFetcher
- All fetchers implement same interface
- Substitutability tests ensure compliance

**Benefit:** Any fetcher can be used anywhere BaseFetcher is expected

### 4. Interface Segregation Principle

**Problem:** Risk of fat interfaces forcing unused methods

**Solution:**
- BaseFetcher has minimal interface (3 methods)
- Nothing source-specific (auth, pagination) was added to it
- If a future source needs auth, it gets a separate small interface instead

**Benefit:** Clean, focused interfaces

### 5. Dependency Inversion Principle

**Problem:** Classes depended on concrete implementations

**Solution:**
- Created `ArticleStorage` interface
- Dependencies injected via constructors
- Code depends on abstractions

**Benefit:** Easy to test (inject mocks), easy to swap implementations

## Design Patterns Applied

### Factory Pattern

**Location:** `src/factories/fetcher_factory.py`

**Purpose:** Create fetchers without knowing concrete classes

**Usage:**
```python
fetcher = FetcherFactory.create('hackernews', transformer, storage)
```

**Benefit:** Configuration-driven fetcher creation

### Strategy Pattern

**Location:** `src/strategies/rate_limit_strategy.py`

**Purpose:** Swap rate limiting algorithms

**Usage:**
```python
fetcher = HackerNewsFetcher(
    transformer, storage,
    rate_limiter=TokenBucketStrategy(100, 60)
)
```

**Benefit:** Different strategies for different sources

### Template Method Pattern

**Location:** `src/fetchers/base_fetcher.py` (fetch_and_save method)

**Purpose:** Define algorithm skeleton, allow customization

**Benefit:** Consistent behavior across all fetchers

## Metrics

### Before Refactoring
- Classes: 2 (HackerNewsFetcher, RSSFetcher)
- Responsibilities per class: ~3
- Extensibility: Requires modifying existing code
- Testability: Hard (concrete dependencies)

### After Refactoring
- Classes: 8 (fetchers, transformer, storage, factory)
- Responsibilities per class: 1
- Extensibility: Add new sources with zero existing code changes
- Testability: Easy (dependency injection, mocks)

## Trade-offs

### More Classes
- **Con:** More files to navigate
- **Pro:** Each class is simple and focused

### More Abstraction
- **Con:** Slightly more complex for beginners
- **Pro:** Much easier to maintain and extend

### Dependency Injection
- **Con:** More setup code
- **Pro:** Much easier to test

## Lessons Learned

1. **SRP makes code easier to change** - When file format needs to change, only touch MarkdownStorage
2. **OCP proven by GitHub addition** - Added complete new source with zero risk
3. **DIP makes testing easy** - Can test orchestrator without real HTTP calls
4. **Design patterns solve real problems** - Not just theory, actually useful

## Next Steps

These patterns will be used in upcoming milestones:
- Milestone 3: Agents will use DIP
- Milestone 4: MCP servers will use Factory pattern
- Milestone 5: Evaluation will benefit from SRP

---

*Last updated: [Your date]*
*By: [Your name]*
````

---

### **Step 2: Create PR (30 min)**

**Create PR description:**

````markdown
# Milestone 2: SOLID Refactoring

## Summary

Refactored Milestone 1 codebase to follow SOLID principles and design patterns.

## Changes

### SOLID Principles Applied

✅ **Single Responsibility Principle**
- Extracted ArticleTransformer (one responsibility: transform)
- Extracted MarkdownStorage (one responsibility: save)
- Fetchers now only fetch

✅ **Open/Closed Principle**
- Created BaseFetcher abstract class
- Added GitHub Trending with **zero changes** to existing code 🎯

✅ **Liskov Substitution Principle**
- All fetchers implement same contract
- Substitutability tests passing

✅ **Interface Segregation Principle**
- BaseFetcher has minimal interface (3 methods)
- Nothing source-specific added to the base

✅ **Dependency Inversion Principle**
- Dependencies injected via constructors
- Code depends on abstractions (ArticleStorage, BaseFetcher)

### Design Patterns Implemented

✅ **Factory Pattern** - FetcherFactory for creating fetchers  
✅ **Strategy Pattern** - RateLimitStrategy for different algorithms  
✅ **Template Method** - BaseFetcher.fetch_and_save()  

## Proof of Open/Closed Principle

GitHub Trending source added in commit [hash]. That commit **adds**
`github_trending_fetcher.py` and registers it in the orchestrator/factory, and
**modifies none** of the existing fetchers, transformer, or storage.

(Later commits do touch `markdown_storage.py` and `hackernews_fetcher.py` — for
the storage interface and the rate-limit strategy — not to add GitHub.)

## Milestone 1 Behaviour Preserved

- HackerNews stories still fetched concurrently (`asyncio.gather`) ✅
- `feedparser.parse` still runs off the event loop ✅
- `test_fetch_concurrent` still in the suite and passing ✅

## Testing

- All existing tests still pass (`pytest`, offline) ✅
- New substitutability tests added ✅
- Mock-based tests using DI ✅
- Coverage maintained at 60%+ ✅

## Files Changed

**Added:**
- src/fetchers/base_fetcher.py (Abstract base class)
- src/fetchers/github_trending_fetcher.py (New source)
- src/transformers/article_transformer.py (Extracted)
- src/storage/base_storage.py (Interface)
- src/storage/markdown_storage.py (Refactored)
- src/factories/fetcher_factory.py (Factory)
- src/strategies/rate_limit_strategy.py (Strategy)
- tests/test_substitutability.py (LSP tests)
- tests/test_patterns.py (Factory + Strategy tests)
- docs/design-decisions.md (Documentation)

**Modified:**
- src/fetchers/hackernews_fetcher.py (Now extends BaseFetcher; rate-limit strategy injected)
- src/fetchers/rss_fetcher.py (Now extends BaseFetcher)
- src/storage/markdown_storage.py (Now implements ArticleStorage)
- tests/test_hackernews_fetcher.py (New constructor; concurrency test kept)
- src/orchestration/orchestrator.py (Uses DI)
- src/main.py (Sets up DI)

## How to Review

1. **Check SOLID compliance:**
   - Each class has single responsibility
   - GitHub added without modifying existing
   - Tests use mocks (DIP working)

2. **Run tests:**
   ```bash
   pytest tests/ -v
   # All should pass
   ```

3. **Try adding new source:**
   - Should be able to create new fetcher
   - Without touching existing code
   - Just extend BaseFetcher

4. **Check design decisions doc:**
   - Read docs/design-decisions.md
   - Verify reasoning is sound

## Checklist

- [x] All 5 SOLID principles applied
- [x] 3 design patterns implemented
- [x] GitHub Trending added without modifying existing code
- [x] Milestone 1 behaviour preserved (`test_fetch_concurrent` passes; RSS parse off the loop)
- [x] All tests passing
- [x] Design decisions documented
- [x] Code follows style guide
- [x] Ready for Checkpoint 2 review

## Questions for the Grader / Facilitator

1. Is the abstraction level appropriate?
2. Are there any remaining SOLID violations?
3. Is dependency injection clear?
4. Should we add more design patterns?

---

**Time spent:** ~8-10 hours over 5-6 evenings  
**Ready for:** Checkpoint 2 review  
**Next milestone:** First Agent with Tools
````

**Push and open the PR (in your fork):**

```bash
git add .
git commit -m "feat: refactor with SOLID principles and design patterns"
git push -u origin feature/milestone-2-solid
```

On GitHub, in **your fork**: *New pull request*, **base:
`feature/milestone-1-async-fetcher`** (not `main`), compare:
`feature/milestone-2-solid`. If the diff shows your M1 work too, the base is
wrong. Paste the description above, open the PR, add the link to the Cohort Tracker Excel — that is the submission. (Details: [`git-workflow.md`](git-workflow.md).)

**Review is non-blocking:** start Milestone 3 now, branching from `feature/milestone-2-solid` (not `main`). Want feedback sooner? Message your facilitator on Teams.

---

### **Evening 11 Deliverable:**

✅ Design decisions documented  
✅ PR description complete  
✅ PR submitted for review  
✅ Checkpoint 2 ready!  

---

## 🎉 Milestone 2 Complete!

### **What You Accomplished This Week:**

✅ Applied all 5 SOLID principles to real code  
✅ Implemented 3 design patterns  
✅ Refactored working code to be professional-grade  
✅ **Proved extensibility** by adding GitHub with zero changes  
✅ Made code highly testable with dependency injection  
✅ Documented design decisions  

### **Skills Gained:**

**Software Design (18 skills):**
1-5. All 5 SOLID principles  
6-8. Factory, Strategy, Template Method patterns  
9-11. Code smell identification, refactoring techniques  
12-14. Dependency injection, interface design  
15-16. Substitutability testing, mock-based testing  
17-18. Design documentation, technical writing  

### **Code Quality:**

**Before:** Works, but coupled and hard to extend  
**After:** Professional-grade, extensible, testable  

**Proof:** GitHub Trending added with **zero changes** to existing code! 🎯

---

## 📝 Checkpoint 2: PR Review

**Your PR will be reviewed for:**

✅ **Milestone 1 Behaviour Preserved**
- HackerNews stories still fetched concurrently (`test_fetch_concurrent` passes)
- RSS parsing still runs off the event loop
- Rate limit still applied per request

✅ **SOLID Compliance**
- Each class single responsibility
- Open/Closed proven (GitHub added cleanly)
- Substitutability tests pass
- Interfaces focused (BaseFetcher has 3 methods)
- Dependencies injected

✅ **Design Patterns**
- Factory correctly implemented
- Strategy pattern working
- Template Method clear

✅ **Code Quality**
- Clean, readable code
- Proper abstractions
- Good naming
- Tests passing

✅ **Documentation**
- Design decisions explained
- Patterns justified
- Trade-offs discussed

**Grading:** automatic, against the Checkpoint 2 rubric, before your next check-in meeting; feedback arrives as a comment on your PR from your facilitator (it doesn't block you — keep going)

**See:** [Checkpoint 2 Rubric](../rubrics/checkpoint-2-rubric.md)

---

## ➡️ Next Steps

**As soon as your PR is submitted** (don't wait for the review):

Proceed to [Milestone 3: First Agent with Tools](milestone-3-first-agent.md).
Its Step 0 creates the M3 branch **from `feature/milestone-2-solid`**.

You'll build your first AI agent using the clean architecture you just created!

**Time:** 4-5 evenings (8-10 hours)

**What you'll learn:**
- AI agent architecture
- LiteLLM integration (provider-agnostic LLM access)
- Prompt engineering
- Function calling / tool use

**Get some rest!** You earned it. Week 3 starts tomorrow! 🚀

---

**Questions?** Ask in the Orientation Teams event channel

**Milestone 2 Complete** ✅  
**Time Spent:** 8-10 hours over 5-6 evenings  
**Next:** Milestone 3 (Week 3)
