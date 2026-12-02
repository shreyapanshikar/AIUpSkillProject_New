# Before Day 1: Setting Up Your Laptop

**Who this is for:** anyone who has never opened a terminal, used git, or installed
Python. Already have your own setup? See "Already set up?" below; you can probably
skip this whole document.
**Time:** 60–90 minutes, depending on your laptop and your internet connection.
**When:** the week before orientation. Installers fail in boring ways and you want
time to ask for help before Day 1. **Day one of that week:** put in both requests
at https://rex.blend360.ai/ (GitHub organization access, and a company API key,
see Milestone 0 Task 3); both are approved by hand.
**Help:** the Orientation Teams event channel. Section 8 says what to include.

By the end you will have four tools installed and tested, and you will know the
dozen terminal commands this course uses. Milestone 0 then takes you from there to
a working project in one evening.

### Already set up? Skip this milestone

The tools below are recommendations, not requirements. If you already have a
working setup you are comfortable with, keep it and go straight to
[Milestone 0](milestone-0-setup.md). You can skip this document if all of these
are true:

- [ ] **GitHub account with BLEND360 access**: you can see the **Fork** button on
      https://github.com/BLEND360/AIUpskillProject (request access at
      https://rex.blend360.ai/ if not; this step is **not** skippable)
- [ ] **Company API key requested** at https://rex.blend360.ai/ (Milestone 0 Task 3;
      also not skippable, as it is approved by hand)
- [ ] **A git workflow you know**: command-line git, GitHub Desktop, your IDE's git
      panel, or anything else that can clone a fork, branch, commit, push and open a
      pull request with a chosen base branch
- [ ] **A code editor or IDE** with Python support (VS Code, PyCharm, Cursor, etc.)
- [ ] **Python 3.11 or newer**: `python --version` (or `python3 --version`)
- [ ] **A Unix-style shell** (bash or zsh). On Windows that means Git Bash or WSL;
      the course's commands are not written for PowerShell or Command Prompt
- [ ] **Comfort in the terminal**: `pwd`, `ls`, `cd`, `Ctrl+C`, and running
      `python -m …` from the repo root

Using different tools from the ones here is fine; just translate the GitHub
Desktop and VS Code instructions in later milestones to your own. Windows users
should still read section 6 (Windows-only gotchas), especially the UTF-8 fix.

---

## 0. What you are installing, and why

| Tool | What it is | Why the course needs it |
|---|---|---|
| **Python 3.11+** | The programming language everything in this course is written in | Runs your code |
| **A terminal** (Git Bash on Windows, Terminal on Mac) | A window where you type commands instead of clicking | Every milestone has commands to run: tests, the pipeline, setup checks |
| **GitHub Desktop** | A point-and-click app for git | Saves versions of your work and sends them to GitHub without memorising git commands |
| **VS Code** | A text editor built for code | Where you write and read Python, with a terminal built in |

Git and GitHub themselves are explained in Milestone 0, Task 1. For now: **git**
tracks versions of your files on your laptop, **GitHub** is the website that stores
a copy, and **GitHub Desktop** is the app that moves work between the two.

---

## 1. Install checklist

Work top to bottom. Each row says how to confirm it worked.

