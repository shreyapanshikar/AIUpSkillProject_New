# Milestone 0: Local Setup & Architecture

**⏰ Time Commitment:** 1 evening (1-2 hours)  
**When:** Day 1  
**Prerequisites:** None  
**Last updated:** 2026-11-13  
**Next Milestone:** [Milestone 1: Async News Fetcher](milestone-1-async-fetcher.md)

---

> ## ⚠️ Do this the day you are enrolled, not on Day 1
>
> **Put in two requests at https://rex.blend360.ai/ now:** GitHub organization
> access (Task 1) and a company API key (Task 3). Both are approved by hand and
> can take several days. If you wait until Day 1 you will reach the first LLM
> milestone without a key.
>
> **New to the terminal, git, or Python installs?** Do
> [`before-day-1.md`](before-day-1.md) first. It installs the tools this page
> assumes and shows every git command here as a GitHub Desktop click.

> ## ✋ Write your own code: no agentic coding
>
> Every line of milestone code must be written by you, by hand. Do not use AI
> coding agents or assistants (Claude Code, Cursor, GitHub Copilot, Cortex Code,
> ChatGPT and similar) to write or edit your code. Grading
> checks commits and the repo for agent traces; a milestone that used them fails
> and is redone from scratch. Full rule:
> [README, "Write your own code"](../../README.md#write-your-own-code-no-agentic-coding).

---

## 🎯 Learning Objectives

By the end of this evening, you will:
- Have a fully configured local development environment
- Understand the project architecture
- Run your first "hello world" test
- Be ready to start coding tomorrow

**This is NOT a coding milestone** - just setup so you can hit the ground running!

---

## 📋 Your Evening Timeline (1-2 hours)

```
7:30 PM - Start
├── 7:30-7:45 PM (15 min) - Fork + clone your repo & read README
├── 7:45-8:00 PM (15 min) - Create venv & install dependencies
├── 8:00-8:10 PM (10 min) - Confirm your LLM API key arrived (requested earlier)
├── 8:10-8:20 PM (10 min) - Configure .env file
├── 8:20-8:30 PM (10 min) - Run automated verification
├── 8:30-8:50 PM (20 min) - Read architecture overview
└── 8:50-9:00 PM (10 min) - Read the git workflow + submit your repo link
9:00 PM - Done! ✅
```

**No coding tonight** - save your energy for tomorrow!

---

## ✅ Task 1: Fork, Clone & Explore (15 minutes)

### **Git and GitHub in nine words**

You will meet these terms in the next hour. If they are all familiar, skip to
Step 1.

| Term | What it means in this course |
|---|---|
| **Git** | The tool on your laptop that records changes to files, so you can see history and go back. |
| **GitHub** | The website that hosts copies of git repositories and runs pull requests and reviews. |
| **Repository (repo)** | A project folder whose history git tracks. `AIUpskillProject` is one. |
| **Clone** | Copy a repo from GitHub to your laptop. |
| **Fork** | Your own copy of someone else's repo, *on GitHub*, under your account. You can push to it; you can't push to theirs. |
| **Remote / `origin`** | The GitHub copy your laptop pushes to. For you that is **your fork**. |
| **Upstream** | The repo a fork was copied from: Blend's repo. You will **not** add it as a remote, on purpose. Your fork stays frozen for the cohort so it records exactly the instructions you followed. |
| **Branch** | A named line of work inside a repo. You will make one per milestone. |
| **Pull request (PR)** | "Please merge this branch into that one", with a review attached. One per milestone. |

The commands for all of this are in [`git-workflow.md`](git-workflow.md), which
you read in Task 7. Never used git at all? GitHub's
[Hello World guide](https://docs.github.com/en/get-started/using-github/hello-world)
takes 20 minutes and covers every term above.

### **Where your work lives**

All of your work lives in **your own fork**. That is where you push branches and
open PRs, and it is where your facilitator and the grader look. Nothing is ever pushed to the Blend repo.

### **Step 1: Fork the repository**

The repo belongs to the **BLEND360** GitHub organization. You need access to it
before the Fork button exists for you:

- **Request access** at https://rex.blend360.ai/ (New request → GitHub access,
  or the closest option), with your GitHub username. Approved by hand; do it the
  day you are enrolled.
- **Get an error or a 404 when you open the repo, even after approval?** The
  organization signs you in through Microsoft 365. Go to **office.com → All apps**
  (the same page where OpenAir and Workday live), launch **GitHub** from there,
  then open the repo link again.

1. Open https://github.com/BLEND360/AIUpskillProject in your browser
2. Click **Fork** (top right) → **Create fork** under your own GitHub account

### **Step 2: Clone YOUR fork**

```bash
# Clone to your preferred location
cd ~/projects  # or wherever you keep code
git clone https://github.com/<your-github-username>/AIUpskillProject.git
cd AIUpskillProject

# Check: both lines should show YOUR username, not BLEND360
git remote -v
```

> **Using GitHub Desktop instead of the commands above?** On your fork's page,
> **Code → Open with GitHub Desktop**. When Desktop asks **"How are you planning
> to use this fork?"**, choose **"For my own purposes."** The other option points
> your branches and PRs at Blend's repo. Picked wrong? Repository → Repository
> settings → Fork behavior. Full click-by-click in [`before-day-1.md`](before-day-1.md), section 3.
>
> **Forking disabled for you?** Create an empty repo named `AIUpskillProject`
> under your account, then from the cloned Blend repo run
> `git remote set-url origin https://github.com/<you>/AIUpskillProject.git`
> and `git push -u origin main`.

**Do not pull curriculum updates into your fork during the cohort.** The `docs/`
folder in your fork is the frozen copy of the instructions you followed, and that
is what you are reviewed against (check `CURRICULUM_VERSION` if anyone asks).

### **Step 3: Explore the structure**

```bash
# Take a quick look around
ls -la

# You should see:
# - src/          # Your code goes here
# - tests/        # Your tests go here
# - docs/         # Documentation and milestones
# - data/         # Output files (created automatically)
# - requirements.txt
# - README.md
# - .env.example
```

### **Step 4: Read the README**

```bash
# Open in your editor
code .  # VS Code (works on macOS, Windows, Linux)
# or open the folder from your editor's File menu
```

Read `README.md` for 5 minutes - get the big picture.

**Time check:** ✅ Should be ~7:45 PM (15 min used)

---

## ✅ Task 2: Create Virtual Environment (15 minutes)

### **Why virtual environments?**
Isolates project dependencies from system Python. Essential for clean development.

### **Step 1 (Windows only): Turn on Python's UTF-8 mode**

Every script in this course prints emoji (📰 ✅ 🔧). Out of the box, Python on
Windows can't always print them: it works in a plain terminal, but as soon as
something else captures the output (the VS Code output pane, pytest, saving to
a file) the script crashes with `UnicodeEncodeError`. The one-time fix is to
tell Python to always use UTF-8, the character set that includes emoji. Do it **before** creating the venv so
you only have to relaunch once:

```powershell
setx PYTHONUTF8 1
```

`setx` only reaches programs started *after* it runs. **Quit VS Code completely
(every window) and close every terminal, then relaunch from the Start menu.**
Opening a new integrated terminal inside an already-running VS Code is not
enough; it inherits the editor's old environment. Then confirm:

```bash
python -c "import sys; print(sys.flags.utf8_mode)"
# Should print: 1
```

macOS and Linux terminals are already UTF-8; skip this step.

### **Step 2: Create venv**

```bash
# Create virtual environment
python3.11 -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate

# On Windows (PowerShell or Command Prompt):
venv\Scripts\activate

# On Windows (Git Bash, including "Open in Git Bash" from GitHub Desktop):
source venv/Scripts/activate

# You should see (venv) in your terminal prompt
```

Git Bash is the odd one out: `Scripts` like Windows, but forward slashes and
`source` like macOS. The other two lines fail there, so check which shell you
are in before copying.

### **Step 3: Upgrade pip**

```bash
pip install --upgrade pip
```

### **Step 4: Install dependencies**

```bash
# Install all project dependencies
pip install -r requirements.txt

# This installs everything for all five milestones:
# - aiohttp (async HTTP), feedparser + python-dateutil (RSS parsing)
# - beautifulsoup4 (HTML scraping for GitHub Trending in M2)
# - litellm (LLM provider abstraction — Anthropic / OpenAI / Gemini / etc.)
# - mcp (Model Context Protocol) + aiosqlite (async SQLite) for M4
# - pytest, pytest-asyncio, pytest-cov (testing)
# - ruff (formatting + linting in one tool)
# - python-dotenv (load .env)

# Should take 2-3 minutes
```

### **Step 5: Verify installation**

```bash
# Check Python version
python --version
# Should show: Python 3.11.x or higher

# Check key packages
python -c "import aiohttp; import feedparser; print('✅ Core packages installed')"
```

**Time check:** ✅ Should be ~8:00 PM (30 min used)

---

## ✅ Task 3: Get an LLM API Key (10 minutes, but request it days early)

The curriculum uses **LiteLLM** as an LLM provider abstraction. You only need
**one** key. The default model is `claude-haiku-4-5-20251001` (Anthropic Claude
Haiku 4.5); the whole curriculum costs roughly $1.50 at typical usage.

### **Cohort participants: request a company key (do this first)**

Blend issues Claude and OpenAI keys through the internal request portal. The
requests are processed **by hand**, so they can take a few days.

1. Go to https://rex.blend360.ai/
2. **New request → New API Key**
3. Provider: **Anthropic (Claude)** (recommended; OpenAI also works)
4. Purpose: "AI Upskill Project, Cohort [X]"
5. Submit, then watch for the key in the portal / your email

Use the default `LITELLM_MODEL=claude-haiku-4-5-20251001` in your `.env`
(Task 4). If you were issued an OpenAI key instead, use `gpt-4o-mini` and
`OPENAI_API_KEY`.

**Key hasn't arrived by Day 1?** Ping your facilitator in the Orientation Teams event channel with your request
date. You can finish Milestone 1 without a key (it makes no LLM calls); only the
final verification step in Task 5 needs it.

### **Not a cohort participant (self-study)?**

Only if you are doing this outside a Blend cohort, sign up for a personal key:

| Provider | Model string | Signup | Notes |
|----------|--------------|--------|-------|
| Anthropic | `claude-haiku-4-5-20251001` | https://console.anthropic.com/ | New accounts get $5 trial credit. |
| OpenAI | `gpt-4o-mini` | https://platform.openai.com/ | Requires credit card. Cheap. |
| Google Gemini | `gemini/gemini-2.0-flash` | https://ai.google.dev/ | Free tier (60 RPM, no token cap). |

**Save your key** — you'll paste it into `.env` in the next task.

**Time check:** ✅ Should be ~8:10 PM (40 min used)

---

## ✅ Task 4: Configure Environment (10 minutes)

### **Step 1: Copy environment template**

```bash
# Copy the example file
cp .env.example .env

# Open .env in your editor
code .env  # or your editor
```

### **Step 2: Add your API key**

Edit `.env`. The file ships pre-configured for Claude Haiku — if you picked
that provider in Task 3, just paste your Anthropic key:

```bash
# .env file

# Model the curriculum points at (default is Claude Haiku 4.5).
LITELLM_MODEL=claude-haiku-4-5-20251001

# Paste the Anthropic key you copied in Task 3.
ANTHROPIC_API_KEY=sk-ant-your_key_here
# OPENAI_API_KEY=
# GEMINI_API_KEY=

# Fine as default
LOG_LEVEL=INFO
```

If you picked OpenAI or Gemini instead, change `LITELLM_MODEL` to the model
string from Task 3's alternatives table and uncomment/fill the matching key.

### **Step 3: Verify .env is ignored**

```bash
# Check .gitignore
cat .gitignore | grep .env

# Should see:
# .env
# .env.local

# This means your API keys won't be committed to git ✅
```

**IMPORTANT:** Never commit `.env` to git! Your keys are secrets.

**Time check:** ✅ Should be ~8:20 PM (50 min used)

---

## ✅ Task 5: Run Verification (10 minutes)

### **Step 1: Run automated verification script**

```bash
# Run verification
python scripts/verify_setup.py

# This checks:
# ✅ Python version
# ✅ Virtual environment active
# ✅ Console encoding (Windows only: Python UTF-8 mode on)
# ✅ Dependencies installed
# ✅ API key configured
# ✅ Directory structure
# ✅ Import paths work
# ✅ LiteLLM can reach the configured model (real network call)
```

### **Expected output:**

```
🔍 Verifying AI Upskill Project setup...

✅ Python version: 3.11.5
✅ Virtual environment: Active
✅ Dependencies: All installed
✅ API keys: Configured
✅ Project structure: Valid
✅ Import paths: Working
✅ LiteLLM (claude-haiku-4-5-20251001): Working

🎉 Setup complete! Ready to start Milestone 1.

Next steps:
1. Read docs/architecture/overview.md
2. Start Milestone 1 tomorrow
3. Questions? Post in the Orientation Teams event channel
```

### **If you see errors:**

**Python version wrong:**
```bash
# Install Python 3.11+ from python.org
# Then recreate venv with correct version
```

**Missing dependencies:**
```bash
pip install -r requirements.txt
```

**Console encoding: Python UTF-8 mode is off (Windows):**
```powershell
setx PYTHONUTF8 1
# Then quit VS Code completely and close every terminal, relaunch,
# re-activate the venv, and run the script again. (Task 2, Step 1)
```

**API key not found:**
```bash
# Check .env file has your provider key set:
#   ANTHROPIC_API_KEY=sk-ant-...  (or OPENAI_API_KEY / GEMINI_API_KEY)
# No quotes needed around the key
# No spaces around =
# LITELLM_MODEL must match the provider whose key you set
```

**Time check:** ✅ Should be ~8:30 PM (60 min used)

---

## ✅ Task 6: Read Architecture (20 minutes)

### **Step 1: Open architecture doc**

```bash
# Open in your editor (or view it on GitHub in your fork)
code docs/architecture/overview.md
```

### **Step 2: Read and understand**

**Focus on these sections (20 min):**

1. **System Overview (5 min)**
   - What you're building
   - Why this architecture
   - Main components

2. **Data Flow (5 min)**
   - How data moves through system
   - Markdown files as context
   - Why this approach

3. **Technology Stack (5 min)**
   - Python + async/await
   - LiteLLM for LLM access (provider-agnostic)
   - MCP for tools
   - SQLite for data

4. **Week-by-week preview (5 min)**
   - What you build each week
   - How it all connects
   - Final deliverable

**Don't code anything** - just read and understand the big picture.

### **Key Concepts to Grasp:**

**1. Everything runs locally**
- No servers to deploy
- No cloud setup
- All on your laptop

**2. Markdown as context**
- Agents communicate via markdown files
- Human-readable
- Git-friendly
- Easy to debug

**3. Progressive complexity**
- Week 1: Async basics
- Week 2: Clean code
- Week 3: AI agents
- Week 4: MCP + multi-agent
- Week 5: Quality

**Time check:** ✅ Should be ~8:50 PM (80 min used)

---

## ✅ Task 7: Read the Git Workflow & Submit Your Repo Link (10 minutes)

### **Step 1: Read [`git-workflow.md`](git-workflow.md) (5 min)**

It explains the one loop you will repeat for every milestone: create a branch from
the previous milestone's branch, push to your fork, open a PR in your fork, submit
the link. Skim it now; each milestone links back to the exact commands.

The short version:

- One branch per milestone, each created **from the previous milestone's branch**
- Each PR targets the previous milestone's branch (M1 targets `main`)
- Reviews **never block you**: submit the PR, then start the next milestone

### **Step 2: Submit your fork link (5 min)**

This is how your facilitator and the grader find your work. **Milestone 0 is not
complete until you have done this.**

1. Copy your fork's URL: `https://github.com/<your-github-username>/AIUpskillProject`
2. Open the **Cohort Tracker Excel** (the link is in the orientation deck) and paste the
   URL into the "Repo" column of **your row**. This is the official submission.
3. Post in the Orientation Teams event channel: "M0 done, repo: <link>" (so a facilitator can confirm it)

From Milestone 1 on, you will add **one PR link per milestone** to the same row of
the tracker. No link in the tracker = not submitted.

**Time check:** ✅ Should be ~9:00 PM (90 min used)

---

## 🎉 Milestone 0 Complete!

### **What You Accomplished:**

✅ Your own fork, cloned locally  
✅ Development environment ready  
✅ Dependencies installed  
✅ API key configured  
✅ Verification passed  
✅ Architecture understood  
✅ Repo link submitted to the Cohort Tracker Excel  

### **Your Laptop Now Has:**

```
AIUpskillProject/
├── venv/                    # Your isolated environment ✅
├── .env                     # Your API key (secret) ✅
├── src/                     # Ready for your code
├── tests/                   # Ready for your tests
└── data/                    # Will be created automatically
```

### **Ready for Tomorrow:**

Tomorrow evening (Milestone 1, Day 1), you'll write your first async code!

---

## 📚 Optional Reading (Weekend/Extra Time)

If you finish early or want to prepare for Week 1:

**Async Python Primer:**
- https://realpython.com/async-io-python/
- 20 minutes, excellent introduction

**Markdown Guide:**
- https://www.markdownguide.org/basic-syntax/
- 10 minutes, quick reference

**Git & GitHub, from zero:**
- https://docs.github.com/en/get-started/using-github/hello-world
- 20 minutes; creates a throwaway repo, branch and pull request in the browser
- Then https://docs.github.com/en/get-started/using-git/about-git for the
  command-line side (10 minutes)

**Don't code yet!** Just read if you have extra time.

---

## ❓ Troubleshooting

### **"Python 3.11 not found"**

**Solution:**
```bash
# Install from python.org
# Then:
python3.11 -m venv venv
```

### **"pip install fails"**

**Solution:**
```bash
# Upgrade pip first
pip install --upgrade pip

# Then retry
pip install -r requirements.txt
```

### **"API key not working"**

**Solution:**
```bash
# Check .env format:
ANTHROPIC_API_KEY=sk-ant-abc123  # No quotes, no spaces around =

# Test the key directly with LiteLLM:
python -c "from litellm import completion; print(completion(model='claude-haiku-4-5-20251001', messages=[{'role':'user','content':'hi'}]).choices[0].message.content)"

# Should print a response.
```

### **"UnicodeEncodeError: 'charmap' codec can't encode character"**
Windows only. Python tried to print an emoji but wasn't set to UTF-8. Run
`setx PYTHONUTF8 1`, quit VS Code completely and close every terminal, relaunch,
re-activate the venv (Task 2, Step 1).

### **"Import errors"**

**Solution:**
```bash
# Make sure venv is activated
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows PowerShell / Command Prompt
source venv/Scripts/activate  # Windows Git Bash

# You should see (venv) in prompt

# Verify Python points into your venv
which python   # macOS/Linux: .../venv/bin/python
where python   # Windows:     ...\venv\Scripts\python.exe (first line)
```

### **Still stuck?**

Ask in the Orientation Teams event channel

Include:
- Your OS (Mac/Windows/Linux)
- Python version: `python --version`
- Error message (full text)

---

## 📝 Checkpoint Questions

Before moving to Milestone 1, verify you understand:

**Q: Where does your code live?**  
A: `src/` directory

**Q: Where are your API keys?**  
A: `.env` file (never commit this!)

**Q: What database will you use?**  
A: SQLite (local file, no server needed)

**Q: Where will articles be saved?**  
A: `data/articles/` as markdown files

**Q: Do you need to deploy to cloud?**  
A: NO! Everything runs on your laptop

**Q: Where do you push your code and open PRs?**  
A: Your own fork, never the Blend repo

**Q: How do you run a module that lives under `src/`?**  
A: From the repo root, always `python -m src.package.module` (dots, no `.py`).
`python src/package/module.py` fails with `No module named 'src'` — on every OS,
and most visibly on Windows.

**Q: Which branch does Milestone 2 start from?**  
A: The Milestone 1 branch (not `main`). See [`git-workflow.md`](git-workflow.md)

If you can answer these, you're ready! ✅

---

## ➡️ Next Steps

**Tomorrow Evening (Day 2):**

Start [Milestone 1: Async News Fetcher](milestone-1-async-fetcher.md)

You'll build your first async code - a HackerNews fetcher!

**Time required:** 1.5-2 hours

**What you'll learn:**
- async/await basics
- HTTP requests with aiohttp
- File I/O
- Basic testing

See you tomorrow! 🚀

---

## 🎯 Success Criteria

- [ ] GitHub org access requested at rex (and granted, or you could not have forked)
- [ ] Forked the repo and cloned **your fork** (`git remote -v` shows your username)
- [ ] Virtual environment created and activated
- [ ] (Windows) `PYTHONUTF8=1` set, then VS Code and all terminals relaunched
- [ ] All dependencies installed
- [ ] Company API key requested (and configured in .env once it arrives)
- [ ] Verification script passes
- [ ] Architecture document read
- [ ] Git workflow page read
- [ ] **Fork link submitted** to the Cohort Tracker Excel (link in the orientation deck) and posted in the Orientation Teams event channel
- [ ] Ready to code tomorrow

**All checked?** You're done for tonight! Get some rest. 😴

---

**Questions?** Ask in the Orientation Teams event channel

**Milestone 0 Complete** ✅  
**Time Spent:** 1-2 hours  
**Next:** Milestone 1 (Tomorrow evening)
