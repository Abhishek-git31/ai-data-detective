"""Download the Chinook and Northwind SQLite databases into data/.

Usage:
    python data/setup.py          # download if missing
    python data/setup.py --force  # download again
"""

import argparse
import sqlite3
import sys
import urllib.request
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent

DATABASES = {
    "chinook.db": {
        "url": "https://raw.githubusercontent.com/lerocha/chinook-database/master/"
               "ChinookDatabase/DataSources/Chinook_Sqlite.sqlite",
        "check_table": "Invoice",
    },
    "northwind.db": {
        "url": "https://raw.githubusercontent.com/jpwhite3/northwind-SQLite3/main/dist/northwind.db",
        "check_table": "Orders",
    },
}


def download(url: str, target: Path) -> None:
    tmp = target.with_suffix(".part")
    print(f"Downloading {url}")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(target)


def check(path: Path, table: str) -> None:
    # Open read-only, the same way the app will.
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        tables = [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'"
        )]
        rows = conn.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    finally:
        conn.close()
    print(f"  {path.name}: {len(tables)} tables, {rows} rows in {table}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="download even if the file exists")
    args = parser.parse_args()

    for name, info in DATABASES.items():
        target = DATA_DIR / name
        if target.exists() and not args.force:
            print(f"{name} already exists, skipping download")
        else:
            try:
                download(info["url"], target)
            except Exception as exc:
                print(f"Could not download {name}: {exc}", file=sys.stderr)
                return 1
        try:
            check(target, info["check_table"])
        except sqlite3.DatabaseError as exc:
            print(f"{name} is not a valid SQLite database: {exc}", file=sys.stderr)
            return 1

    print("Done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
