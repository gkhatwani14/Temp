"""Point-in-time fundamentals, analyst estimates, Zacks ranks and earnings events on the panel grid.

Source: DoltHub `post-no-preference/earnings` (Zacks-derived). Facts about that data set that shape the
code (all verified on the data, see `METHODOLOGY.md`):

* Statements carry the fiscal period end but no filing date. A row becomes usable `Q_LAG_DAYS` after a
  quarter end, `Q4_LAG_DAYS` after the quarter that closes a fiscal year and `Y_LAG_DAYS` after a
  fiscal-year end (fixed, conservative lags), and never before the earnings date of that period where
  the earnings calendar has one (2020 onwards).
* Rows are keyed by the ticker in use when the row was collected. `resolve()` maps (ticker, date) to the
  security that traded under that ticker on that date.
* Per-share figures and share counts are a mixture of split bases: some rows are as originally reported,
  others were re-collected later and are restated for splits that happened in between. `_split_basis()`
  recovers the basis of every row from the continuity of the (split-adjusted) share count.
* The panel's price factor also holds the adjustment for spin-offs, which lowers the price but leaves the
  share count alone. `share_factors()` separates the two, so that market cap and price multiples before a
  spin-off use the price that was actually paid.
* The vendor fills the current-asset and current-liability lines for banks and insurers, so a classified
  balance sheet does not identify a non-financial company. `financial` is a balance-sheet signature
  (low asset turnover, no fixed assets, liabilities or investments dominating the balance sheet).
* Quarterly cash-flow rows are an inconsistent mix of year-to-date and discrete figures, so free cash
  flow is taken from annual rows only. Depreciation exists only in annual rows.
* Quarterly income-statement rows start in 2016 and are discrete quarters.

Everything returned is a float32 [T, S] array aligned with the panel, holding at row t only information
that was public by the close of session t.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .panel import Panel

Q_LAG_DAYS = 45          # quarter end -> usable
Q4_LAG_DAYS = 75         # fiscal fourth quarter end -> usable (year-end figures are published later)
Y_LAG_DAYS = 90          # fiscal-year end -> usable
STALE_SESSIONS = 330     # a statement value with no newer filing after this many sessions is dropped
SHARES_STALE_SESSIONS = 756
RANK_STALE_DAYS = 21     # a weekly rank / estimate snapshot is used for at most this many calendar days
EARN_MATCH_DAYS = 110    # an earnings date reports the latest fiscal quarter that ended within this window

RANK_MAP = {"Strong Buy": 1, "Buy": 2, "Hold": 3, "Sell": 4, "Strong Sell": 5}
GRADE_MAP = {"A": 1, "B": 2, "C": 3, "D": 4, "F": 5}


# ----------------------------------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------------------------------
def _ns(x) -> pd.Series:
    """Dates as datetime64[ns] (merge keys must share one unit)."""
    return pd.to_datetime(x).astype("datetime64[ns]")


def _read(path: Path, date_cols: list[str]) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=date_cols, keep_default_na=False, na_values=[""], low_memory=False)
    for c in date_cols:
        df[c] = _ns(df[c])
    return df


def month_end_key(d: pd.Series) -> pd.Series:
    """Fiscal periods are month ends; a few rows carry the exact 52/53-week date (e.g. 09-25). Snap to the
    nearest month end so that the same period lines up across tables."""
    d = _ns(d)
    me = d + pd.offsets.MonthEnd(0)
    prev = d - pd.offsets.MonthEnd(1)
    return _ns(pd.Series(np.where(d.dt.day <= 15, prev, me), index=d.index))


class Resolver:
    """(ticker, session index) -> sec_id using the panel's ticker map."""

    def __init__(self, panel: Panel):
        tm = panel.tmap[["sec_id", "ticker", "lo", "hi"]].copy()
        tm["n_bars"] = panel.secs["n_bars"].to_numpy()[tm["sec_id"].to_numpy()]
        tm["listed"] = (panel.secs["kind"].to_numpy()[tm["sec_id"].to_numpy()] == "listed")
        self.tm = tm

    def resolve(self, tickers, idx, allow_next: bool = False) -> np.ndarray:
        """sec_id (or -1). `idx` is the session index on which the ticker must be in use. With
        `allow_next`, a ticker that is not in use on that session resolves to its next holder (statement
        history collected under a ticker the company adopted later)."""
        q = pd.DataFrame({"ticker": np.asarray(tickers), "a": np.asarray(idx, dtype=np.int64)})
        q["row"] = np.arange(len(q))
        m = q.merge(self.tm, on="ticker", how="left")
        inside = (m["lo"] <= m["a"]) & (m["a"] < m["hi"])
        later = m["lo"] > m["a"]
        m["prio"] = np.where(inside, 0, np.where(later & allow_next, 1, 9))
        m["dist"] = np.where(inside, 0, (m["lo"] - m["a"]).abs())
        m = m[m["prio"] < 9].sort_values(["row", "prio", "dist", "listed", "n_bars"],
                                         ascending=[True, True, True, False, False])
        m = m.drop_duplicates("row")
        out = np.full(len(q), -1, dtype=np.int64)
        out[m["row"].to_numpy()] = m["sec_id"].to_numpy().astype(np.int64)
        return out


def to_wide(sec: np.ndarray, idx: np.ndarray, val: np.ndarray, shape: tuple[int, int],
            limit: int | None = STALE_SESSIONS) -> np.ndarray:
    """Step function: value `val` becomes visible for security `sec` at session `idx` and stays until
    replaced (or for `limit` sessions). Rows must be ordered so that the record to keep comes last."""
    T, S = shape
    out = np.full((T, S), np.nan, dtype=np.float32)
    ok = (sec >= 0) & (idx < T) & np.isfinite(val)
    i = np.maximum(idx[ok], 0)
    out[i, sec[ok]] = val[ok].astype(np.float32)
    df = pd.DataFrame(out, copy=False)
    return df.ffill(limit=limit).to_numpy(dtype=np.float32)


def session_on_or_after(dates: pd.DatetimeIndex, d) -> np.ndarray:
    return np.searchsorted(dates.values, np.asarray(pd.to_datetime(d).values, dtype="datetime64[ns]"), side="left")


def session_after(dates: pd.DatetimeIndex, d) -> np.ndarray:
    """First session strictly after calendar date d."""
    return np.searchsorted(dates.values, np.asarray(pd.to_datetime(d).values, dtype="datetime64[ns]"), side="right")


def session_on_or_before(dates: pd.DatetimeIndex, d) -> np.ndarray:
    return session_after(dates, d) - 1


# ----------------------------------------------------------------------------------------------------
# statements
# ----------------------------------------------------------------------------------------------------
_INC = ["sales", "gross_profit", "income_after_depreciation_and_amortization", "interest_expense", "pretax_income",
        "net_income", "income_before_depreciation_and_amortization", "depreciation_and_amortization",
        "average_shares", "diluted_eps_before_non_recurring_items", "diluted_net_eps"]
