#!/usr/bin/env python3
"""
Verify the local dev environment is ready for Milestone 1.

Run from the repo root:

    python scripts/verify_setup.py

Checks Python version, dependencies, .env, and that LiteLLM can reach the
configured model. Prints a green ✅ for each step or a red ✗ with the fix.
"""

from __future__ import annotations

import importlib
import os
import sys
from pathlib import Path

# On Windows, Python can't print emoji once its output is captured (VS Code
# output pane, pytest, `| tee`) unless it is told to use UTF-8. Switch to
# UTF-8 explicitly here; this is a no-op on macOS/Linux.
# Your own scripts don't need this line if PYTHONUTF8=1 is set (Milestone 0).
for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8")

# Make `import src` work no matter how this script is launched.
# `python scripts/verify_setup.py` puts scripts/ (not the repo root) on sys.path,
# on every OS. Student code avoids this by running modules with `python -m`.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
os.chdir(REPO_ROOT)


REQUIRED_PYTHON = (3, 11)
REQUIRED_PACKAGES = [
    "aiohttp",
    "feedparser",
    "dateutil",  # python-dateutil exposes itself as `dateutil`
    "bs4",  # beautifulsoup4 exposes itself as `bs4`
    "litellm",
    "mcp",
    "aiosqlite",
    "dotenv",  # python-dotenv exposes itself as `dotenv`
    "pytest",
]
PROVIDER_KEYS = ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY")


def fail(msg: str, fix: str = "") -> None:
    print(f"✗ {msg}")
    if fix:
        print(f"  → {fix}")
    sys.exit(1)


def check_python_version() -> None:
    if sys.version_info < REQUIRED_PYTHON:
        fail(
            f"Python version: {sys.version.split()[0]} (need ≥ 3.11)",
            "Install Python 3.11+ from python.org, then recreate venv.",
        )
    print(f"✅ Python version: {sys.version.split()[0]}")


def check_venv() -> None:
    # sys.prefix differs from sys.base_prefix when inside a venv.
    in_venv = sys.prefix != sys.base_prefix
    if not in_venv:
        fail(
            "Virtual environment: not active",
            "Run `source venv/bin/activate` (macOS/Linux), "
            "`venv\\Scripts\\activate` (Windows PowerShell) "
            "or `source venv/Scripts/activate` (Git Bash).",
        )
    print("✅ Virtual environment: Active")


def check_console_encoding() -> None:
    """Windows only: every template prints emoji, so Python must run in UTF-8 mode.

    This script fixes its own output above, but the fetchers and agents you
    write will crash with UnicodeEncodeError the first time their output is
    captured (pytest, VS Code output pane) unless UTF-8 mode is on globally.
    """
    if sys.platform != "win32":
        return
    if not sys.flags.utf8_mode:
        fail(
            "Console encoding: Python UTF-8 mode is off",
            "Run `setx PYTHONUTF8 1`, then quit VS Code completely and close "
            "every terminal, relaunch, and re-activate the venv "
            "(Milestone 0, Task 2, Step 1).",
        )
    print("✅ Console encoding: UTF-8 mode on")


def check_dependencies() -> None:
    missing = []
    for pkg in REQUIRED_PACKAGES:
        try:
            importlib.import_module(pkg)
        except ImportError:
            missing.append(pkg)
    if missing:
        fail(
            f"Dependencies: missing {', '.join(missing)}",
            "Run `pip install -r requirements.txt`.",
        )
    print("✅ Dependencies: All installed")


def check_env() -> tuple[str, str]:
    from dotenv import load_dotenv

    env_path = Path(".env")
    if not env_path.exists():
        fail(
            ".env file: not found",
            "Run `cp .env.example .env` and paste your provider key.",
        )
    load_dotenv(env_path)

    model = os.getenv("LITELLM_MODEL")
    if not model:
        fail(
            "LITELLM_MODEL: not set in .env",
            "Add `LITELLM_MODEL=claude-haiku-4-5-20251001` "
            "(or any LiteLLM-supported model string) to .env.",
        )

    provider_key = next(
        (k for k in PROVIDER_KEYS if os.getenv(k)),
        None,
    )
    if not provider_key:
        fail(
            "API keys: no provider key set",
            f"Uncomment and fill one of {', '.join(PROVIDER_KEYS)} in .env.",
        )
    print("✅ API keys: Configured")
    return model, provider_key


def check_project_structure() -> None:
    required = [
        "src",
        "tests",
        "docs",
        "data",
        "requirements.txt",
        ".env.example",
        "pytest.ini",
    ]
    missing = [p for p in required if not Path(p).exists()]
    if missing:
        fail(
            f"Project structure: missing {', '.join(missing)}",
            "Did you clone YOUR FORK of the repo and `cd AIUpskillProject`?",
        )
    print("✅ Project structure: Valid")


def check_imports() -> None:
    try:
        import src  # noqa: F401
    except Exception as exc:
        fail(
            f"Import paths: cannot import `src` ({exc})",
            "Make sure the venv is active and you are running from the repo root.",
        )
    print("✅ Import paths: Working")


def check_litellm_completion(model: str) -> None:
    """Confirm we can actually reach the configured model."""
    try:
        from litellm import completion

        resp = completion(
            model=model,
            messages=[{"role": "user", "content": "Reply with just: OK"}],
            max_tokens=10,
        )
        # LiteLLM normalizes to OpenAI-style responses
        text = resp["choices"][0]["message"]["content"].strip()
        if not text:
            fail(
                f"LiteLLM call to {model}: empty response",
                "Check provider status; try a different LITELLM_MODEL.",
            )
    except Exception as exc:
        fail(
            f"LiteLLM call to {model}: {exc}",
            "Verify the model string matches your provider key, and that the "
            "key has access. See https://docs.litellm.ai/docs/providers",
        )
    print(f"✅ LiteLLM ({model}): Working")


def main() -> None:
    print("🔍 Verifying AI Upskill Project setup...\n")
    check_python_version()
    check_venv()
    check_console_encoding()
    check_dependencies()
    model, _ = check_env()
    check_project_structure()
    check_imports()
    check_litellm_completion(model)
    print(
        "\n🎉 Setup complete! Ready to start Milestone 1.\n\n"
        "Next steps:\n"
        "1. Read docs/architecture/overview.md\n"
        "2. Start Milestone 1 tomorrow\n"
        "3. Questions? Post in the Orientation Teams event channel\n"
    )


if __name__ == "__main__":
    main()
