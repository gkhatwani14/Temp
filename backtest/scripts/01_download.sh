#!/usr/bin/env bash
# Download every raw input the backtest needs into DATA_DIR (default: ./data, git-ignored).
#
# Sources (all openly published; no API keys, no scraping of gated sites):
#   * DoltHub  post-no-preference/stocks    -> daily unadjusted OHLCV since 2011 (incl. delisted symbols),
#                                              splits, dividends, symbol master (with last_seen dates)
#   * DoltHub  post-no-preference/earnings  -> weekly Zacks Rank + style scores, consensus EPS / sales
#                                              estimates, EPS history (reported vs estimate),
#                                              earnings calendar, financial statements
#   * Hugging Face siddharthmb/stocks-ohlcv -> bulk mirror of the DoltHub ohlcv table (optional: it lags the
#                                              original by months and is only used to spot-check the export)
#   * CBOE                                  -> VIX daily history
#   * FRED                                  -> S&P 500 index level (last 10y, cross-check for SPY)
#   * Ken French data library               -> daily market factor + T-bill rate
#   * Nasdaq Trader symbol directory        -> official list of currently listed symbols
#
# Usage: bash backtest/scripts/01_download.sh [DATA_DIR] [GROUP ...]
#   GROUP in: ref stocks earnings hf   (default: ref stocks earnings, run one after another)
#   Groups are independent, so they can be run as parallel processes.
set -u
DATA_DIR="${1:-$(cd "$(dirname "$0")/../.." && pwd)/data}"
shift || true
GROUPS_TO_RUN=("$@"); [ ${#GROUPS_TO_RUN[@]} -eq 0 ] && GROUPS_TO_RUN=(ref stocks earnings)
mkdir -p "$DATA_DIR"/{dolt_stocks,dolt_earnings,dolt_rates,hf_ohlcv_mirror,ref}
LOG="$DATA_DIR/download.log"
say() { echo "$(date -u +%T) $*" | tee -a "$LOG"; }

fetch() { # fetch <out> <url> [min_bytes] [max_tries]
  local out="$1" url="$2" min="${3:-200}" tries="${4:-6}" try size code
  if [ -s "$out" ] && [ "$(stat -c %s "$out")" -ge "$min" ]; then
    say "skip  $(basename "$out") (exists, $(stat -c %s "$out") B)"; return 0
  fi
  for try in $(seq 1 "$tries"); do
    code=$(curl -sS -L --retry 0 --connect-timeout 30 --max-time 7200 -o "$out.part" -w "%{http_code}" "$url" 2>>"$LOG")
    size=$(stat -c %s "$out.part" 2>/dev/null || echo 0)
    if [ "$code" = "200" ] && [ "$size" -ge "$min" ]; then
      mv "$out.part" "$out"; say "ok    $(basename "$out") $size B (try $try)"; return 0
    fi
    say "retry $(basename "$out") http=$code size=$size (try $try)"
    sleep $((try * 15))
  done
  rm -f "$out.part"; say "FAIL  $(basename "$out") $url"; return 1
}

DOLT=https://www.dolthub.com/csv/post-no-preference

for g in "${GROUPS_TO_RUN[@]}"; do
  say "== group $g started -> $DATA_DIR"
  case "$g" in
    ref)
      fetch "$DATA_DIR/ref/vix_cboe.csv"     "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv" 100000
      fetch "$DATA_DIR/ref/fred_sp500.csv"   "https://fred.stlouisfed.org/graph/fredgraph.csv?id=SP500" 10000
      # the next three files are kept for reference only: no step reads them (the security type comes from the
      # DoltHub symbol table)
      fetch "$DATA_DIR/ref/ff_daily.zip"     "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip" 100000
      fetch "$DATA_DIR/ref/nasdaqlisted.txt" "https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt" 100000
      fetch "$DATA_DIR/ref/otherlisted.txt"  "https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt" 100000
      ;;
    stocks)
      for t in split dividend; do fetch "$DATA_DIR/dolt_stocks/$t.csv" "$DOLT/stocks/master/$t" 1000; done
      # the full price table (about 1.6 GB); 03_prepare_prices.py turns it into the parquet file the panel builder reads
      fetch "$DATA_DIR/dolt_stocks/ohlcv_full.csv" "$DOLT/stocks/master/ohlcv" 1000000000
      fetch "$DATA_DIR/dolt_rates/us_treasury.csv" "$DOLT/rates/master/us_treasury" 1000
      # the symbol table export is flaky (504 "stream timeout"); 02_fetch_symbol.py is the fallback
      fetch "$DATA_DIR/dolt_stocks/symbol.csv" "$DOLT/stocks/master/symbol" 100000 2
      ;;
    earnings)
      for t in earnings_calendar eps_history income_statement balance_sheet_assets balance_sheet_liabilities \
               balance_sheet_equity cash_flow_statement rank_score eps_estimate sales_estimate; do
        fetch "$DATA_DIR/dolt_earnings/$t.csv" "$DOLT/earnings/master/$t" 1000
      done
      ;;
    hf)
      fetch "$DATA_DIR/hf_ohlcv_mirror/ohlcv.csv" "https://huggingface.co/datasets/siddharthmb/stocks-ohlcv/resolve/main/ohlcv.csv" 1000000000
      ;;
    *) say "unknown group $g";;
  esac
  say "== group $g finished"
done