_BSA = ["cash_and_equivalents", "total_current_assets", "net_property_and_equipment", "investments_and_advances",
        "total_assets"]
_BSL = ["notes_payable", "current_portion_long_term_debt", "current_portion_capital_leases", "total_current_liabilities",
        "mortgages", "convertible_debt", "long_term_debt", "non_current_capital_leases", "total_liabilities"]
_BSE = ["retained_earnings", "total_equity", "shares_outstanding"]
_CF = ["net_cash_from_operating_activities", "property_and_equipment", "depreciation_amortization_and_depletion"]


def _load_table(path: Path, cols: list[str]) -> pd.DataFrame:
    df = _read(path, ["date"])[["act_symbol", "date", "period"] + cols]
    df["pkey"] = month_end_key(df["date"])
    # near-duplicate rows of one period (exact date and snapped date): keep the most complete, fill from the other
    df["nn"] = df[cols].notna().sum(axis=1)
    df = df.sort_values(["act_symbol", "period", "pkey", "nn"], ascending=[True, True, True, False])
    df = df.groupby(["act_symbol", "period", "pkey"], sort=False, as_index=False)[cols].first()
    return df


def load_statements(data_dir: Path) -> pd.DataFrame:
    """One row per (ticker, period type, fiscal period end) with the columns used by the screens."""
    e = Path(data_dir) / "dolt_earnings"
    inc = _load_table(e / "income_statement.csv", _INC)
    bsa = _load_table(e / "balance_sheet_assets.csv", _BSA)
    bsl = _load_table(e / "balance_sheet_liabilities.csv", _BSL)
    bse = _load_table(e / "balance_sheet_equity.csv", _BSE)
    cf = _load_table(e / "cash_flow_statement.csv", _CF)
    key = ["act_symbol", "period", "pkey"]
    df = inc.merge(bsa, on=key, how="outer").merge(bsl, on=key, how="outer").merge(bse, on=key, how="outer")
    df = df.merge(cf, on=key, how="outer")
    return df.sort_values(key).reset_index(drop=True)


# forward share splits come in plain ratios; the price adjustment for a spin-off does not
_PLAIN_FORWARD = np.array(sorted({n / m for m in (1, 2, 3, 4, 5) for n in range(m + 1, 20 * m + 1)}
                                 | {float(n) for n in range(21, 101)}
                                 | {1.0 + k / 100 for k in range(1, 20)} | {1.0 + k / 20 for k in range(1, 20)}))
ARTIFACT_SESSIONS = 126     # two opposite factors this close together cancel out: a data artifact


def _price_only(t_ev: np.ndarray, ratio: np.ndarray) -> np.ndarray:
    """Which factor changes of one security adjust the price without changing the share count.

    `ratio` > 1 is a forward event (price before = price after x ratio). Reverse splits and forward splits
    in a plain ratio are share splits. A forward factor that is no plain ratio (1.323 for Western Digital
    on the day Sandisk was spun off) is a price-only adjustment, unless a factor of the opposite size
    precedes or follows it within half a year (the price history changed scale and came back)."""
    tol = np.where(ratio >= 1.2, 1e-3, 3e-4)
    plain = np.abs(_PLAIN_FORWARD[None, :] / ratio[:, None] - 1.0).min(axis=1) <= tol
    out = (ratio > 1.0) & ~plain
    for i in np.flatnonzero(out):
        for j in (i - 1, i + 1):
            if 0 <= j < len(ratio) and abs(int(t_ev[j]) - int(t_ev[i])) <= ARTIFACT_SESSIONS \
                    and abs(np.log(ratio[i] * ratio[j])) < 0.10:
                out[i] = False
    return out


