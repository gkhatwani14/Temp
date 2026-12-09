"""Exit-rule study.

    python -m screenbt.exits DATA_DIR RUN_DIR OUT_DIR [--price-only] [--fund=NAME]

Only the exit changes: wider brackets with the same 1.5:1 reward-to-risk, volatility-scaled brackets, stop
only, target only, and plain holding periods. Two tables are written.

  exit_study.csv          one position per stock under each exit rule: every signal of the scenario in its own
                          regime is walked in time order and bought only if the stock's previous position under
                          that rule has been closed. A longer exit therefore takes fewer trades.
  exit_study_fixed.csv    the entries held fixed at the "as identified" trades (which were chosen with the
                          prompt's own bracket). Under a longer exit those positions overlap in the same stock:
                          a re-entry that only exists because the first trade was stopped out is held next to
                          it. Kept as a cross-check; it flatters long exits for screens that re-enter often.

Every variant is also applied to control trades: for each trade, K stocks drawn at random from the strict
universe and bought at the same open, under the same rule (a volatility-scaled bracket uses the control
stock's own volatility). `excess` is the trade minus the mean of its controls. `excess_vq` uses a second set
of controls drawn only from the stocks in the same volatility quintile of the day as the pick, because a
volatile stock under a wide or volatility-scaled exit is not comparable with the average stock. This is a
description of what happened in-sample, not an optimised rule.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import analysis as an
from . import indicators as ind
from . import sim
from . import stats as st
from .run import Run

K_CONTROLS = 5


def atr_pct(p) -> np.ndarray:
    """Wilder ATR(14) as a fraction of the close."""
    pc = ind.shift(p.close, 1)
    with np.errstate(invalid="ignore"):
        tr = np.fmax(p.high - p.low, np.fmax(np.abs(p.high - pc), np.abs(p.low - pc)))
    atr = pd.DataFrame(tr).ewm(alpha=1.0 / 14, adjust=False, min_periods=14).mean().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        return (atr / p.close).astype(np.float32)


def variants(atr: np.ndarray):
    def fixed(tp, sl, horizon=126):
        return lambda t, s: dict(tp=tp, sl=sl, horizon=horizon)

    def scaled(mult):
        def f(t, s):
            a = np.nan_to_num(atr[t, s].astype(np.float64), nan=0.04)
            sl = np.clip(mult * a, 0.04, 0.30)
            return dict(tp=1.5 * sl, sl=sl, horizon=126)
        return f

    return [("+12 % / -8 %", fixed(0.12, 0.08)), ("+15 % / -10 %", fixed(0.15, 0.10)), ("+18 % / -12 %", fixed(0.18, 0.12)),
            ("+24 % / -16 %", fixed(0.24, 0.16)), ("+30 % / -20 %", fixed(0.30, 0.20)),
            ("stop 2 x ATR, target 3 x ATR", scaled(2.0)), ("stop 3 x ATR, target 4.5 x ATR", scaled(3.0)),
            ("stop -8 % only (no target)", fixed(np.inf, 0.08)), ("target +12 % only (no stop)", fixed(0.12, 1.0)),
            ("hold 21 sessions", fixed(np.inf, 1.0, 21)), ("hold 63 sessions", fixed(np.inf, 1.0, 63)),
            ("hold 126 sessions", fixed(np.inf, 1.0, 126))]


def controls(R: Run, t: np.ndarray, k: int, seed: int, sec: np.ndarray | None = None) -> np.ndarray:
    """[n, k] columns of randomly drawn strict-universe stocks with a tradable open on the entry day. With
    `sec` the draw is restricted to the volatility quintile of the day that the trade's own stock is in."""
    rng = np.random.default_rng(seed)
    out = np.zeros((len(t), k), dtype=np.int64)
    T = R.T
    for day in np.unique(t):
        rows = np.flatnonzero(t == day)
        nxt = min(day + 1, T - 1)
        ok = R.U.strict[day] & R.p.real[nxt] & np.isfinite(R.p.open[nxt])
        pool = np.flatnonzero(ok)
        if sec is None:
            out[rows] = pool[rng.integers(0, len(pool), size=(len(rows), k))]
            continue
        q_day = R.volq[day]
        q = q_day[sec[rows]]
        for qq in np.unique(q):
            sub = rows[q == qq]
            pq = np.flatnonzero(ok & (q_day == qq)) if qq >= 0 else pool
            if len(pq) < 2 * k:
                pq = pool
            out[sub] = pq[rng.integers(0, len(pq), size=(len(sub), k))]
    return out


