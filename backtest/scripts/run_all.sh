#!/usr/bin/env bash
# Rebuild everything from the raw downloads: panel, fundamentals cache, event tables, result tables, figures, report.
#
# Usage: bash backtest/scripts/run_all.sh DATA_DIR
#
# Needs about 12 GB of memory and 6 GB of disk; the whole chain takes roughly an hour on 4 cores, most of it
# in the downloads. The downloaded files are data, not code: Python is started with -I so that nothing in
# the data directory can be imported.
set -euo pipefail
DATA_DIR="$(cd "${1:?usage: run_all.sh DATA_DIR}" && pwd)"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
PY="${PYTHON:-python3} -I"
cd "$HERE"
export PYTHONPATH="$HERE"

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
$PY -m screenbt.prompt_facts "$DATA_DIR" "$DATA_DIR/run" results/tables   # counts quoted in the prompt-problem lists

$PY -m screenbt.run "$DATA_DIR" "$DATA_DIR/run_px" --price-only       # the same on price-only returns
$PY -m screenbt.analysis "$DATA_DIR/run_px" results/tables_price_only
$PY -m screenbt.exits "$DATA_DIR" "$DATA_DIR/run_px" results/tables_price_only --price-only

$PY -m screenbt.figures results/tables results/figures
$PY -m screenbt.report results/tables report/template.md REPORT.md --px results/tables_price_only