def share_factors(splitf: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Splits the panel's cumulative price factor into the part that changed the share count and the rest.

    Returns (share_f, spin_f), both float64 [T, S] and NaN outside a security's life:
        reported shares x (basis value of share_f)  = shares on today's basis
        split-adjusted price x spin_f               = price per share on today's share basis
    so that market cap = adjusted price x spin_f x adjusted shares, and splitf = share_f x spin_f."""
    share_f = np.array(splitf, dtype=np.float64)
    spin_f = np.where(np.isfinite(share_f), 1.0, np.nan)
    for s in range(share_f.shape[1]):
        col = share_f[:, s]
        idx = np.flatnonzero(np.isfinite(col))
        if idx.size < 2:
            continue
        v = col[idx]
        ch = np.flatnonzero(np.abs(v[:-1] / v[1:] - 1.0) > 1e-4)
        if ch.size == 0:
            continue
        t_ev = idx[ch + 1]                                   # first session on the new basis
        ratio = v[ch] / v[ch + 1]
        po = _price_only(t_ev, ratio)
        for e, r_ in zip(t_ev[po], ratio[po]):
            col[:e] /= r_
            spin_f[:e, s] *= r_
    return share_f, spin_f


def _filled(col: np.ndarray) -> np.ndarray | None:
    """A factor column with the sessions before the first and after the last bar set to the nearest bar's
    value (statements exist for periods before a listing and after a delisting)."""
    ok = np.isfinite(col)
    if not ok.any():
        return None
    out = np.asarray(pd.Series(col, dtype=np.float64).ffill().bfill())
    return out


BASIS_AMBIGUOUS = 0.35      # no factor keeps the share count within about 40 %: judge by market value instead
SHARE_OUTLIER = np.log(3.0)


def _split_basis(shares: np.ndarray, p_idx: np.ndarray, pub_idx: np.ndarray, sf_col: np.ndarray,
                 px_col: np.ndarray | None = None) -> np.ndarray:
    """Split factor that converts each reported share count to today's basis (shares_adj = shares * f).

    A row for a period ending at session p may be stated on the share basis of any later date (it is
    restated when re-collected after a split), so the admissible factors are the values `sf_col` takes
    from p onwards. Walk from the newest row backwards and pick, for every row, the factor that keeps the
    adjusted share count closest to that of the following row. Where no factor does (a company that issues
    shares heavily between reverse splits), pick the one that keeps the market value closest instead:
    `px_col` is the price per share on today's basis, and new shares sold at the market price leave the
    value of the company roughly where it was. Rows are in chronological order and `sf_col` has no gaps
    (see `_filled`)."""
    n = len(shares)
    f = np.full(n, np.nan)
    T = len(sf_col)
    nxt, nxt_px = np.nan, np.nan
    for i in range(n - 1, -1, -1):
        s = shares[i]
        if not np.isfinite(s) or s <= 0:
            continue
        p = int(min(max(p_idx[i], 0), T - 1))
        cand = np.unique(sf_col[p:])
        cand = cand[np.isfinite(cand)]
        default = float(sf_col[int(min(max(pub_idx[i], 0), T - 1))])     # basis when first published
        if len(cand) == 0:
            continue
        px = float(px_col[p]) if px_col is not None and 0 <= p_idx[i] < T else np.nan
        if len(cand) == 1:
            f[i] = float(cand[0])
        elif not np.isfinite(nxt):
            f[i] = default
        else:
            err = np.abs(np.log(s * cand.astype(np.float64) / nxt))
            if err.min() > BASIS_AMBIGUOUS and np.isfinite(px) and np.isfinite(nxt_px) and px > 0 and nxt_px > 0:
                err = np.abs(np.log(px * s * cand.astype(np.float64) / (nxt_px * nxt)))
            best = err.min()
            tied = cand[err <= best + 0.05]
            f[i] = default if default in tied else float(cand[int(np.argmin(err))])
        nxt = s * f[i]
        nxt_px = px
    return f


def _drop_outliers(adj: np.ndarray, half: int = 4) -> np.ndarray:
    """Adjusted share counts of one security with the rows removed that are more than three times away
    from the median of their neighbours (a count in other units, a row of another share class)."""
    out = adj.copy()
    ok = np.flatnonzero(np.isfinite(adj) & (adj > 0))
    if ok.size < 5:
        return out
    v = np.log(adj[ok])
    for k in range(ok.size):
        h = min(half, k, ok.size - 1 - k)             # as many rows after as before: a steady trend is no outlier
        if h and abs(v[k] - np.median(v[k - h:k + h + 1])) > SHARE_OUTLIER:
            out[ok[k]] = np.nan
    return out


@dataclass
class Statements:
    """Long table of filings attached to securities, with split-consistent per-share data."""
    rows: pd.DataFrame


def attach_statements(stm: pd.DataFrame, panel: Panel, reports: pd.DataFrame | None = None,
                      factors: tuple[np.ndarray, np.ndarray] | None = None) -> pd.DataFrame:
    """`reports`: earnings announcements (sec_id, period_end_date, known_idx) - a statement is not used
    before the session on which its report was public. `factors`: the result of `share_factors`."""
    dates = panel.dates
    T, S = panel.shape
    df = stm.copy()
    # the quarter that closes a fiscal year is published with the annual figures, later than other quarters
    fy_end = df.loc[df["period"] == "Year", ["act_symbol", "pkey"]].drop_duplicates().assign(fy_end=True)
    df = df.merge(fy_end, on=["act_symbol", "pkey"], how="left")
    q4 = (df["period"] == "Quarter") & df["fy_end"].notna()
    df = df.drop(columns="fy_end")
    lag = np.where(df["period"] == "Year", Y_LAG_DAYS, np.where(q4, Q4_LAG_DAYS, Q_LAG_DAYS))
    df["avail_date"] = df["pkey"] + pd.to_timedelta(lag, unit="D")
    df["a_idx"] = session_on_or_after(dates, df["avail_date"])          # usable at the close of this session
    df["p_idx"] = session_on_or_after(dates, df["pkey"])
    res = Resolver(panel)
    df["sec_id"] = res.resolve(df["act_symbol"].to_numpy(), np.minimum(df["a_idx"].to_numpy(), T - 1), allow_next=True)
    df = df[df["sec_id"] >= 0].copy()
    if reports is not None and len(reports):
        rp = reports.dropna(subset=["period_end_date"])[["sec_id", "period_end_date", "known_idx"]].copy()
        rp["pkey"] = month_end_key(rp["period_end_date"])
        rp = rp.groupby(["sec_id", "pkey"], as_index=False)["known_idx"].max().rename(columns={"known_idx": "rep_idx"})
        df = df.merge(rp, on=["sec_id", "pkey"], how="left")
        late = df["rep_idx"].notna() & (df["rep_idx"] > df["a_idx"]) & (df["rep_idx"] - df["a_idx"] <= 60)
        df.loc[late, "a_idx"] = df.loc[late, "rep_idx"].astype(np.int64)
        df = df.drop(columns="rep_idx")
    # the same period can arrive under two tickers of one company: keep the most complete row
    num = [c for c in df.columns if c not in ("act_symbol", "period", "pkey", "avail_date", "a_idx", "p_idx", "sec_id")]
    df["nn"] = df[num].notna().sum(axis=1)
    df = df.sort_values(["sec_id", "period", "pkey", "nn"], ascending=[True, True, True, False])
    df = df.drop_duplicates(["sec_id", "period", "pkey"]).drop(columns="nn")
    df = df.sort_values(["sec_id", "pkey", "period"]).reset_index(drop=True)      # 'Quarter' < 'Year' at equal dates

    # ---- split basis of share counts (balance sheet) and of the income statement (avg shares, EPS)
    sf, spin = share_factors(panel.splitf) if factors is None else factors
    px_close = panel.px_close
    f_bs = np.full(len(df), np.nan)
    f_inc = np.full(len(df), np.nan)
    sec = df["sec_id"].to_numpy()
    bounds = np.flatnonzero(np.r_[True, sec[1:] != sec[:-1], True])
    sh = df["shares_outstanding"].to_numpy(dtype=np.float64)
    av = df["average_shares"].to_numpy(dtype=np.float64)
    p_idx = df["p_idx"].to_numpy()
    a_idx = df["a_idx"].to_numpy()
    for b0, b1 in zip(bounds[:-1], bounds[1:]):
        col = _filled(np.asarray(sf[:, sec[b0]], dtype=np.float64))
        if col is None:
            continue
        if col.min() == col.max():                    # never split inside the panel
            f_bs[b0:b1] = col[0]
            f_inc[b0:b1] = col[0]
            continue
        px = np.asarray(px_close[:, sec[b0]], dtype=np.float64) * spin[:, sec[b0]]
        f_bs[b0:b1] = _split_basis(sh[b0:b1], p_idx[b0:b1], a_idx[b0:b1], col, px)
        f_inc[b0:b1] = _split_basis(av[b0:b1], p_idx[b0:b1], a_idx[b0:b1], col, px)
    df["f_bs"] = f_bs
    df["f_inc"] = f_inc
    sh_adj, av_adj = sh * f_bs, av * f_inc
    for b0, b1 in zip(bounds[:-1], bounds[1:]):       # rows are in period order inside a security
        sh_adj[b0:b1] = _drop_outliers(sh_adj[b0:b1])
        av_adj[b0:b1] = _drop_outliers(av_adj[b0:b1])
    df["shares_adj"] = sh_adj
    df["avg_shares_adj"] = av_adj
    # prefer the balance-sheet count; fall back to the weighted average diluted count
    df["shares_best"] = df["shares_adj"].where(df["shares_adj"] > 0, df["avg_shares_adj"])
    eps = df["diluted_eps_before_non_recurring_items"].where(df["diluted_eps_before_non_recurring_items"].notna(),
                                                             df["diluted_net_eps"])
    df["eps_adj"] = eps / df["f_inc"]
    df["eps_gaap_adj"] = df["diluted_net_eps"] / df["f_inc"]
    return df


FIN_MAX_TURNOVER = 0.35     # sales / total assets
FIN_MAX_FIXED = 0.10        # net property and equipment / total assets
FIN_MIN_LIAB = 0.75         # total liabilities / total assets
FIN_MIN_INVEST = 0.50       # investments and advances / total assets


def financial_flag(ev: pd.DataFrame) -> pd.Series:
    """1.0 for securities whose balance sheet is that of a bank, insurer, broker, lender or property trust
    in most of their filings, 0.0 for the others, NaN where no filing allows the test.

    The signature: next to no fixed assets (below 10 % of total assets), and either investments make up more
    than half of the assets (insurers, property trusts) or the assets turn over slowly (sales below 35 % of
    assets) against liabilities above 75 % of assets (banks, brokers, lenders). A bank whose liabilities are
    not reported qualifies on sales below 10 % of assets. Altman's Z is not defined for these companies. The label is one per security (the majority of its filings): an
    industry does not change from quarter to quarter, and it is public knowledge at any date."""
    ta = ev["total_assets"]
    turn = ev["sales_best"] / ta
    fixed = ev["net_property_and_equipment"].fillna(0.0) / ta
    liab = ev["total_liabilities"] / ta
    invest = ev["investments_and_advances"].fillna(0.0) / ta
    levered = (turn < FIN_MAX_TURNOVER) & ((liab > FIN_MIN_LIAB) | (liab.isna() & (turn < 0.10)))
    row = ((fixed < FIN_MAX_FIXED) & (levered | (invest > FIN_MIN_INVEST))).astype(float).where(turn.notna() & (ta > 0))
    share = row.groupby(ev["sec_id"]).transform("mean")
    return (share > 0.5).astype(float).where(share.notna())


def _debt(df: pd.DataFrame) -> pd.Series:
    parts = ["notes_payable", "current_portion_long_term_debt", "current_portion_capital_leases", "mortgages",
             "convertible_debt", "long_term_debt", "non_current_capital_leases"]
    d = df[parts].fillna(0.0).sum(axis=1)
    return d.where(df[parts].notna().any(axis=1) | df["total_liabilities"].notna())


def derive(df: pd.DataFrame) -> pd.DataFrame:
    """Per-filing state: latest fiscal-year figures, trailing-twelve-month figures and the latest balance
    sheet as they stood when each filing became available."""
    df = df.copy()
    df["debt"] = _debt(df)
    df["ebit"] = df["income_after_depreciation_and_amortization"]
    da = df["depreciation_and_amortization"].where(df["depreciation_and_amortization"].notna(),
                                                   df["depreciation_amortization_and_depletion"])
    df["da"] = da
    ebitda = df["income_before_depreciation_and_amortization"]
    df["ebitda"] = ebitda.where(ebitda.notna(), df["ebit"] + da)
    capex = df["property_and_equipment"].fillna(0.0)
    df["fcf"] = df["net_cash_from_operating_activities"] + capex

    yr = df[df["period"] == "Year"].copy()
    qt = df[df["period"] == "Quarter"].copy()

    # ---- fiscal-year block: growth and margin history
    yr = yr.sort_values(["sec_id", "pkey"])
    g = yr.groupby("sec_id", sort=False)
    for k in (1, 2, 3):
        yr[f"pkey_m{k}"] = g["pkey"].shift(k)
        yr[f"eps_m{k}"] = g["eps_adj"].shift(k)
        yr[f"gm_m{k}"] = g["gross_profit"].shift(k) / g["sales"].shift(k)
        yr[f"om_m{k}"] = g["ebit"].shift(k) / g["sales"].shift(k)
    yrs3 = (yr["pkey"] - yr["pkey_m3"]).dt.days
    ok3 = yrs3.between(3 * 365 - 25, 3 * 365 + 25)                       # exactly three fiscal years earlier
    ratio = yr["eps_adj"] / yr["eps_m3"]
    cagr = np.where(ok3 & (yr["eps_adj"] > 0) & (yr["eps_m3"] > 0), ratio ** (1 / 3) - 1, np.nan)
    # both EPS present but base or current non-positive -> growth undefined -> fails the gate (coded -1)
    undefined = ok3 & yr["eps_adj"].notna() & yr["eps_m3"].notna() & ((yr["eps_adj"] <= 0) | (yr["eps_m3"] <= 0))
    yr["eps_cagr3"] = np.where(undefined, -1.0, cagr)
    cont = ((yr["pkey"] - yr["pkey_m1"]).dt.days.between(340, 390) & (yr["pkey_m1"] - yr["pkey_m2"]).dt.days.between(340, 390)
            & (yr["pkey_m2"] - yr["pkey_m3"]).dt.days.between(340, 390))
    yr["gm_avg3"] = yr[["gm_m1", "gm_m2", "gm_m3"]].mean(axis=1).where(cont)
    yr["om_avg3"] = yr[["om_m1", "om_m2", "om_m3"]].mean(axis=1).where(cont)
    ycols = {"fcf": "fcf_fy", "ebit": "ebit_fy", "ebitda": "ebitda_fy", "da": "da_fy", "interest_expense": "int_fy",
             "sales": "sales_fy", "gross_profit": "gp_fy", "eps_adj": "eps_fy", "eps_gaap_adj": "eps_gaap_fy",
             "eps_cagr3": "eps_cagr3", "gm_avg3": "gm_avg3", "om_avg3": "om_avg3", "net_income": "ni_fy"}
    yr_out = yr[["sec_id", "period", "pkey", "a_idx"]].copy()
    for src, dst in ycols.items():
        yr_out[dst] = yr[src].to_numpy()
    yr_out["fy_pkey"] = yr["pkey"].to_numpy()

    # ---- trailing twelve months from four consecutive discrete quarters
    qt = qt.sort_values(["sec_id", "pkey"])
    gq = qt.groupby("sec_id", sort=False)
    span = (qt["pkey"] - gq["pkey"].shift(3)).dt.days
    full = span.between(255, 290)
    tcols = {"sales": "sales_ttm", "ebit": "ebit_ttm", "interest_expense": "int_ttm", "gross_profit": "gp_ttm",
             "eps_adj": "eps_ttm", "eps_gaap_adj": "eps_gaap_ttm", "net_income": "ni_ttm"}
    qt_out = qt[["sec_id", "period", "pkey", "a_idx"]].copy()
    for src, dst in tcols.items():
        s = gq[src].rolling(4, min_periods=4).sum().reset_index(level=0, drop=True)
        qt_out[dst] = s.where(full).reindex(qt.index).to_numpy()
    qt_out["ttm_pkey"] = qt["pkey"].where(full & qt_out["sales_ttm"].notna()).to_numpy()

    # ---- balance sheet (any filing)
    bcols = ["cash_and_equivalents", "total_current_assets", "net_property_and_equipment", "investments_and_advances",
             "total_assets", "total_current_liabilities", "total_liabilities", "retained_earnings", "total_equity", "debt"]
    bs = df[["sec_id", "period", "pkey", "a_idx"] + bcols].copy()
    bs = bs[bs["total_assets"].notna()]
    bs["bs_pkey"] = bs["pkey"]
    # share count: any filing that states one (balance sheet first, weighted average otherwise)
    shr = df.loc[df["shares_best"] > 0, ["sec_id", "period", "pkey", "a_idx", "shares_best"]].copy()

    # ---- event stream per security in order of availability; carry the latest of each block forward
    ev = pd.concat([yr_out, qt_out, bs, shr], ignore_index=True, sort=False)
    ev = ev.sort_values(["sec_id", "a_idx", "pkey", "period"]).reset_index(drop=True)
    carry = [c for c in ev.columns if c not in ("sec_id", "period", "pkey", "a_idx")]
    ev[carry] = ev.groupby("sec_id", sort=False)[carry].ffill()
    # freshest income figures: TTM when it is at least as recent as the last fiscal year
    use_ttm = ev["ttm_pkey"].notna() & (ev["fy_pkey"].isna() | (ev["ttm_pkey"] >= ev["fy_pkey"]))
    for base in ("sales", "ebit", "int", "gp", "eps", "eps_gaap", "ni"):
        ev[f"{base}_best"] = np.where(use_ttm & ev[f"{base}_ttm"].notna(), ev[f"{base}_ttm"], ev[f"{base}_fy"])
    # EBITDA: depreciation exists only in annual rows -> TTM EBIT plus last fiscal-year D&A
    ev["ebitda_best"] = np.where(use_ttm & ev["ebit_ttm"].notna() & ev["da_fy"].notna(), ev["ebit_ttm"] + ev["da_fy"],
                                 ev["ebitda_fy"])

    ta = ev["total_assets"]
    classified = (ev["total_current_assets"] > 0) & (ev["total_current_liabilities"] > 0)
    ev["classified"] = classified.astype(float)
    ev["financial"] = financial_flag(ev)
    wc = ev["total_current_assets"] - ev["total_current_liabilities"]
    # Altman Z without the market-value term (added per day): 1.2 WC/TA + 1.4 RE/TA + 3.3 EBIT/TA + 1.0 Sales/TA
    ev["z_book"] = (1.2 * wc / ta + 1.4 * ev["retained_earnings"] / ta + 3.3 * ev["ebit_best"] / ta
                    + 1.0 * ev["sales_best"] / ta).where(classified & (ta > 0))
    ev["net_debt"] = ev["debt"] - ev["cash_and_equivalents"].fillna(0.0)
    nd, eb = ev["net_debt"], ev["ebitda_best"]
    intr = ev["int_best"].abs()
    cover = np.where(intr > 0, ev["ebit_best"] / intr, np.where(ev["ebit_best"] > 0, np.inf, -np.inf))
    lev = (nd <= 0) | ((eb > 0) & (nd / eb < 0.5)) | ((eb > 0) & (nd / eb < 2.5) & (cover > 5))
    known = nd.notna() & ((nd <= 0) | eb.notna())
    ev["lev_pass"] = np.where(known, lev.astype(float), np.nan)
    ev["nd_ebitda"] = np.where(eb > 0, nd / eb, np.nan)
    ev["int_cover"] = np.where(np.isfinite(cover), cover, np.where(cover > 0, 999.0, -999.0))
    de = ev["debt"] / ev["total_equity"]
    cr = ev["total_current_assets"] / ev["total_current_liabilities"]
    ev["de_cr"] = np.where(ev["total_equity"].notna() & ev["debt"].notna(),
                           ((ev["total_equity"] > 0) & (de < 1.0) & classified & (cr > 1.2)).astype(float), np.nan)
    gm = ev["gp_best"] / ev["sales_best"]
    om = ev["ebit_best"] / ev["sales_best"]
    mk = (gm.notna() & ev["gm_avg3"].notna()) | (om.notna() & ev["om_avg3"].notna())
    ev["margin_up"] = np.where(mk, ((gm > ev["gm_avg3"]) | (om > ev["om_avg3"])).astype(float), np.nan)
    ev["fcf_pos"] = np.where(ev["fcf_fy"].notna(), (ev["fcf_fy"] > 0).astype(float), np.nan)
    return ev


WIDE_FIELDS = ["shares_best", "fcf_pos", "z_book", "total_liabilities", "lev_pass", "eps_cagr3", "eps_best", "eps_gaap_best",
               "de_cr", "margin_up", "classified", "financial", "net_debt", "ebitda_best", "nd_ebitda", "int_cover",
               "sales_best"]


def statement_panels(ev: pd.DataFrame, shape: tuple[int, int]) -> dict[str, np.ndarray]:
    sec = ev["sec_id"].to_numpy()
    idx = ev["a_idx"].to_numpy()
    # share counts move slowly and the vendor history has holes: keep the last count for up to three years
    return {c: to_wide(sec, idx, ev[c].to_numpy(dtype=np.float64), shape,
                       limit=SHARES_STALE_SESSIONS if c == "shares_best" else STALE_SESSIONS) for c in WIDE_FIELDS}


# ----------------------------------------------------------------------------------------------------
# Zacks rank / style scores
# ----------------------------------------------------------------------------------------------------
def _limit_sessions(days: int) -> int:
    return int(round(days * 5 / 7))


def rank_panels(data_dir: Path, panel: Panel) -> dict[str, np.ndarray]:
    """Weekly snapshots. A snapshot dated D is visible from the first session after D."""
    rk = _read(Path(data_dir) / "dolt_earnings" / "rank_score.csv", ["date"])
    dates = panel.dates
    T, S = panel.shape
    rk["u_idx"] = session_after(dates, rk["date"])
    rk = rk[rk["u_idx"] < T].copy()
    rk["sec_id"] = Resolver(panel).resolve(rk["act_symbol"].to_numpy(), rk["u_idx"].to_numpy())
    rk = rk[rk["sec_id"] >= 0].sort_values(["sec_id", "date"])
    lim = _limit_sessions(RANK_STALE_DAYS)
    sec, idx = rk["sec_id"].to_numpy(), rk["u_idx"].to_numpy()
    out = {"zrank": to_wide(sec, idx, rk["rank"].map(RANK_MAP).to_numpy(dtype=np.float64), (T, S), lim)}
    for c in ("value", "growth", "momentum", "vgm"):
        out["z_" + c] = to_wide(sec, idx, rk[c].map(GRADE_MAP).to_numpy(dtype=np.float64), (T, S), lim)
    return out


# ----------------------------------------------------------------------------------------------------
# consensus estimates
# ----------------------------------------------------------------------------------------------------
def estimates_long(data_dir: Path, panel: Panel, share_f: np.ndarray | None = None) -> pd.DataFrame:
    """Annual consensus EPS snapshots attached to securities: sec_id, date, u_idx (first session on which
    the snapshot is visible), period ('Current Year' / 'Next Year'), period_end_date, cons_adj (today's
    share basis), count."""
    e = Path(data_dir) / "dolt_earnings"
    pq = e / "eps_estimate.parquet"
    if pq.exists():
        est = pd.read_parquet(pq)
    else:
        est = _read(e / "eps_estimate.csv", ["date", "period_end_date"])
    est["date"] = _ns(est["date"])
    est["period_end_date"] = _ns(est["period_end_date"])
    est = est[est["period"].isin(["Current Year", "Next Year"])][["date", "act_symbol", "period", "period_end_date",
                                                                  "consensus", "count"]]
    dates = panel.dates
    T, S = panel.shape
    est["u_idx"] = session_after(dates, est["date"])
    est = est[est["u_idx"] < T].copy()
    est["sec_id"] = Resolver(panel).resolve(est["act_symbol"].to_numpy(), est["u_idx"].to_numpy())
    est = est[est["sec_id"] >= 0].copy()
    # consensus is quoted on the share basis of the snapshot date -> convert to today's basis
    sf = share_factors(panel.splitf)[0] if share_f is None else share_f
    sec = est["sec_id"].to_numpy()
    b_idx = np.clip(session_on_or_before(dates, est["date"]), 0, T - 1)
    f = sf[b_idx, sec].astype(np.float64)
    nxt = sf[np.clip(b_idx + 1, 0, T - 1), sec].astype(np.float64)        # snapshot dated just before the first bar
    f = np.where(np.isfinite(f), f, nxt)
    est["cons_adj"] = est["consensus"] / f
    return est.drop(columns=["consensus", "act_symbol"]).reset_index(drop=True)


def estimate_panels(est: pd.DataFrame, panel: Panel) -> dict[str, np.ndarray]:
    """FY1 / FY2 consensus EPS (today's split basis), number of estimates and the 13-week / 4-week revision
    of the FY1 consensus. Visible from the first session after the snapshot date."""
    T, S = panel.shape

    cur = est[est["period"] == "Current Year"].sort_values(["sec_id", "date"])
    nxt = est[est["period"] == "Next Year"].sort_values(["sec_id", "date"])
    # revision of the *same fiscal year* against the snapshot ~13 weeks earlier (whatever its label then)
    hist = est[["sec_id", "period_end_date", "date", "cons_adj"]].dropna().rename(columns={"date": "date_then",
                                                                                         "cons_adj": "cons_then"})
    left = cur[["sec_id", "period_end_date", "date", "cons_adj", "u_idx"]].dropna(subset=["cons_adj"]).copy()

    def revision(days: int, tol: int) -> np.ndarray:
        lf = left.copy()
        lf["target"] = lf["date"] - pd.Timedelta(days=days)
        lf = lf.sort_values("target")
        m = pd.merge_asof(lf, hist.sort_values("date_then"), left_on="target", right_on="date_then",
                          by=["sec_id", "period_end_date"], direction="nearest", tolerance=pd.Timedelta(days=tol))
        m = m.sort_values(["sec_id", "date"])
        rev = (m["cons_adj"] - m["cons_then"]) / m["cons_then"].abs()
        rev = rev.where(m["cons_then"].abs() >= 0.05)                      # tiny bases give meaningless ratios
        return m["sec_id"].to_numpy(), m["u_idx"].to_numpy(), rev.to_numpy(dtype=np.float64)

    lim = _limit_sessions(RANK_STALE_DAYS)
    out = {
        "fy1": to_wide(cur["sec_id"].to_numpy(), cur["u_idx"].to_numpy(), cur["cons_adj"].to_numpy(dtype=np.float64), (T, S), lim),
        "fy2": to_wide(nxt["sec_id"].to_numpy(), nxt["u_idx"].to_numpy(), nxt["cons_adj"].to_numpy(dtype=np.float64), (T, S), lim),
        "n_est": to_wide(cur["sec_id"].to_numpy(), cur["u_idx"].to_numpy(), cur["count"].to_numpy(dtype=np.float64), (T, S), lim),
    }
    s, i, v = revision(91, 10)
    out["rev13w"] = to_wide(s, i, v, (T, S), lim)
    s, i, v = revision(28, 5)
    out["rev4w"] = to_wide(s, i, v, (T, S), lim)
    return out


# ----------------------------------------------------------------------------------------------------
# earnings announcements
# ----------------------------------------------------------------------------------------------------
def earnings_events(data_dir: Path, panel: Panel) -> pd.DataFrame:
    """One row per (security, announcement) from the earnings calendar (2020-01 onwards), with the
    consensus surprise of the quarter it reported.

    r_idx     reaction session: the announcement day for 'Before market open', the next session for
              'After market close'; for an unknown time of day the busier of the two sessions.
    known_idx first session at whose close the reaction session can be identified without hindsight."""
    e = Path(data_dir) / "dolt_earnings"
    cal = _read(e / "earnings_calendar.csv", ["date"]).drop_duplicates(["act_symbol", "date"])
    hist = _read(e / "eps_history.csv", ["period_end_date"]).dropna(subset=["reported"])
    dates = panel.dates
    T, S = panel.shape
    d0 = session_on_or_after(dates, cal["date"])
    cal = cal[d0 < T - 1].copy()
    d0 = session_on_or_after(dates, cal["date"])
    on_session = dates.values[d0] == cal["date"].values.astype("datetime64[ns]")
    cal["sec_id"] = Resolver(panel).resolve(cal["act_symbol"].to_numpy(), d0)
    when = cal["when"].fillna("").to_numpy()
    bmo = when == "Before market open"
    amc = when == "After market close"
    # an announcement dated on a non-session day reacts on the next session whatever its time of day
    r_bmo = d0
    r_amc = np.where(on_session, d0 + 1, d0)
    vol = panel.volume
    sec = cal["sec_id"].to_numpy()
    okc = sec >= 0
    v0 = np.where(okc, vol[np.minimum(d0, T - 1), np.maximum(sec, 0)], np.nan)
    v1 = np.where(okc, vol[np.minimum(d0 + 1, T - 1), np.maximum(sec, 0)], np.nan)
    r_unk = np.where(on_session & (v1 > v0), d0 + 1, d0)
    cal["r_idx"] = np.where(bmo, r_bmo, np.where(amc, r_amc, r_unk))
    cal["known_idx"] = np.where(bmo | amc, cal["r_idx"], np.where(on_session, d0 + 1, d0))
    cal["timing"] = np.where(bmo, "bmo", np.where(amc, "amc", "unknown"))
    cal = cal[okc & (cal["r_idx"] < T)].copy()

    # the fiscal quarter each announcement reports: latest period end before the date, within the window
    hist = hist.sort_values("period_end_date")
    cal = cal.sort_values("date")
    m = pd.merge_asof(cal, hist, left_on="date", right_on="period_end_date", by="act_symbol", direction="backward",
                      allow_exact_matches=False, tolerance=pd.Timedelta(days=EARN_MATCH_DAYS))
    # two calendar rows for one quarter (a rescheduled date left behind): keep the later one
    m = m.sort_values(["sec_id", "period_end_date", "date"])
    has_q = m["period_end_date"].notna()
    m = pd.concat([m[has_q].drop_duplicates(["sec_id", "period_end_date"], keep="last"), m[~has_q]])
    m["surprise"] = (m["reported"] - m["estimate"]) / m["estimate"].abs()
    m.loc[m["estimate"].abs() < 0.01, "surprise"] = np.nan
    m["surprise_abs"] = m["reported"] - m["estimate"]
    return m.sort_values(["sec_id", "date"]).reset_index(drop=True)


def earnings_features(ev: pd.DataFrame, data_dir: Path, panel: Panel, stm: pd.DataFrame, est: pd.DataFrame,
                      window: int = 10) -> pd.DataFrame:
    """Adds to each announcement: the previous quarter's surprise, revenue against consensus, the operating
    margin of the reported quarter against the same quarter a year earlier, and - for each of the `window`
    sessions from the reaction day - the change of the FY1 consensus EPS since the last pre-report
    snapshot, as far as a post-report snapshot was already visible on that session (`fy1rev_k`)."""
    dates = panel.dates
    T, S = panel.shape
    ev = ev.sort_values(["sec_id", "date"]).reset_index(drop=True)
    ev["event_id"] = np.arange(len(ev))
    g = ev.groupby("sec_id", sort=False)
    ev["prev_surprise"] = g["surprise"].shift(1)
    ev["prev_surprise_abs"] = g["surprise_abs"].shift(1)
    ev["prev_gap_days"] = (ev["date"] - g["date"].shift(1)).dt.days
    # the quarter before the reported one, from the surprise history (it reaches back further than the
    # calendar, whose first season would otherwise have no previous quarter)
    h = _read(Path(data_dir) / "dolt_earnings" / "eps_history.csv", ["period_end_date"]).dropna(subset=["reported", "estimate"])
    h = h.sort_values(["act_symbol", "period_end_date"]).drop_duplicates(["act_symbol", "period_end_date"], keep="last")
    gh = h.groupby("act_symbol", sort=False)
    gap = (h["period_end_date"] - gh["period_end_date"].shift(1)).dt.days
    h["prev_q_surprise_abs"] = (gh["reported"].shift(1) - gh["estimate"].shift(1)).where(gap.between(60, 125))
    ev = ev.merge(h[["act_symbol", "period_end_date", "prev_q_surprise_abs"]], on=["act_symbol", "period_end_date"], how="left")

    # ---- revenue against the last pre-report consensus for the reported quarter
    path = Path(data_dir) / "dolt_earnings" / "sales_estimate.csv"
    import pyarrow.compute as pc
    import pyarrow.csv as pacsv
    tb = pacsv.read_csv(path, convert_options=pacsv.ConvertOptions(
        include_columns=["date", "act_symbol", "period", "period_end_date", "consensus"]))
    tb = tb.filter(pc.equal(tb["period"], "Current Quarter"))
    se = tb.to_pandas()
    se["date"] = _ns(se["date"])
    se["pkey"] = month_end_key(_ns(se["period_end_date"]))
    se = se.dropna(subset=["consensus"]).rename(columns={"date": "snap_date", "consensus": "rev_cons"})
    q = ev.dropna(subset=["period_end_date"])[["event_id", "act_symbol", "date", "period_end_date", "sec_id"]].copy()
    q["pkey"] = month_end_key(q["period_end_date"])
    q["date"] = _ns(q["date"])
    m = pd.merge_asof(q.sort_values("date"), se.sort_values("snap_date")[["act_symbol", "pkey", "snap_date", "rev_cons"]],
                      left_on="date", right_on="snap_date", by=["act_symbol", "pkey"], direction="backward",
                      allow_exact_matches=False, tolerance=pd.Timedelta(days=45))
    qs = stm[stm["period"] == "Quarter"][["sec_id", "pkey", "sales", "income_after_depreciation_and_amortization"]].copy()
    qs = qs.rename(columns={"income_after_depreciation_and_amortization": "ebit_q", "sales": "sales_q"})
    qs["pkey"] = qs["pkey"].astype("datetime64[ns]")
    m["pkey"] = m["pkey"].astype("datetime64[ns]")
    m = m.merge(qs, on=["sec_id", "pkey"], how="left")
    ly = qs.rename(columns={"sales_q": "sales_ly", "ebit_q": "ebit_ly"}).copy()
    ly["pkey"] = month_end_key(ly["pkey"] + pd.DateOffset(years=1))
    m = m.merge(ly, on=["sec_id", "pkey"], how="left")
    m["rev_beat"] = np.where(m["sales_q"].notna() & m["rev_cons"].notna(), (m["sales_q"] > m["rev_cons"]).astype(float), np.nan)
    opm, opm_ly = m["ebit_q"] / m["sales_q"], m["ebit_ly"] / m["sales_ly"]
    okm = opm.notna() & opm_ly.notna() & (m["sales_q"] > 0) & (m["sales_ly"] > 0)
    m["opm_up"] = np.where(okm, (opm > opm_ly).astype(float), np.nan)
    ev = ev.merge(m[["event_id", "rev_cons", "sales_q", "rev_beat", "opm_up"]], on="event_id", how="left")

    # ---- FY1 consensus since the report
    est = est.copy()
    est["date"] = _ns(est["date"])
    est["period_end_date"] = _ns(est["period_end_date"])
    cur = est[est["period"] == "Current Year"][["sec_id", "date", "u_idx", "period_end_date", "cons_adj"]].dropna()
    allp = est[["sec_id", "date", "period_end_date", "cons_adj"]].dropna()
    e2 = ev[["event_id", "sec_id", "date", "r_idx"]].copy()
    e2["date"] = _ns(e2["date"])
    e2["r_date"] = _ns(pd.Series(dates.values[np.clip(e2["r_idx"].to_numpy(), 0, T - 1)], index=e2.index))
    # last snapshot strictly before the announcement date
    snaps = allp[["sec_id", "date"]].drop_duplicates().rename(columns={"date": "pre_date"}).sort_values("pre_date")
    e2 = pd.merge_asof(e2.sort_values("date"), snaps, left_on="date", right_on="pre_date", by="sec_id",
                       direction="backward", allow_exact_matches=False, tolerance=pd.Timedelta(days=21))
    post = e2.merge(cur.rename(columns={"date": "post_date", "cons_adj": "cons_post"}), on="sec_id", how="inner")
    post = post[(post["post_date"] >= post["r_date"]) & (post["u_idx"] <= post["r_idx"] + window - 1)]
    pre = allp.rename(columns={"date": "pre_date", "cons_adj": "cons_pre"})
    post = post.merge(pre, on=["sec_id", "pre_date", "period_end_date"], how="left")
    post["rev"] = (post["cons_post"] - post["cons_pre"]) / post["cons_pre"].abs()
    post.loc[post["cons_pre"].abs() < 0.05, "rev"] = np.nan
    post["k"] = np.maximum(post["u_idx"] - post["r_idx"], 0)
    post = post.dropna(subset=["rev"]).sort_values(["event_id", "post_date"])
    arr = np.full((len(ev), window), np.nan)
    for eid, k, rv in zip(post["event_id"].to_numpy(), post["k"].to_numpy(), post["rev"].to_numpy()):
        arr[eid, int(k):] = rv                          # the latest visible snapshot overrides earlier ones
    for k in range(window):
        ev[f"fy1rev_{k}"] = arr[:, k]
    return ev


def last_surprise_panel(data_dir: Path, panel: Panel, ev: pd.DataFrame) -> dict[str, np.ndarray]:
    """Surprise of the latest reported quarter as known at each session. With a calendar date (2020+): from
    the session after the reaction day. Without one: from 45 days after the quarter end."""
    dates = panel.dates
    T, S = panel.shape
    hist = _read(Path(data_dir) / "dolt_earnings" / "eps_history.csv", ["period_end_date"]).dropna(subset=["reported", "estimate"])
    hist["a_idx"] = session_on_or_after(dates, hist["period_end_date"] + pd.Timedelta(days=Q_LAG_DAYS))
    hist = hist[hist["a_idx"] < T].copy()
    hist["sec_id"] = Resolver(panel).resolve(hist["act_symbol"].to_numpy(), hist["a_idx"].to_numpy())
    hist = hist[hist["sec_id"] >= 0]
    have = ev.dropna(subset=["period_end_date"])[["sec_id", "period_end_date", "r_idx"]].copy()
    have["period_end_date"] = _ns(have["period_end_date"])
    hist = hist.merge(have, on=["sec_id", "period_end_date"], how="left")
    hist["use_idx"] = np.where(hist["r_idx"].notna(), hist["r_idx"] + 1, hist["a_idx"]).astype(np.int64)
    hist["surprise"] = (hist["reported"] - hist["estimate"]) / hist["estimate"].abs()
    hist["beat"] = (hist["reported"] > hist["estimate"]).astype(float)
    hist = hist.sort_values(["sec_id", "period_end_date"])
    sec, idx = hist["sec_id"].to_numpy(), hist["use_idx"].to_numpy()
    return {"last_beat": to_wide(sec, idx, hist["beat"].to_numpy(), (T, S), limit=140)}


# ----------------------------------------------------------------------------------------------------
# cache
# ----------------------------------------------------------------------------------------------------
def build_all(data_dir: Path, panel: Panel, out_dir: Path) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    share_f, spin_f = share_factors(panel.splitf)
    np.save(out_dir / "spinf.npy", spin_f.astype(np.float32))
    stm = attach_statements(load_statements(data_dir), panel, reports=earnings_events(data_dir, panel),
                            factors=(share_f, spin_f))
    del spin_f
    stm.to_parquet(out_dir / "statements.parquet", index=False)
    ev = derive(stm)
    ev.to_parquet(out_dir / "statement_events.parquet", index=False)
    for k, v in statement_panels(ev, panel.shape).items():
        np.save(out_dir / f"{k}.npy", v)
    for k, v in rank_panels(data_dir, panel).items():
        np.save(out_dir / f"{k}.npy", v)
    est = estimates_long(data_dir, panel, share_f)
    del share_f
    est.to_parquet(out_dir / "estimates_long.parquet", index=False)
    for k, v in estimate_panels(est, panel).items():
        np.save(out_dir / f"{k}.npy", v)
    build_events(data_dir, panel, out_dir)


def build_events(data_dir: Path, panel: Panel, out_dir: Path) -> None:
    out_dir = Path(out_dir)
    stm = pd.read_parquet(out_dir / "statements.parquet")
    stm["pkey"] = _ns(stm["pkey"])
    est = pd.read_parquet(out_dir / "estimates_long.parquet")
    ev = earnings_features(earnings_events(data_dir, panel), data_dir, panel, stm, est)
    ev.to_parquet(out_dir / "earnings_events.parquet", index=False)
    for k, v in last_surprise_panel(data_dir, panel, ev).items():
        np.save(out_dir / f"{k}.npy", v)


class Fund:
    """Lazy, memory-mapped access to the cached arrays."""

    def __init__(self, cache_dir: Path):
        self.dir = Path(cache_dir)
        self._c: dict[str, np.ndarray] = {}

    def __getitem__(self, k: str) -> np.ndarray:
        if k not in self._c:
            self._c[k] = np.load(self.dir / f"{k}.npy", mmap_mode="r")
        return self._c[k]

    def events(self) -> pd.DataFrame:
        return pd.read_parquet(self.dir / "earnings_events.parquet")

    def statements(self) -> pd.DataFrame:
        return pd.read_parquet(self.dir / "statements.parquet")


if __name__ == "__main__":
    import sys
    import time

    t0 = time.time()
    data_dir = Path(sys.argv[1])
    p = Panel.load(data_dir / "panel")
    if len(sys.argv) > 3 and sys.argv[3] == "events":              # rebuild the estimate / earnings-event part only
        out = Path(sys.argv[2])
        est = estimates_long(data_dir, p)
        est.to_parquet(out / "estimates_long.parquet", index=False)
        for k, v in estimate_panels(est, p).items():
            np.save(out / f"{k}.npy", v)
        build_events(data_dir, p, out)
    elif len(sys.argv) > 3 and sys.argv[3] == "statements":        # rebuild the statement arrays only
        out = Path(sys.argv[2])
        ev = derive(pd.read_parquet(out / "statements.parquet"))
        ev.to_parquet(out / "statement_events.parquet", index=False)
        for k, v in statement_panels(ev, p.shape).items():
            np.save(out / f"{k}.npy", v)
    else:
        build_all(data_dir, p, Path(sys.argv[2]))
    print(f"fundamentals cache built in {time.time() - t0:.0f}s")
