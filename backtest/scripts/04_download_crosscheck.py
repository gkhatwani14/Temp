#!/usr/bin/env python3
"""Download the independent cross-check price source (Hugging Face, CC0):
AYUSHKHAIRE/all-stock-market-data-daily-updates  -> one CSV per symbol, split-adjusted OHLCV from 2010.

Only symbols that also exist in the primary (DoltHub) price table are fetched. The files are used to
(a) verify the split adjustment of the primary source, (b) detect splits that predate the primary
split table (2014-03), and (c) repair occasional missing bars.

Usage: python 04_download_crosscheck.py DATA_DIR [--workers 6]   (after 03_prepare_prices.py)
"""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = "AYUSHKHAIRE/all-stock-market-data-daily-updates"
BASE = f"https://huggingface.co/datasets/{REPO}/resolve/main"


def list_remote():
    r = subprocess.run(["curl", "-sS", "--max-time", "180", f"https://huggingface.co/api/datasets/{REPO}?blobs=true"],
                       capture_output=True, text=True, check=True)
    sib = json.loads(r.stdout)["siblings"]
    return {s["rfilename"]: s.get("size") or 0 for s in sib if s["rfilename"].endswith(".csv")}


def fetch(job):
    rpath, out, size = job
    if out.exists() and out.stat().st_size == size:
        return "skip"
    for attempt in range(6):
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", "300", "-o", str(out) + ".part", "-w", "%{http_code}",
                            f"{BASE}/{rpath}"], capture_output=True, text=True)
        if r.stdout.strip() == "200":
            Path(str(out) + ".part").rename(out)
            return "ok"
        time.sleep(10 * (attempt + 1) if r.stdout.strip() == "429" else 3)
    return "fail"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--extra", default="SPY,QQQ,IWM", help="comma-separated extra symbols (market proxies)")
    a = ap.parse_args()
    data = Path(a.data_dir)
    out_dir = data / "hf_yahoo"
    out_dir.mkdir(parents=True, exist_ok=True)
    want = set(json.loads((data / "ref" / "primary_symbols.json").read_text()))
    want |= {x.strip() for x in a.extra.split(",") if x.strip()}
    remote = list_remote()
    jobs = []
    for rpath, size in remote.items():
        sym = rpath.split("/")[-1][:-4]
        if sym in want or sym.replace("-", ".") in want:
            jobs.append((rpath, out_dir / f"{sym}.csv", size))
    print(f"{len(jobs)} files to fetch ({sum(j[2] for j in jobs) / 1e9:.2f} GB)", flush=True)
    done = {"ok": 0, "skip": 0, "fail": 0}
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as ex:
        for i, res in enumerate(ex.map(fetch, jobs), 1):
            done[res] += 1
            if i % 500 == 0:
                print(f"{i}/{len(jobs)} {done} {time.time() - t0:.0f}s", flush=True)
    print("finished", done, flush=True)
    return 0 if done["fail"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
