#!/usr/bin/env bash
# Rebuild everything from the raw downloads: panel, fundamentals cache, event tables, result tables, figures, report.
#
# Usage: bash backtest/scripts/run_all.sh DATA_DIR
#
# Needs about 12 GB of memory and about 15 GB of disk (6 GB of downloads, 9 GB of derived files). The
# downloaded files are data, not code: Python is started with -I so that nothing in the data directory can be
# imported. -I also ignores PYTHONPATH, so screenbt is found only through the editable install: run this in the
# shell where that virtual environment is active, or set PYTHON=/path/to/.venv/bin/python.
# The run rewrites results/ and REPORT.md in place.
set -euo pipefail
DATA_DIR="$(cd "${1:?usage: run_all.sh DATA_DIR}" && pwd)"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-python3} -I"
cd "$HERE"

bash scripts/01_download.sh "$DATA_DIR"
$PY scripts/02_fetch_symbol.py "$DATA_DIR"            # only fetches when the symbol export of step 1 failed
$PY scripts/03_prepare_prices.py "$DATA_DIR"
$PY scripts/04_download_crosscheck.py "$DATA_DIR"

$PY -m screenbt.data.master "$DATA_DIR" "$DATA_DIR/panel"             # security master + adjusted price panel
$PY -m screenbt.fundamentals "$DATA_DIR" "$DATA_DIR/fund"             # point-in-time fundamentals, estimates, events

$PY -m screenbt.run "$DATA_DIR" "$DATA_DIR/run"                       # event tables, dividends reinvested
$PY -m screenbt.analysis "$DATA_DIR/run" results/tables
$PY -m screenbt.exits "$DATA_DIR" "$DATA_DIR/run" results/tables
$PY -m screenbt.calibration "$DATA_DIR/run" results/tables          # error rate of the bootstrap ranges
$PY -m screenbt.prompt_facts "$DATA_DIR" "$DATA_DIR/run" results/tables --fund=fund   # counts quoted in the prompt-problem lists

$PY -m screenbt.run "$DATA_DIR" "$DATA_DIR/run_px" --price-only       # the same on price-only returns
$PY -m screenbt.analysis "$DATA_DIR/run_px" results/tables_price_only
$PY -m screenbt.exits "$DATA_DIR" "$DATA_DIR/run_px" results/tables_price_only --price-only

$PY -m screenbt.figures results/tables results/figures
$PY -m screenbt.report results/tables report/template.md REPORT.md --px results/tables_price_only