| # | Install | Windows | Mac | Confirm |
|---|---|---|---|---|
| 1 | **GitHub account + BLEND360 access** | [github.com/signup](https://github.com/signup) with your work email. Then request access to the BLEND360 GitHub organization at https://rex.blend360.ai/ with that username. Approved by hand; do it first. | same | You can open https://github.com/BLEND360/AIUpskillProject and see a **Fork** button. Error or 404 even after approval? Launch GitHub from **office.com → All apps** (where OpenAir and Workday are) and try again; the org signs you in through Microsoft 365. |
| 2 | **Python 3.11 or newer** | [python.org/downloads](https://www.python.org/downloads/). On the first installer screen **tick "Add python.exe to PATH"**. | Same site, `.pkg` installer. Or skip if `python3 --version` already says 3.11+. | In a new terminal: `python --version` (Mac: `python3 --version`) prints `3.11` or higher |
| 3 | **Git for Windows** (gives you Git Bash) | [gitforwindows.org](https://gitforwindows.org/). Keep the defaults, except: on the "Select Components" screen **tick "Add a Git Bash Profile to Windows Terminal"**. | Not needed. Terminal is built in. If a command ever says `xcode-select`, run `xcode-select --install` and wait for it to finish. | Windows: Start menu has **Git Bash**. |
| 4 | **GitHub Desktop** | [desktop.github.com](https://desktop.github.com/) | same | Opens and lets you sign in with the account from row 1 |
| 5 | **VS Code** | [code.visualstudio.com](https://code.visualstudio.com/), defaults | Same site. Drag the app into Applications. | Opens. Section 4 adds the Python extension. |
| 6 | **Windows Terminal** (Windows 10 only) | Microsoft Store → search "Windows Terminal" → Get. Windows 11 has it already. | n/a | Start menu has **Terminal** |

`python --version` or `git --version` says "command not found" right after installing?
Close every terminal window and open a new one. Installers only reach windows
opened after they finish. On Windows, if `python` opens the Microsoft Store
instead, see section 6.

**Git for Windows installer: the two screens that matter.** On the first screen,
untick **"Only show new options"** so the full list appears. On the "Select
Components" screen, tick **"Add a Git Bash Profile to Windows Terminal"**. Defaults
everywhere else.

![Git for Windows installer, first screen, with "Only show new options" unticked](../images/before-day-1/git-installer-show-all-options.png)

![Git for Windows "Select Components" screen with "Add a Git Bash Profile to Windows Terminal" ticked](../images/before-day-1/git-installer-git-bash-profile.png)

**Mac, VS Code:** the download is a zip. Drag **Visual Studio Code.app** out of
Downloads into **Applications** before you open it, or macOS will nag you every time.

![Finder window with an arrow from Visual Studio Code.app to the Applications folder](../images/before-day-1/mac-drag-vscode-to-applications.png)

---

## 2. Your terminal

### Windows: use Git Bash, and make it the default

The course's commands are written for a Unix-style shell. Git Bash is one, and it
comes with Git for Windows. PowerShell and Command Prompt use different commands
and, in PowerShell's case, refuse to run the environment-activation script until
you change a security setting. Use Git Bash and none of that comes up.

Make it the default in both places you will open terminals:

- **Windows Terminal:** open Terminal → the ˅ arrow next to the + tab → **Settings**
  → **Default profile** → choose **Git Bash** → Save. New tabs now open Git Bash.

  ![Windows Terminal with the tab dropdown open and Settings highlighted](../images/before-day-1/windows-terminal-open-settings.png)

  ![Windows Terminal Settings, Startup page, Default profile dropdown showing Git Bash](../images/before-day-1/windows-terminal-default-profile.png)

- **VS Code:** `Ctrl+Shift+P` → type `Terminal: Select Default Profile` → choose
  **Git Bash**.

Confirm: open a new terminal. The prompt ends in a `$` and `echo $SHELL` prints
something ending in `bash`.

### Mac: the Terminal app

Already installed: Finder → Applications → Utilities → Terminal, or Spotlight
(`Cmd+Space`) and type "Terminal". VS Code's built-in terminal is the same thing.
Nothing to configure.

### The twelve commands you need

| You want to | Type | Notes |
|---|---|---|
| See which folder you are in | `pwd` | "print working directory". Run this whenever a command fails; you are probably in the wrong folder. |
| List what is in this folder | `ls` | `ls -a` includes hidden files like `.env` |
| Move into a folder | `cd foldername` | `cd ..` goes up one level. `cd ~` goes to your home folder. |
| Finish typing a name for you | press `Tab` | Type the first few letters of a folder or file, press Tab. Saves typos. |
| Re-run something you typed before | press `↑` | Walks back through earlier commands |
| Stop a running program | `Ctrl+C` | Works on both Windows and Mac. If a program seems stuck, this is the fix. |
| Clear the screen | `clear` | Cosmetic |
| Paste a command | Windows Git Bash: **right-click**, or `Shift+Insert`. Mac: `Cmd+V` | `Ctrl+V` does **not** paste in Git Bash |
| Copy output | Select the text with the mouse; Git Bash copies on select. Mac: `Cmd+C` | Useful when asking for help |
| Open a terminal already in the project folder | GitHub Desktop → **Repository → Open in Git Bash** (Windows) / **Open in Terminal** (Mac), or `Ctrl+`` ` | Saves you the `cd` |
| Open the project folder in VS Code | `code .` | The dot means "this folder". Section 4 sets this up on Mac. |
| Run a Python module | `python -m src.something` | Milestone 0 explains the `-m` form. Always from the repo root. |

**"Run this from the repo root"** means: your terminal's current folder (`pwd`) is
the one that contains `README.md`, `src/`, `docs/` and `requirements.txt`. When a
milestone says it, check with `pwd` and `ls` first.

---

## 3. GitHub Desktop instead of git commands

The milestone docs and [`git-workflow.md`](git-workflow.md) write git as commands.
Every one of them has a click in GitHub Desktop. You can use either; most people
who are new to git find Desktop less error-prone for the first two milestones and
drift to the commands later.

### 3.1 One-time settings

File → **Options** (Windows) or GitHub Desktop → **Settings** (Mac):

- **Accounts:** sign in with the GitHub account from section 1.
- **Integrations:** **External editor → Visual Studio Code**; **Shell → Git Bash**
  (Windows) or **Terminal** (Mac).

![GitHub Desktop File menu with Options highlighted](../images/before-day-1/github-desktop-file-options.jpg)

![GitHub Desktop Options, Integrations tab, Shell dropdown listing Git Bash](../images/before-day-1/github-desktop-integrations.jpg)

If Desktop opens with **"Unable to locate Git"**, you installed Desktop before Git
for Windows. Click **Install Git** and let it finish, or finish section 1 row 3.

![GitHub Desktop "Unable to locate Git" dialog with an Install Git button](../images/before-day-1/github-desktop-install-git-prompt.png)

### 3.2 Fork, then clone *your* fork

Milestone 0, Task 1 has the full steps. The order matters:

1. In your browser, on https://github.com/BLEND360/AIUpskillProject, click **Fork**
   → **Create fork**. You now have `github.com/<you>/AIUpskillProject`.
2. On **your fork's** page, click the green **Code** button → **Open with GitHub
   Desktop**. Desktop opens and asks where to put the folder. The default,
   `Documents/GitHub`, is fine. **Write down the path it shows.** You will need
   it when something says "repo root".
3. Click **Clone**.

![GitHub Desktop "Clone a Repository" dialog with the Local Path field boxed](../images/before-day-1/github-desktop-clone-dialog.png)

(The URL in the picture is from an older course. Yours will be
`https://github.com/<you>/AIUpskillProject`. The **Local Path** box is the part to
note.)

**Two dialogs to get right:**

- **"How are you planning to use this fork?"** Desktop asks this the first time it
  notices the repo is a fork. Choose **"For my own purposes."** The other option,
  "To contribute to the parent project", aims your branches and pull requests at
  Blend's repo, which is exactly what this course never does. Picked wrong? Repository
  → **Repository settings** → **Fork behavior** → change it.
- **Sent to a "Download GitHub Desktop" web page instead?** Your browser and Desktop
  are signed into different GitHub accounts. Check the avatar in the top right of
  GitHub.com against Desktop's Accounts settings, then try again.

### 3.3 Every git command in the course, as a click

| The docs say | In GitHub Desktop |
|---|---|
| `git clone <your fork>` | Section 3.2 above |
| `git remote -v` (check it is **your** fork) | **Repository → Repository settings → Remote**. The URL must contain your username, not `BLEND360`. |
| `git switch -c feature/milestone-2-solid` while on the M1 branch | **Branch → New branch…**, type the name. When it asks **"Create branch based on…"**, pick **the current branch** (the milestone you just finished), **not `main`**. This question only appears from Milestone 2 on. |
| `git switch <branch>` | **Current Branch** dropdown at the top → click the branch |
| `git add` + `git commit -m "…"` | **Changes** tab (left) → tick the files → type a **Summary** → **Commit to <branch>** |
| `git push -u origin <branch>` | **Publish branch** (first time) or **Push origin** (after) |
| Open a pull request with the right **base** | **Branch → Create pull request**. Your browser opens on GitHub. Check **base** is the previous milestone's branch (for M1: `main`). If the diff shows an earlier milestone's files, the base is wrong: click **Edit** next to the title and change it. |
| `git merge feature/milestone-1-…` (merge forward after a fix) | **Branch → Merge into current branch…** → pick the earlier milestone's branch |
| `git status` | The **Changes** tab |
| `git log` | The **History** tab |
| Fix a merge conflict | Desktop lists the conflicted files. **Open in Visual Studio Code**, keep the right lines, remove the `<<<<<<<` `=======` `>>>>>>>` markers, save, then commit in Desktop. |

Desktop handles git. Running the code still happens in the terminal.

---

## 4. VS Code

1. **Open the project the right way:** File → **Open Folder…** and pick the folder
   you cloned (the one containing `README.md` and `src/`). Not a file inside it, not
   the folder above it. Or, from GitHub Desktop: **Repository → Open in Visual Studio
   Code**.
2. **Install the Python extension:** click the Extensions icon in the left bar (four
   squares) → search **Python** → **Install** the one by Microsoft. It brings Pylance
   with it.

   ![VS Code left bar with an arrow pointing at the Extensions icon](../images/before-day-1/vscode-extensions-icon.jpg)

   ![VS Code Extensions panel with an arrow on the Install button of the Python extension](../images/before-day-1/vscode-install-python-extension.png)
3. **Open the terminal inside VS Code:** View → **Terminal**, or `` Ctrl+` ``. It opens
   in the project folder already. On Windows it should say `bash` on the right side of
   the panel; if it says `powershell`, do the Git Bash default from section 2.
4. **Pick the Python interpreter** after Milestone 0 Task 2 creates your environment:
   `Ctrl+Shift+P` (Mac `Cmd+Shift+P`) → `Python: Select Interpreter` → choose the
   entry that mentions the environment folder inside your project. VS Code usually
   offers it on its own; say yes.
5. **The `code` command.** Windows: works after install. Mac: `Cmd+Shift+P` →
   `Shell Command: Install 'code' command in PATH`. Then in a **new** terminal,
   `code .` opens the current folder.

   ![VS Code Command Palette showing "Shell Command: Install 'code' command in PATH"](../images/before-day-1/vscode-install-code-command.png)

---

## 5. The Python environment (preview; Milestone 0 does this)

Milestone 0, Task 2 walks you through creating the project's private Python
environment and installing its packages. You do not do it now, but it helps to know
what the commands will look like so the terminal doesn't surprise you.

<!-- Maintainers: two columns while the uv switch (PR 42) is undecided. Delete the
     column that does not match Milestone 0 Task 2 once it is. -->

| | pip + venv (Milestone 0 today) | uv (proposed) |
|---|---|---|
| Create + install | `python -m venv venv` then `pip install -r requirements.txt` | `pip install uv` then `uv sync` |
| Folder it creates | `venv/` | `.venv/` |
| Activate, macOS | `source venv/bin/activate` | `source .venv/bin/activate` |
| Activate, Windows Git Bash | `source venv/Scripts/activate` | `source .venv/Scripts/activate` |
| Activate, Windows PowerShell | `venv\Scripts\activate` | `.venv\Scripts\activate` |

Two things to know regardless of column:

- **Activation is per terminal window.** Every new terminal starts deactivated. If a
  command says `No module named aiohttp`, you forgot to activate. The prompt shows
  `(venv)` or `(.venv)` when it is on.
- **Git Bash uses the macOS-style `source … /activate` but the Windows `Scripts`
  folder.** Neither the plain macOS line nor the PowerShell line works there.

---

## 6. Windows-only gotchas

| Symptom | Cause | Fix |
|---|---|---|
| Typing `python` opens the **Microsoft Store** | Windows ships a fake `python` that launches the Store | Settings → Apps → **Advanced app settings** → **App execution aliases** → turn **off** `python.exe` and `python3.exe`. Open a new terminal. |
| `UnicodeEncodeError: 'charmap' codec can't encode character` | Python is not in UTF-8 mode, and the course prints emoji | Milestone 0, Task 2, Step 1: `setx PYTHONUTF8 1`, then quit VS Code and every terminal and relaunch |
| PowerShell: "running scripts is disabled on this system" when activating | PowerShell's execution policy | Use Git Bash (section 2). If you must use PowerShell: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, once. |
| Typing `python` alone in Git Bash shows nothing and hangs | Git Bash's terminal can't run Python's interactive prompt directly | `Ctrl+C`, then use `winpty python`. The course never needs the bare prompt; `python -m …` and `python file.py` are fine. |
| `git`, `python` or `code` is "not found" right after installing | Open terminals don't see new installs | Close all terminals (and VS Code) and reopen |

---

## 7. Troubleshooting

**`code: command not found` (Mac).**

![Terminal showing "zsh: command not found: code"](../images/before-day-1/code-command-not-found.png)

Open VS Code → **View → Command Palette** (or `Cmd+Shift+P`) → type `install code` →
choose **Shell Command: Install 'code' command in PATH** → click **OK** on the
"osascript" prompt → enter your Mac password → wait for the success message → open a
**new** terminal and try `code` again.

![VS Code View menu with Command Palette highlighted](../images/before-day-1/vscode-view-command-palette.jpg)

![Dialog: Code will now prompt with osascript for Administrator privileges](../images/before-day-1/code-command-osascript-prompt.png)

![Dialog: Shell command 'code' successfully installed in PATH](../images/before-day-1/code-command-success.png)

If the install command itself errors, run **Shell Command: Uninstall 'code' command
from PATH** first, then install again.

![Command Palette showing "Shell Command: Uninstall 'code' command from PATH"](../images/before-day-1/vscode-uninstall-code-command.png)

**Git Bash: "Could not fork child process".** A previous Git Bash or VS Code was
closed without exiting cleanly. Close every Git Bash and VS Code window; open Task
Manager (`Ctrl+Shift+Esc`), end any **Git for Windows**, **bash**, **python** or
**Visual Studio Code** processes still listed; reopen. If that fails, restart the
laptop. Prevention: type `exit` to close a Git Bash window instead of clicking the X,
and `Ctrl+C` any running program first.

**Git Bash opens in a folder full of `bin`, `etc`, `usr`.** You opened Git Bash from
the Start menu and it started in its install folder. Type `cd ~` to get to your home
folder, then `cd Documents/GitHub/AIUpskillProject`. Or open it from GitHub Desktop
(Repository → Open in Git Bash), which starts in the project folder.

**The BLEND360 repo shows an error or 404, or has no Fork button.** Either your
access request at https://rex.blend360.ai/ has not been approved yet, or you are
signed into GitHub without going through the company sign-in. Go to **office.com →
All apps** (the same page as OpenAir and Workday), launch **GitHub** from there,
then open the repo link again. Still nothing after a day? Ask in the Orientation
Teams event channel with your GitHub username.

**"Open with GitHub Desktop" sends you to a download page.** Browser and Desktop are
on different GitHub accounts. See section 3.2.

**Your branch for Milestone 2 doesn't have your Milestone 1 code.** You created it
based on `main`. In Desktop: Branch → Merge into current branch → pick the Milestone
1 branch. [`git-workflow.md`](git-workflow.md) section 5 has the same fix as commands.

**Everything else:** section 8.

---

## 8. How to ask for help

Post in the Orientation Teams event channel. You will get a faster, better answer if
the post has:

1. **Where you are:** the document and step, e.g. "Before Day 1, section 3.2" or
   "Milestone 0, Task 5".
2. **Your laptop:** Windows 10, Windows 11, Mac with Intel, Mac with Apple chip.
3. **The exact command you typed and everything it printed.** Copy the text; don't
   retype it. A screenshot is fine if copying is hard.
4. **For anything after Milestone 0 Task 5 starts:** the full output of
   `python scripts/verify_setup.py`.
5. **Anything unusual about the machine:** "this is a work laptop and I'm not an
   admin", "I had an older Python installed before", "I share this computer".

If you are stuck on an installer and nobody has answered by the next day, message
your facilitator directly. Expect a short screen-share call; that is normal and
usually fixes it in minutes.

---

## 9. Am I ready for Milestone 0?

Open a **new** terminal (Git Bash on Windows) and check:

- [ ] `python --version` (Mac: `python3 --version`) prints 3.11 or newer
- [ ] `git --version` prints a version
- [ ] GitHub Desktop opens and shows your GitHub username under Accounts
- [ ] You can see the **Fork** button on https://github.com/BLEND360/AIUpskillProject
- [ ] VS Code opens, and its Extensions panel shows **Python** under Installed
- [ ] (Windows) a new Windows Terminal tab and a new VS Code terminal both open **Git Bash**
- [ ] (Windows) Settings → App execution aliases has `python.exe` turned **off**
- [ ] You know what `pwd`, `ls`, `cd` and `Ctrl+C` do

All ticked? Go to [Milestone 0](milestone-0-setup.md). It starts with forking the
repo, which you now know how to do.

---

*Screenshots: Git for Windows 2.38, Windows Terminal, GitHub Desktop 3.x and VS
Code, captured in 2022–2023 for an earlier program by the same author. The dialogs
were unchanged as of November 2026; if one moves, retake it and replace the file in
`docs/images/before-day-1/`.*
