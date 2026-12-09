#!/usr/bin/env python3
"""Turn the raw price export into the files the panel builder reads.

    python 03_prepare_prices.py DATA_DIR

* dolt_stocks/ohlcv_full.csv      -> dolt_stocks/ohlcv_full.parquet  (date, act_symbol, open, high, low, close, volume)
* dolt_earnings/eps_estimate.csv  -> dolt_earnings/eps_estimate.parquet  (optional cache; the CSV is read when it is absent)
* ref/primary_symbols.json        -> the symbols of the price table (the cross-check download fetches only these)
"""
import json
import sys
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq


def main(data_dir: Path) -> None:
    src = data_dir / "dolt_stocks" / "ohlcv_full.csv"
    out = data_dir / "dolt_stocks" / "ohlcv_full.parquet"
    types = {"date": pa.date32(), "act_symbol": pa.string(), "open": pa.float64(), "high": pa.float64(), "low": pa.float64(),
             "close": pa.float64(), "volume": pa.float64()}
    # the ticker "NA" and the like must stay strings
    tb = pacsv.read_csv(src, convert_options=pacsv.ConvertOptions(column_types=types, strings_can_be_null=False))
    pq.write_table(tb, out, compression="zstd")
    symbols = sorted(set(tb.column("act_symbol").to_pylist()))
    (data_dir / "ref").mkdir(parents=True, exist_ok=True)
    (data_dir / "ref" / "primary_symbols.json").write_text(json.dumps(symbols))
    print(f"{out.name}: {tb.num_rows:,} rows, {len(symbols):,} symbols")

    est = data_dir / "dolt_earnings" / "eps_estimate.csv"
    if est.exists():
        import pandas as pd
        df = pd.read_csv(est, parse_dates=["date", "period_end_date"], keep_default_na=False, na_values=[""], low_memory=False)
        df.to_parquet(est.with_suffix(".parquet"), index=False)
        print(f"{est.with_suffix('.parquet').name}: {len(df):,} rows")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