def study(R: Run, D: an.Data, key: str, atr: np.ndarray, group="PRIMARY", k: int = K_CONTROLS,
          single: bool = True) -> list[dict]:
    """`single`: one position per stock under each exit rule (all signals walked); else the arm-A entries."""
    arm = an.default_arm(key)
    if single:
        df, sig = an.signal_rows(D, key, arm, group)
        cand = df.iloc[np.flatnonzero(sig)]
    else:
        cand, _ = an.primary_trades(D, key, arm, group)
    if len(cand) == 0:
        return []
    t = cand["t"].to_numpy(dtype=np.int64)
    s = cand["sec"].to_numpy(dtype=np.int64)
    order = np.lexsort((t, s))
    c = controls(R, t, k, seed=3)
    cv = controls(R, t, k, seed=5, sec=s)
    rows = []
    for name, spec in variants(atr):
        a = sim.bracket_events(R.p, s, t + 1, **spec(t, s))
        ok = np.isfinite(a.ret)
        i = np.flatnonzero(an._deoverlap(s, t, a.exit_idx, ok, order) if single else ok)
        ct = np.repeat(t[i], k)
        r, reason, hold, mae = a.ret[i], a.reason[i], a.hold[i], a.mae[i]
        month = D.month[t[i]]

        def against(cols):
            cs = cols[i].ravel()
            b = sim.bracket_events(R.p, cs, ct + 1, **spec(ct, cs))
            with np.errstate(invalid="ignore"):
                ctrl = np.nanmean(b.ret.reshape(len(i), k), axis=1)
            return b, ctrl, st.boot_mean(np.where(np.isfinite(ctrl), r - ctrl, np.nan), month, D.n_months)

        b, ctrl, bx = against(c)
        _, ctrl_v, bv = against(cv)
        bm = st.boot_mean(r, month, D.n_months)
        rows.append({"scenario": key, "group": group, "exit": name, "n_signals": int(len(t)), "n": int(len(r)),
                     "mean": float(r.mean()), "mean_lo": bm["lo"], "mean_hi": bm["hi"], "median": float(np.median(r)),
                     "win": float((r > 0).mean()), "p10": float(np.percentile(r, 10)), "p90": float(np.percentile(r, 90)),
                     "target": float((reason == sim.TARGET).mean()), "stop": float((reason == sim.STOP).mean()),
                     "time": float((reason == sim.TIME).mean()), "hold": float(hold.mean()),
                     "mae_mean": float(mae.mean()), "mae_worse_than_20pct": float((mae <= -0.20).mean()),
                     "per_session_bps": float(1e4 * r.sum() / max(hold.sum(), 1)),
                     "control_mean": float(np.nanmean(ctrl)), "control_win": float(np.nanmean(b.ret > 0)),
                     "excess": bx["mean"], "ex_lo": bx["lo"], "ex_hi": bx["hi"], "ex_p": bx["p_le0"],
                     "control_vq_mean": float(np.nanmean(ctrl_v)),
                     "excess_vq": bv["mean"], "vq_lo": bv["lo"], "vq_hi": bv["hi"], "vq_p": bv["p_le0"]})
    return rows


def main(data_dir: Path, run_dir: Path, out_dir: Path, total_return: bool = True, fund_dir: str = "fund") -> None:
    R = Run(data_dir, run_dir, total_return=total_return, fund_dir=fund_dir)
    D = an.Data(run_dir)
    atr = atr_pct(R.p)
    if not hasattr(R, "volq"):
        R.volq = R.vol_quintile()
    rows: list[dict] = []
    fixed: list[dict] = []
    for key in an.NAMES:
        if not (D.dir / f"events_{key}.parquet").exists():
            continue
        for g in ["PRIMARY"] + (["SECONDARY"] if an.SECONDARY[key] else []):
            rows += study(R, D, key, atr, g, single=True)
            fixed += study(R, D, key, atr, g, single=False)
        print(key, "done", flush=True)
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(Path(out_dir) / "exit_study.csv", index=False, float_format="%.6g")
    pd.DataFrame(fixed).to_csv(Path(out_dir) / "exit_study_fixed.csv", index=False, float_format="%.6g")


if __name__ == "__main__":
    _args = [a for a in sys.argv[1:] if not a.startswith("--")]
    _fund = [a.split("=")[1] for a in sys.argv[1:] if a.startswith("--fund=")]
    main(Path(_args[0]), Path(_args[1]), Path(_args[2]), total_return="--price-only" not in sys.argv,
         fund_dir=_fund[0] if _fund else "fund")
