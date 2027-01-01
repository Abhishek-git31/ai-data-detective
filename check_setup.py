"""Check that the local setup works: Python packages, databases, .env and the LLM.

Run from the repository root:
    python check_setup.py
"""

import os
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ok = True


def report(passed: bool, message: str) -> None:
    global ok
    print(("[ok]   " if passed else "[fail] ") + message)
    ok = ok and passed


# 1. Python version
report(sys.version_info >= (3, 10), f"Python {sys.version.split()[0]} (need 3.10 or newer)")

# 2. Packages
missing = []
for pkg in ["openai", "dotenv", "sqlglot", "pandas", "plotly", "streamlit", "fastapi", "uvicorn", "yaml", "pytest"]:
    try:
        __import__(pkg)
    except ImportError:
        missing.append(pkg)
report(not missing, "packages installed" if not missing
       else f"missing packages: {', '.join(missing)} (run: pip install -r requirements.txt)")
if "dotenv" in missing:
    print("\nInstall the packages first, then run this check again.")
    sys.exit(1)

# 3. .env
from dotenv import load_dotenv  # noqa: E402

env_file = ROOT / ".env"
report(env_file.exists(), ".env found" if env_file.exists()
       else ".env missing (run: cp .env.example .env, then add your key)")
load_dotenv(env_file, override=True)

# 4. Databases, opened read-only like the app will
for var, default, table in [("CHINOOK_DB", "data/chinook.db", "Invoice"),
                            ("NORTHWIND_DB", "data/northwind.db", "Orders")]:
    path = ROOT / os.getenv(var, default)
    if not path.exists():
        report(False, f"{path.name} missing (run: python data/setup.py)")
        continue
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    rows = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    try:
        conn.execute("CREATE TABLE should_fail (x INTEGER)")
        report(False, f"{path.name} is writable, read-only mode did not work")
    except sqlite3.OperationalError:
        report(True, f"{path.name}: {rows} rows in {table}, writes are blocked")
    finally:
        conn.close()

# 5. LLM call
base_url = os.getenv("LLM_BASE_URL")
api_key = os.getenv("LLM_API_KEY")
model = os.getenv("LLM_MODEL")
empty = [name for name, value in [("LLM_BASE_URL", base_url), ("LLM_API_KEY", api_key),
                                   ("LLM_MODEL", model)] if not value]
if empty:
    report(False, f"empty in .env: {', '.join(empty)} (only one provider block should be uncommented)")
elif "openai" in missing:
    report(False, "openai package missing, LLM not tested")
else:
    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key)
    question = ("Table Invoice has columns InvoiceId, CustomerId, InvoiceDate, Total. "
                "Write one SQLite query for the total revenue in 2025. Reply with SQL only.")
    try:
        start = time.time()
        reply = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": question}],
            temperature=0,
        )
        seconds = time.time() - start
        text = (reply.choices[0].message.content or "").strip()
        report(True, f"LLM {model} answered in {seconds:.1f}s")
        print("       reply:", text.replace("\n", " ")[:200])
    except Exception as exc:
        body = getattr(getattr(exc, "response", None), "text", "") or str(exc)
        report(False, f"LLM call failed: {body[:300]}")

print()
print("All checks passed." if ok else "Some checks failed. Fix the lines marked [fail] and run again.")
sys.exit(0 if ok else 1)
