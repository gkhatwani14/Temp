#!/usr/bin/env python3
"""Fallback fetch of small DoltHub tables through the public SQL API (keyset pagination).

The CSV export endpoint occasionally answers 504 for the `symbol` table; this pulls the same rows
1,000 at a time. Usage:
    python 02_fetch_symbol.py DATA_DIR
"""
import csv
import json
import subprocess
import sys
import time
import urllib.parse
from pathlib import Path

API = "https://www.dolthub.com/api/v1alpha1/post-no-preference/{repo}/master?q="


def query(repo: str, sql: str, tries: int = 6):
    url = API.format(repo=repo) + urllib.parse.quote(sql)
    for i in range(tries):
        r = subprocess.run(["curl", "-sS", "--max-time", "120", url], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
            if d.get("query_execution_status") in ("Success", "RowLimit"):
                return d.get("rows") or []
        except Exception:
            pass
        time.sleep(5 * (i + 1))
    raise RuntimeError(f"query failed: {sql}")


def fetch_keyset(repo: str, table: str, key: str, out: Path, cols: str = "*", page: int = 1000):
    rows, last = [], ""
    while True:
        esc = last.replace("'", "''")
        got = query(repo, f"SELECT {cols} FROM {table} WHERE {key} > '{esc}' ORDER BY {key} LIMIT {page}")
        if not got:
            break
        rows.extend(got)
        last = got[-1][key]
        print(f"{table}: {len(rows)} rows (last {last})", flush=True)
        if len(got) < page:
            break
    cols = list(rows[0].keys())
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out} ({len(rows)} rows)")


if __name__ == "__main__":
    data_dir = Path(sys.argv[1])
    out = data_dir / "dolt_stocks" / "symbol.csv"
    if out.exists() and out.stat().st_size > 100_000:
        print("symbol.csv already present")
    else:
        fetch_keyset("stocks", "symbol", "act_symbol", out,
                     cols="act_symbol, security_name, listing_exchange, market_category, is_etf, is_test_issue, "
                          "financial_status, last_seen")
