"""How often does the month-block bootstrap call a true zero significant?

    python -m screenbt.calibration RUN_DIR OUT_DIR

A double bootstrap. The signal months of a trade set are centred so that the true mean is exactly zero
(each month's sum minus the overall mean times its trade count). Null histories are drawn from those
centred months with the same circular six-month block scheme the report uses, and the report's own test
(4,000-draw block bootstrap, 95 % range, one-sided p) is applied to each null history. The share of null
histories in which the range excludes zero, or p falls below 0.05, is the error rate of the test at a
nominal 5 %. A rate above 5 % means the ranges in the report are too narrow for that kind of trade set. The
report's conclusions are one-sided ("the range lies above zero", nominal 2.5 %); `p_for_5pct` is the p below
which a true zero is called significant in 5 % of the null histories, i.e. the threshold that would make the
one-sided test honest at 5 %.

The rows cover the pre-specified test of every screen (selection edge, arm A, own regime), the mean per
trade of the same trades, the universe on panic sessions and the two-episode rows of the last 18 months.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as an
from . import stats as st

N_NULL = 4000          # null histories
N_INNER = 2000         # bootstrap draws per null history (the report uses 4,000; 2,000 is enough for a 95 % range)


def _counts(n_months: int, n_draws: int, rng: np.random.Generator) -> np.ndarray:
    """[n_draws, n_months]: how often each month position is drawn in each block-bootstrap draw."""
    idx = st._block_index(n_months, st.BLOCK_MONTHS, n_draws, rng)
    c = np.zeros((n_draws, n_months))
    np.add.at(c, (np.repeat(np.arange(n_draws), idx.shape[1]), idx.ravel()), 1.0)
    return c


def error_rates(values: np.ndarray, month: np.ndarray, n_months: int, seed: int = 7) -> dict:
    s, c = st._month_sums(np.asarray(values, dtype=np.float64), np.asarray(month, dtype=np.int64), n_months)
    if c.sum() == 0:
        return {}
    theta = s.sum() / c.sum()
    s0 = s - theta * c                                    # true mean zero
    rng = np.random.default_rng(seed)
    outer = st._block_index(n_months, st.BLOCK_MONTHS, N_NULL, rng)
    so, co = s0[outer], c[outer]                           # [N_NULL, n_months] null histories
    keep = co.sum(axis=1) > 0
    so, co = so[keep], co[keep]
    inner = _counts(n_months, N_INNER, rng)
    num, den = so @ inner.T, co @ inner.T                  # [null, draw]
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = np.where(den > 0, num / den, np.nan)
    lo = np.nanpercentile(ratio, 2.5, axis=1)
    hi = np.nanpercentile(ratio, 97.5, axis=1)
    valid = np.isfinite(ratio)
    p = (np.where(valid, ratio <= 0, False)).sum(axis=1) / np.maximum(valid.sum(axis=1), 1)
    months = int((c > 0).sum())
    eff = float(c.sum() ** 2 / (c ** 2).sum())
    return {"signal_months": months, "effective_months": eff, "null_histories": int(keep.sum()),
            "range_excludes_zero": float(((lo > 0) | (hi < 0)).mean()), "range_above_zero": float((lo > 0).mean()),
            "p_below_005": float((p < 0.05).mean()), "p_below_002": float((p < 0.02).mean()),
            "p_below_001": float((p < 0.01).mean()), "p_for_5pct": float(np.quantile(p, 0.05))}


def main(run_dir: Path, out_dir: Path) -> None:
    D = an.Data(run_dir)
    rows = []
    keys = [k for k in an.NAMES if (D.dir / f"events_{k}.parquet").exists()]
    for key in keys:
        arm = an.default_arm(key)
        for group, label in (("PRIMARY", "own regime"), ("PRIMARY_RECENT", "own regime, last 18 months")):
            if group == "PRIMARY_RECENT" and key not in ("S00", "S01"):
                continue
            tr, _ = an.primary_trades(D, key, arm, group)
            m = D.month[tr["t"].to_numpy()]
            r = tr[arm.ret].to_numpy(dtype=np.float64)
            ex = r - tr[arm.base].to_numpy(dtype=np.float64)
            rows.append({"set": f"{key} {label}", "statistic": "selection edge", **error_rates(ex, m, D.n_months)})
            if group == "PRIMARY":
                rows.append({"set": f"{key} {label}", "statistic": "mean per trade", **error_rates(r, m, D.n_months)})
        print(key, "done", flush=True)
    for g in an.REGIMES:
        days = D.group_days("S01", g)
        t = np.flatnonzero(days)
        v = D.base["base_12_8_strict"].to_numpy(dtype=np.float64)[t]
        rows.append({"set": f"universe, {g} sessions", "statistic": "mean per trade, +12 % / -8 %",
                     **error_rates(v, D.month[t], D.n_months)})
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "calibration.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
