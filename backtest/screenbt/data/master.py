"""Security master + split-adjusted daily panel.

Two sources are reconciled:

* primary  - DoltHub `post-no-preference/stocks` (`ohlcv`): *unadjusted* prices keyed by the ticker that
  traded on that day. Keeps delisted tickers (collected live since 2018-02). Known defects handled here:
  a ticker can be re-used by a different company; the vendor split table is incomplete before 2014-03
  and contains wrongly dated duplicates; on a handful of sessions the feed is an intraday snapshot
  (close = previous close); rows exist on some market holidays; some sessions are missing.
* cross-check - Yahoo-derived per-symbol files (Hugging Face, CC0): split-adjusted prices keyed by the
  company that owns the ticker today (history follows the company through ticker changes), only for
  names still listed when that data set was assembled. Known defect handled here: the adjustment basis
  is not uniform (rows refreshed at different times), so a split can show up as a jump in this source.

Resolution
----------
1. Matching. For every cross-check file the primary rows describing the *same security* are found by
   walking backwards in time and requiring ratio = primary_close / crosscheck_close to be piecewise
   constant on sessions where the price actually moved. Where that stops, the ticker belonged to another
   company; the walk continues on whichever other primary ticker carries the history (FB -> META).
2. Splits. A persistent change of the ratio is a *true split* if the unadjusted primary price jumps by
   the same factor, and a *basis artifact* of the cross-check source if instead the cross-check price
   jumps. Vendor split records are added when the primary price confirms them. The cumulative factor F
   of true splits defines the adjusted series.
3. "Listed" securities: cross-check bars rescaled to the true basis (complete calendar, official closes);
   sessions missing there are taken from the matched primary rows.
4. "Primary-only" securities (delisted, plus anything the cross-check set lacks): unclaimed primary rows,
   cut into separate securities at long gaps, adjusted with price-confirmed vendor splits, intraday-
   snapshot closes repaired.
5. Securities that never reach a minimum liquidity are dropped.

Output (OUT_DIR): dates.npy, securities.parquet, ticker_map.parquet, open/high/low/close/volume.npy
[T, S] float64 split-adjusted (NaN outside a security's life), tr.npy (total-return factor), splitf.npy
(cumulative split factor: unadjusted = adjusted * splitf), src.npy int8 (1 cross-check confirmed by a
primary row, 2 primary, 3 flat fill, 4 cross-check only), dup.npy (stock-days duplicating another
security), qa/*.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import raw

SOLID_RUN = 8            # consecutive agreeing sessions that prove two series are the same security ...
SOLID_INFORMATIVE = 4    # ... of which at least this many with a real price move
MAX_JUNK = 60            # tolerated run of disagreeing sessions inside a matched period
TOL_BASE = 0.005         # day-to-day tolerance on the price ratio
MOVE_MIN = 0.002         # a session "moved" if |return| exceeds this
GAP_SESSIONS = 20        # a hole this long inside a ticker's primary series starts a new security
MIN_SEG_SESSIONS = 60    # shortest series kept
SEARCH_WINDOW = 40       # sessions used to find the previous ticker of a company
MIN_ADV_KEEP = 3.0e6     # securities whose 90-session average $ volume never reaches this are dropped
STALE_DAY_SHARE = 0.20   # a session is an intraday snapshot if this share of closes equals the prior close
MIN_DV_DETECT = 2.0e6     # the record-free split detector only acts on names trading at least this much per day
BACKFILL_END = "2018-02-26"   # the vendor collected live from this date; earlier rows were back-filled
TEST_SYMBOL = re.compile(r"^(Z[A-Z]ZZT|ZVV|ZXYZ\.A|ZZZ|[A-Z]?TEST[A-Z]?|ZTEST|CBO|CBX|IGZ|ZBZX|ZEXIT|ZIEXT|ZXIET|NTEST(\.[A-Z])?|MTEST|PTEST|ATEST(\.[A-Z])?|TESTA?|ZZT|ZJZZT)$")

FIELDS = ["open", "high", "low", "close", "volume"]
PX = ["open", "high", "low", "close"]


# --------------------------------------------------------------------------------------------------
# security type from symbol / name (latest holder of the ticker)
# --------------------------------------------------------------------------------------------------
_PAT_EXCL = [
    ("warrant", re.compile(r"\bwarrants?\b", re.I)),
    ("right", re.compile(r"\brights?\b\s*(to\b.*)?$|\bsubscription rights?\b|\bcontingent value\b", re.I)),
    ("unit", re.compile(r"(?<!common )(?<!partnership )(?<!subordinated )(?<!depositary )(?<!partner )\bunits?\b(\s*,.*)?$", re.I)),
    ("preferred", re.compile(r"\bpreferred\b|\bpreference\b|\bpfd\b", re.I)),
    ("debt", re.compile(r"\bnotes?\b|\bdebentures?\b|\bbonds?\b|\d\s*%|\bsubordinated notes\b", re.I)),
    ("etp", re.compile(r"\betfs?\b|\betns?\b|\bexchange[- ]traded\b|\bproshares\b|\bishares\b|\bspdr\b|\bindex fund\b|"
                       r"\bbullion\b|\bipath\b|\bvelocityshares\b|\bdirexion\b|\b[0-9.]+x (long|short|leveraged|inverse)\b", re.I)),
    ("fund", re.compile(r"\bfund\b|\bclosed[- ]end\b|\bmunicipal\b|\bincome trust\b|\bportfolio\b|\bopportunit(y|ies) trust\b", re.I)),
    ("spac", re.compile(r"\bacquisition (corp|corporation|company|co|holdings?|inc)\b|\bblank check\b|\bcapital acquisition\b|\bmerger corp", re.I)),
    ("test", re.compile(r"\btest\b", re.I)),
]


def classify(symbol: str, name: str, is_etf, is_test) -> str:
    """Return 'common' or the reason a listing is not an ordinary operating-company share / ADR."""
    if str(is_test) in ("1", "True"):
        return "test"
    if str(is_etf) in ("1", "True"):
        return "etp"
    if "$" in symbol:
        return "preferred"
    if re.search(r"\.(W|WS|WT)[A-Z]?$", symbol):
        return "warrant"
    if re.search(r"\.U$", symbol):
        return "unit"
    if re.search(r"\.R$", symbol):
        return "right"
    if re.search(r"\.V$", symbol):
        return "when_issued"
    for label, pat in _PAT_EXCL:
        if pat.search(name or ""):
            return label
    return "common"


# --------------------------------------------------------------------------------------------------
# matching a primary ticker series to a cross-check series
# --------------------------------------------------------------------------------------------------
def match_pair(cd: np.ndarray, cy: np.ndarray, hi: int | None = None, require_end: bool = True):
    """Find the period over which primary closes `cd` (unadjusted) and cross-check closes `cy` describe the
    same security, walking backwards from calendar index `hi` (exclusive).

    Returns None or dict(lo, hi, level[T], disputed[T], n_obs, n_disputed). `level` is primary / cross-check
    on matched sessions (NaN elsewhere); `disputed` marks matched sessions whose ratio is off the level.
    """
    T = len(cd)
    hi = T if hi is None else hi
    valid = np.isfinite(cd[:hi]) & np.isfinite(cy[:hi])
    idx = np.flatnonzero(valid)
    if idx.size < SOLID_RUN + 1:
        return None
    cyv = cy[idx].astype(np.float64)
    cdv = cd[idx].astype(np.float64)
    r = cdv / cyv
    tol = TOL_BASE + 0.011 / np.minimum(cyv, cdv)     # allowance for cent rounding (on either basis)
    tol2 = np.maximum(tol[1:], tol[:-1])
    link = np.abs(r[1:] / r[:-1] - 1.0) < tol2
    # a session is informative only if the price moved clearly more than the tolerance allows
    moved = np.abs(cyv[1:] / cyv[:-1] - 1.0) > np.maximum(MOVE_MIN, 2.0 * tol2 - 2.0 * TOL_BASE + MOVE_MIN)
    cs = np.r_[0, np.cumsum(link & moved)]            # cs[k] = informative agreeing links among links < k
    brk = np.flatnonzero(~link) + 1
    starts = np.r_[0, brk]
    ends = np.r_[brk, r.size]
    lens = ends - starts
    n_inf = cs[ends - 1] - cs[starts]
    solid = np.flatnonzero((lens >= SOLID_RUN) & (n_inf >= SOLID_INFORMATIVE))
    if solid.size == 0:
        return None
    k_last = solid[-1]
    if require_end and r.size - ends[k_last] > MAX_JUNK:
        return None
    chosen = [k_last]
    for k in solid[-2::-1]:
        if starts[chosen[-1]] - ends[k] <= MAX_JUNK:
            chosen.append(k)
        else:
            break
    lo_obs, hi_obs = starts[chosen[-1]], r.size
    lev = np.full(r.size, np.nan)
    for k in chosen:
        lev[starts[k]:ends[k]] = np.median(r[starts[k]:ends[k]])
    seg = pd.Series(lev[lo_obs:hi_obs])
    f = seg.ffill()
    b = seg.bfill()
    f = f.fillna(b).to_numpy()
    b = b.fillna(pd.Series(f)).to_numpy()
    rr = r[lo_obs:hi_obs]
    pick_f = np.abs(np.log(rr / f)) <= np.abs(np.log(rr / b))
    lvl = np.where(pick_f, f, b)
    disp = np.abs(rr / lvl - 1.0) > tol[lo_obs:hi_obs] * 2
    level = np.full(T, np.nan)
    disputed = np.zeros(T, dtype=bool)
    level[idx[lo_obs:hi_obs]] = lvl
    disputed[idx[lo_obs:hi_obs]] = disp
    return {"lo": int(idx[lo_obs]), "hi": int(idx[hi_obs - 1]) + 1, "level": level, "disputed": disputed,
            "n_obs": int(hi_obs - lo_obs), "n_disputed": int(disp.sum())}


def find_ticker_for_window(Cd: np.ndarray, cy: np.ndarray, w: np.ndarray, claimed: np.ndarray):
    """Which primary ticker carries the cross-check history on the sessions `w` (calendar indices)?"""
    if w.size < 20:
        return None
    cyw = cy[w].astype(np.float64)
    Cw = Cd[w, :].astype(np.float64)
    R = Cw / cyw[:, None]
    with np.errstate(invalid="ignore", divide="ignore"):
        tol = TOL_BASE + 0.011 / np.minimum(Cw, cyw[:, None])
        tol = np.fmax(tol[1:], tol[:-1])
        chg = np.abs(R[1:] / R[:-1] - 1.0)
    with np.errstate(invalid="ignore"):
        moved = np.abs(cyw[1:] / cyw[:-1] - 1.0)[:, None] > np.fmax(MOVE_MIN, 2.0 * tol - 2.0 * TOL_BASE + MOVE_MIN)
    ok = chg < tol
    n_pairs = np.isfinite(chg).sum(axis=0)
    n_ok = ok.sum(axis=0)
    n_inf = (ok & moved).sum(axis=0)
    free = ~claimed[w, :].any(axis=0)
    score = np.where((n_pairs >= 15) & (n_inf >= 10) & free, n_ok / np.maximum(n_pairs, 1), 0.0)
    j = int(np.argmax(score))
    return j if score[j] >= 0.8 else None


CLEAN_FWD = np.array([2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 40, 50], dtype=float)   # 3:2 and 5:2 are indistinguishable from a crash


def detect_splits_heuristic(open_, close, volume, valid_idx):
    """Splits visible in an unadjusted series when no record exists: an overnight price ratio that is a
    clean split ratio while the traded dollar value stays ordinary (a crash or a squeeze of that size
    comes with a multiple of normal turnover). Returns [(session index, ratio)]; ratio > 1 = forward split."""
    out = []
    v = valid_idx
    if v.size < 25:
        return out
    c = close[v]
    o = np.where(np.isfinite(open_[v]), open_[v], c)
    dv = c * np.nan_to_num(volume[v])
    g = o[1:] / c[:-1]
    cand = np.flatnonzero((g >= 1.8) | (g <= 0.52)) + 1
    for i in cand:
        gi = o[i] / c[i - 1]
        base = dv[max(0, i - 20):i]
        base = base[base > 0]
        if base.size < 5 or dv[i] <= 0 or np.median(base) < MIN_DV_DETECT:
            continue
        turn = dv[i] / np.median(base)
        if gi >= 1.8:                                    # reverse split 1:N
            n_ = gi
            snap = round(n_) if abs(n_ / max(round(n_), 1) - 1) < 0.035 else (round(n_ * 2) / 2 if abs(n_ / (round(n_ * 2) / 2) - 1) < 0.035 else n_)
            if turn < 3.0:
                out.append((int(v[i]), 1.0 / float(snap)))
        else:                                            # forward split N:1
            n_ = 1.0 / gi
            k = int(np.argmin(np.abs(np.log(CLEAN_FWD / n_))))
            if abs(CLEAN_FWD[k] / n_ - 1) < 0.035 and turn < 2.0:
                out.append((int(v[i]), float(CLEAN_FWD[k])))
    return out


# --------------------------------------------------------------------------------------------------
def _repair_bar(o, h, l, c):
    """Make a bar internally consistent. Evidence from names covered by both sources: when the primary
    close lies outside [low, high] it is the close that is wrong; when the open lies outside, the range is
    too narrow. Arrays are modified in place and returned."""
    o_missing = ~np.isfinite(o)
    o[o_missing] = c[o_missing]
    h_m = ~np.isfinite(h)
    h[h_m] = np.maximum(o, c)[h_m]
    l_m = ~np.isfinite(l)
    l[l_m] = np.minimum(o, c)[l_m]
    bad = h < l
    h[bad], l[bad] = np.maximum(o, c)[bad], np.minimum(o, c)[bad]
    c[:] = np.minimum(np.maximum(c, l), h)
    h[:] = np.maximum(h, o)
    l[:] = np.minimum(l, o)
    return o, h, l, c


def _confirm_vendor_splits(g, dates, close, open_, lo, hi, valid_idx, used: set):
    """Vendor split records for one ticker that the unadjusted price action confirms.
    Yields (session index, ratio, log error) / rejected (date, ratio, error)."""
    ok, rej = [], []
    if g is None:
        return ok, rej
    for ex, ratio in zip(g["ex_date"], g["ratio"]):
        e = int(dates.searchsorted(ex))
        if not (lo < e <= hi + 3):
            continue
        best, best_err = None, 9.0
        for cand in range(e - 3, e + 4):
            if cand <= lo or cand > hi or cand in used or not np.isfinite(close[cand]):
                continue
            pv = valid_idx[valid_idx < cand]
            if pv.size == 0:
                continue
            prev = close[pv[-1]]
            px = open_[cand] if np.isfinite(open_[cand]) else close[cand]
            err = abs(np.log(px / prev * ratio))
            if err < best_err:
                best, best_err = cand, err
        big = abs(np.log(ratio)) >= np.log(1.2)
        lim = np.log(1.30) if big else np.log(1.06)
        if best is not None and best_err < lim and (big or best == e):
            used.add(best)
            ok.append((best, float(ratio), float(best_err)))
        else:
            rej.append((ex, float(ratio), float(best_err)))
    return ok, rej


def _runs(mask: np.ndarray):
    """[(first, last)] index pairs of contiguous True stretches."""
    d = np.diff(np.r_[0, mask.astype(np.int8), 0])
    return list(zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1) - 1))


def _tr_factor(div_by_sym, tickers, dates, close, open_, F, T):
    """Total-return factor (<= 1, multiplies split-adjusted prices): cash distributions are reinvested.
    Distributions above 10% of the price are used only when the price confirms them."""
    tr = np.ones(T)
    used, skipped = 0, 0
    v = np.flatnonzero(np.isfinite(close))
    if v.size < 2:
        return tr, used, skipped
    seen = set()
    for tk, lo, hi in tickers:
        g = div_by_sym.get(tk)
        if g is None:
            continue
        e_idx = dates.searchsorted(g["ex_date"].to_numpy())
        for e, ex, amt in zip(e_idx, g["ex_date"].to_numpy(), g["amount"].to_numpy()):
            if e >= T or dates[e] != ex or not (lo <= e < hi) or e in seen or e <= v[0] or e > v[-1]:
                continue
            pv = v[v < e]
            prev = close[pv[-1]]
            d_adj = amt / F[e]
            ratio = d_adj / prev
            if not np.isfinite(ratio) or ratio <= 0 or ratio >= 0.97:
                skipped += 1
                continue
            if ratio > 0.10:
                px = open_[e] if np.isfinite(open_[e]) else close[e]
                drop = 1.0 - px / prev
                if not (0.5 * ratio - 0.03 <= drop <= 1.5 * ratio + 0.03):
                    skipped += 1
                    continue
            tr[:e] *= (1.0 - ratio)
            seen.add(e)
            used += 1
    return tr, used, skipped


def build(data_dir: Path, out_dir: Path, verbose: bool = True):
    t0 = time.time()

    def log(*a):
        if verbose:
            print(f"[{time.time() - t0:6.0f}s]", *a, flush=True)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "qa").mkdir(exist_ok=True)

    dates, dsyms, P = raw.load_dolt_wide(data_dir)
    T, N = P["close"].shape
    log("primary loaded", P["close"].shape, dates[0].date(), dates[-1].date())
    ysyms, Y = raw.load_yahoo_wide(data_dir, dates)
    M = len(ysyms)
    log("cross-check loaded", Y["close"].shape)
    dpos = {s: i for i, s in enumerate(dsyms)}
    Cd, Cy = P["close"], Y["close"]
    splits = raw.load_splits(data_dir)
    sp_by_sym = {s: g for s, g in splits.groupby("act_symbol")}
    divs = raw.load_dividends(data_dir, dates)
    div_by_sym = {s: g for s, g in divs.groupby("act_symbol")}
    ar = np.arange(T)

    # ---- sessions on which the primary feed is an intraday snapshot (close == previous close en masse) --
    with np.errstate(invalid="ignore"):
        same = (Cd[1:] == Cd[:-1]) & (Cd[1:] > 5)
        both = np.isfinite(Cd[1:]) & np.isfinite(Cd[:-1]) & (Cd[1:] > 5)
    share_same = np.r_[0.0, same.sum(axis=1) / np.maximum(both.sum(axis=1), 1)]
    stale_day = share_same > STALE_DAY_SHARE
    pd.DataFrame({"date": dates[stale_day], "share_close_unchanged": share_same[stale_day]}).to_csv(out_dir / "qa" / "snapshot_sessions.csv", index=False)
    log("intraday-snapshot sessions in primary feed:", int(stale_day.sum()))

    # ---- 1. matching -----------------------------------------------------------------------------------
    claimed = np.zeros((T, N), dtype=bool)
    qa_rows = []
    chains = {}
    order = np.argsort([-(np.isfinite(Cy[:, m]).sum()) for m in range(M)])   # long histories claim first
    for m in order:
        cy = Cy[:, m]
        yvalid = np.isfinite(cy)
        if yvalid.sum() < MIN_SEG_SESSIONS:
            continue
        chain = []
        covered = np.zeros(T, dtype=bool)
        n0 = dpos.get(ysyms[m])
        res = match_pair(Cd[:, n0], cy) if n0 is not None else None
        if res is not None:
            chain.append([n0, res, T])                       # own ticker: claim through the end of the data
            claimed[res["lo"]:, n0] = True
            covered |= np.isfinite(Cd[:, n0]) & (ar >= res["lo"])
        searched = np.zeros(T, dtype=bool)
        for _ in range(8):
            # latest stretch of cross-check history (>= 20 sessions) not yet explained by a primary ticker
            yi = np.flatnonzero(yvalid)
            unc = (~covered & ~searched)[yi]
            rr = [(a, b) for a, b in _runs(unc) if b - a + 1 >= 20]
            if not rr:
                break
            a, b = rr[-1]
            w = yi[a:b + 1][-SEARCH_WINDOW:]
            u0, u1 = int(yi[a]), int(yi[b])
            j = find_ticker_for_window(Cd, cy, w, claimed)
            if j is None:
                searched[u0:u1 + 1] = True
                continue
            cdj = np.where(claimed[:, j], np.nan, Cd[:, j])
            r2 = match_pair(cdj, cy, hi=u1 + 1, require_end=True)
            if r2 is None or r2["hi"] <= u0:
                searched[u0:u1 + 1] = True
                continue
            chain.append([j, r2, r2["hi"]])
            claimed[r2["lo"]:r2["hi"], j] = True
            newcov = np.isfinite(cdj) & (ar >= r2["lo"]) & (ar < r2["hi"])
            if not (newcov[u0:u1 + 1]).any():
                searched[u0:u1 + 1] = True
            covered |= newcov
        # rows of these tickers outside the claimed periods that nevertheless carry THIS company's price
        # (vendor back-fills keyed by the later holder of a re-used ticker) are removed from the pool
        if chain:
            lv_all = np.full(T, np.nan)
            for n, r_, hi_c in chain:
                okl = np.isfinite(r_["level"])
                lv_all[okl] = r_["level"][okl]
            lv_all = pd.Series(lv_all).ffill().bfill().to_numpy()
            for n in {c[0] for c in chain}:
                with np.errstate(invalid="ignore", divide="ignore"):
                    contam = ~claimed[:, n] & (np.abs(Cd[:, n] / (cy * lv_all) - 1.0) < 0.01)
                claimed[contam, n] = True
        chains[m] = chain
        qa_rows.append({"ysym": ysyms[m], "n_yahoo": int(yvalid.sum()), "same_ticker_match": res is not None,
                        "matched_obs": int(sum(c[1]["n_obs"] for c in chain)),
                        "disputed_obs": int(sum(c[1]["n_disputed"] for c in chain)),
                        "uncovered": int((yvalid & ~covered).sum()),
                        "tickers": ">".join(dsyms[c[0]] for c in sorted(chain, key=lambda c: c[1]["lo"]))})
    qa = pd.DataFrame(qa_rows)
    qa.to_csv(out_dir / "qa" / "match_summary.csv", index=False)
    log("matching done:", len(qa), "cross-check series;", int(qa.same_ticker_match.sum()), "matched to own ticker;",
        int((qa.tickers.str.contains(">")).sum()), "with ticker changes;", int((qa.matched_obs == 0).sum()), "unmatched")

    # ---- 2./3. listed securities ---------------------------------------------------------------------------
    cols = {f: [] for f in FIELDS + ["tr", "splitf"]}
    srcs, secs, tmap = [], [], []
    ev_rows, agree_rows, heur_rows = [], [], []
    n_fill_primary = n_fill_flat = n_div = n_div_skip = 0

    def add_security(name, kind, arrs, src, tickers, F):
        nonlocal n_div, n_div_skip
        sid = len(secs)
        tr, used, skipped = _tr_factor(div_by_sym, tickers, dates, arrs["close"], arrs["open"], F, T)
        n_div += used
        n_div_skip += skipped
        for f in FIELDS:
            cols[f].append(arrs[f])
        cols["tr"].append(np.where(np.isfinite(arrs["close"]), tr, np.nan))
        cols["splitf"].append(np.where(np.isfinite(arrs["close"]), F, np.nan).astype(np.float32))
        srcs.append(src)
        v = np.flatnonzero(np.isfinite(arrs["close"]))
        secs.append({"sec_id": sid, "name": name, "kind": kind, "first": int(v[0]), "last": int(v[-1]), "n_bars": int(v.size)})
        for tk, lo, hi in tickers:
            tmap.append({"sec_id": sid, "ticker": tk, "lo": int(lo), "hi": int(hi)})

    def flat_fill(arrs, src):
        nonlocal n_fill_flat
        v = np.flatnonzero(src > 0)
        lo, hi = int(v[0]), int(v[-1])
        hole = np.zeros(T, dtype=bool)
        hole[lo:hi + 1] = src[lo:hi + 1] == 0
        if hole.any():
            pc = pd.Series(arrs["close"]).ffill().to_numpy()
            for f in PX:
                arrs[f][hole] = pc[hole]
            arrs["volume"][hole] = np.nan
            src[hole] = 3
            n_fill_flat += int(hole.sum())

    for m, chain in chains.items():
        if not chain:
            continue                                              # nothing in the primary source confirms this series
        chain = sorted(chain, key=lambda c: -c[1]["lo"])          # latest ticker first
        D = {f: np.full(T, np.nan) for f in FIELDS}
        lvl = np.full(T, np.nan)
        good = np.zeros(T, dtype=bool)
        tk = []
        for n, r_, hi_c in chain:
            okl = np.isfinite(r_["level"]) & ~np.isfinite(lvl)
            for f in FIELDS:
                D[f][okl] = P[f][okl, n]
            lvl[okl] = r_["level"][okl]
            good |= okl & ~r_["disputed"]
            rest = (ar >= r_["lo"]) & (ar < hi_c) & np.isfinite(P["close"][:, n]) & ~np.isfinite(D["close"])
            for f in FIELDS:
                D[f][rest] = P[f][rest, n]
            tk.append((dsyms[n], r_["lo"], hi_c))
        yc = Y["close"][:, m].astype(np.float64)
        # true splits vs basis artifacts: persistent level changes between consecutive undisputed sessions
        true_ev = []
        gi = np.flatnonzero(good)
        if gi.size > 1:
            lg = lvl[gi]
            for c in np.flatnonzero(np.abs(lg[1:] / lg[:-1] - 1.0) > 0.011):
                a, b = gi[c], gi[c + 1]
                ratio = lg[c] / lg[c + 1]
                jump_d = D["close"][b] / D["close"][a]
                jump_y = yc[b] / yc[a]
                is_split = abs(np.log(jump_y)) <= abs(np.log(jump_d))
                ev_rows.append({"ysym": ysyms[m], "date": dates[b], "ratio": ratio, "kind": "split" if is_split else "basis",
                                "jump_primary": jump_d, "jump_crosscheck": jump_y})
                if is_split:
                    true_ev.append((int(b), float(ratio)))
        # vendor split records confirmed by the primary price and not already found
        used = {e for e, _ in true_ev}
        used |= {e + k for e, _ in true_ev for k in (-3, -2, -1, 1, 2, 3)}
        vD = np.flatnonzero(np.isfinite(D["close"]))
        if vD.size > 2:
            for tk_name in {t_[0] for t_ in tk}:
                okv, _ = _confirm_vendor_splits(sp_by_sym.get(tk_name), dates, D["close"], D["open"], int(vD[0]), int(vD[-1]), vD, used)
                for e, ratio, err in okv:
                    true_ev.append((e, ratio))
                    ev_rows.append({"ysym": ysyms[m], "date": dates[e], "ratio": ratio, "kind": "split_vendor_only",
                                    "jump_primary": np.nan, "jump_crosscheck": np.nan})
            # validation material for the record-free split detector (truth = events found above)
            for e, ratio in detect_splits_heuristic(D["open"], D["close"], D["volume"], vD):
                heur_rows.append({"ysym": ysyms[m], "date": dates[e], "ratio": ratio,
                                  "confirmed": any(abs(e - e2) <= 1 and abs(np.log(ratio / r2)) < 0.1 for e2, r2 in true_ev)})
        F = np.ones(T)
        for e, ratio in true_ev:
            F[:e] *= ratio
        # factor that maps cross-check values onto the true-adjusted basis
        q = np.full(T, np.nan)
        q[gi] = lvl[gi] / F[gi]
        q = pd.Series(q).ffill().bfill().fillna(1.0).to_numpy()
        arrs = {f: np.full(T, np.nan) for f in FIELDS}
        src = np.zeros(T, dtype=np.int8)
        yv = np.isfinite(yc)
        for f in PX:
            arrs[f][yv] = Y[f][yv, m].astype(np.float64) * q[yv]
        arrs["volume"][yv] = Y["volume"][yv, m].astype(np.float64) / q[yv]
        src[yv] = 1
        src[yv & ~np.isfinite(lvl)] = 4                         # cross-check bar that no primary row confirms
        need = ~yv & np.isfinite(D["close"])
        if yv.any():
            need &= ar >= int(np.flatnonzero(yv)[0])              # history before the cross-check start is not used
        if need.any():
            for f in PX:
                arrs[f][need] = D[f][need] / F[need]
            arrs["volume"][need] = D["volume"][need] * F[need]
            src[need] = 2
            n_fill_primary += int(need.sum())
        v = np.flatnonzero(src > 0)
        o, h, l, c = _repair_bar(*(arrs[f][v].copy() for f in PX))
        arrs["open"][v], arrs["high"][v], arrs["low"][v], arrs["close"][v] = o, h, l, c
        flat_fill(arrs, src)
        both_ = yv & np.isfinite(D["close"])
        if both_.any():
            dvv = np.nan_to_num(arrs["close"][both_] * arrs["volume"][both_])
            rec = {"t": np.flatnonzero(both_).astype(np.int32), "dv": dvv.astype(np.float32)}
            for f in PX:
                rec[f] = (D[f][both_] / F[both_] / arrs[f][both_] - 1.0).astype(np.float32)
            agree_rows.append(pd.DataFrame(rec))
        lo = int(v[0])
        if not tk:
            tk = [(ysyms[m], lo, int(v[-1]) + 1)]
        else:
            tk = sorted(tk, key=lambda x: x[1])
            if lo < tk[0][1]:
                tk[0] = (tk[0][0], lo, tk[0][2])             # earlier history attributed to the earliest known ticker
        add_security(ysyms[m], "listed", arrs, src, tk, F)
    ev = pd.DataFrame(ev_rows)
    ev.to_csv(out_dir / "qa" / "split_events_listed.csv", index=False)
    heur = pd.DataFrame(heur_rows)
    heur.to_csv(out_dir / "qa" / "split_heuristic_validation.csv", index=False)
    big_true = ev[(ev["kind"] != "basis") & ((ev["ratio"] >= 1.45) | (ev["ratio"] <= 1 / 1.8))] if len(ev) else ev
    log("listed securities:", len(secs), "| events:", ev["kind"].value_counts().to_dict() if len(ev) else {},
        "| bars from primary:", n_fill_primary, "| flat-filled:", n_fill_flat)
    if len(heur):
        log("record-free split detector on listed names: flagged", len(heur), "of which confirmed", int(heur["confirmed"].sum()),
            "| true large splits:", len(big_true))

    ag = pd.concat(agree_rows, ignore_index=True)
    yr = dates.year.to_numpy()[ag["t"].to_numpy()]
    stats = {}
    for label, mask in [("all", np.ones(len(ag), dtype=bool)), ("liquid_dv_gt_5m", (ag["dv"] > 5e6).to_numpy())]:
        stats[label] = {}
        for f in PX:
            d = np.abs(ag[f].to_numpy())
            okm = mask & np.isfinite(d)
            stats[label][f] = {"n": int(okm.sum()), "share_gt_0.5pct": float((d[okm] > 0.005).mean()), "share_gt_1pct": float((d[okm] > 0.01).mean()),
                               "share_gt_5pct": float((d[okm] > 0.05).mean()),
                               "by_year_share_gt_1pct": {int(y): float((d[okm & (yr == y)] > 0.01).mean()) for y in np.unique(yr)}}
    (out_dir / "qa" / "source_agreement.json").write_text(json.dumps(stats, indent=1))
    log("agreement, liquid bars, share differing >1%:", {f: round(stats["liquid_dv_gt_5m"][f]["share_gt_1pct"], 5) for f in PX})
    del ag, agree_rows

    # ---- 4. primary-only securities -----------------------------------------------------------------------
    applied, rejected = [], []
    n_stale_fixed = n_spike = 0
    backfill_end = int(dates.searchsorted(pd.Timestamp(BACKFILL_END)))
    free_close = np.where(claimed, np.nan, Cd)
    n_valid = np.isfinite(free_close).sum(axis=0)
    for n in np.flatnonzero(n_valid >= MIN_SEG_SESSIONS):
        v = np.flatnonzero(np.isfinite(free_close[:, n]))
        cuts = np.flatnonzero(np.diff(v) > GAP_SESSIONS) + 1
        for seg in np.split(v, cuts):
            if seg.size < MIN_SEG_SESSIONS:
                continue
            arrs = {f: np.full(T, np.nan) for f in FIELDS}
            for f in FIELDS:
                arrs[f][seg] = P[f][seg, n].astype(np.float64)
            # back-filled era: single sessions that jump >40% and revert are rows of another security
            c_ = arrs["close"][seg]
            if seg[0] < backfill_end and seg.size > 3:
                r1 = np.log(c_[1:-1] / c_[:-2])
                r2 = np.log(c_[2:] / c_[1:-1])
                spike = (np.abs(r1) > np.log(1.4)) & (np.abs(r1 + r2) < np.log(1.1)) & (seg[1:-1] < backfill_end)
                if spike.any():
                    bad = seg[1:-1][spike]
                    for f in FIELDS:
                        arrs[f][bad] = np.nan
                    n_spike += int(bad.size)
                    seg = seg[~np.isin(seg, bad)]
            lo, hi = int(seg[0]), int(seg[-1])
            # intraday-snapshot sessions: the close is the previous close -> use the next open as the estimate
            for t_ in seg[stale_day[seg]]:
                pv = seg[seg < t_]
                nx = seg[seg > t_]
                if pv.size and nx.size and arrs["close"][t_] == arrs["close"][pv[-1]] and np.isfinite(arrs["open"][nx[0]]) and nx[0] == t_ + 1:
                    arrs["close"][t_] = arrs["open"][nx[0]]
                    arrs["high"][t_] = np.nanmax([arrs["high"][t_], arrs["close"][t_]])
                    arrs["low"][t_] = np.nanmin([arrs["low"][t_], arrs["close"][t_]])
                    n_stale_fixed += 1
            o, h, l, c = _repair_bar(*(arrs[f][seg].copy() for f in PX))
            arrs["open"][seg], arrs["high"][seg], arrs["low"][seg], arrs["close"][seg] = o, h, l, c
            src = np.zeros(T, dtype=np.int8)
            src[seg] = 2
            used = set()
            okv, rej = _confirm_vendor_splits(sp_by_sym.get(dsyms[n]), dates, arrs["close"], arrs["open"], lo, hi, seg, used)
            events = [(e, ratio, "vendor") for e, ratio, _ in okv]
            near = {e + k for e, _, _ in events for k in range(-3, 4)}
            for e, ratio in detect_splits_heuristic(arrs["open"], arrs["close"], arrs["volume"], seg):
                if e not in near:
                    events.append((e, ratio, "detected"))
            factor = np.ones(T)
            for e, ratio, how in events:
                factor[:e] *= ratio
                applied.append({"ticker": dsyms[n], "date": dates[e], "ratio": ratio, "how": how})
            for ex, ratio, err in rej:
                rejected.append({"ticker": dsyms[n], "date": ex, "ratio": ratio, "err": err})
            for f in PX:
                arrs[f] /= factor
            arrs["volume"] *= factor
            flat_fill(arrs, src)
            ended = hi < T - 5
            add_security(f"{dsyms[n]}@{dates[hi].strftime('%Y%m%d')}" if ended else dsyms[n], "primary_only", arrs, src,
                         [(dsyms[n], lo, hi + 1)], factor)
    applied = pd.DataFrame(applied)
    applied.to_csv(out_dir / "qa" / "splits_applied_primary_only.csv", index=False)
    pd.DataFrame(rejected).to_csv(out_dir / "qa" / "splits_rejected_primary_only.csv", index=False)
    log("all securities:", len(secs), "| splits applied (primary-only):", applied["how"].value_counts().to_dict() if len(applied) else {},
        "| vendor records not confirmed:", len(rejected), "| snapshot closes repaired:", n_stale_fixed, "| spike rows dropped:", n_spike,
        "| dividends used:", n_div, "skipped:", n_div_skip)

    # ---- 5. liquidity floor, types, save --------------------------------------------------------------------
    S = len(secs)
    close = np.column_stack(cols["close"])
    volume = np.column_stack(cols["volume"])
    adv = pd.DataFrame(close * volume).rolling(90, min_periods=60).mean().to_numpy()
    keep = np.nan_to_num(np.nanmax(np.nan_to_num(adv, nan=0.0), axis=0), nan=0.0) >= MIN_ADV_KEEP
    del adv
    secs_df = pd.DataFrame(secs)
    keep |= secs_df["name"].isin({"SPY", "QQQ", "IWM"}).to_numpy()
    idx_keep = np.flatnonzero(keep)
    remap = {int(o): i for i, o in enumerate(idx_keep)}
    secs_df = secs_df.iloc[idx_keep].copy()
    secs_df["sec_id"] = [remap[int(s)] for s in secs_df["sec_id"]]
    tmap_df = pd.DataFrame(tmap)
    tmap_df = tmap_df[tmap_df["sec_id"].isin(remap)].copy()
    tmap_df["sec_id"] = tmap_df["sec_id"].map(remap)
    log("kept", len(idx_keep), "of", S, "securities (liquidity floor)")

    sm = raw.load_symbol_master(data_dir).set_index("act_symbol")
    last_tk = tmap_df.sort_values("hi").groupby("sec_id")["ticker"].last()
    types, names = [], []
    for sid, nm, kind, last in zip(secs_df["sec_id"], secs_df["name"], secs_df["kind"], secs_df["last"]):
        tk_ = last_tk.get(sid, nm)
        if TEST_SYMBOL.match(tk_):
            types.append("test")
            names.append("")
        elif tk_ in sm.index:
            row = sm.loc[tk_]
            # a series that ended long before the ticker was last seen: the ticker now belongs to someone else
            reused = kind == "primary_only" and last < T - 5 and str(row["last_seen"]) > dates[min(T - 1, int(last) + 40)].strftime("%Y-%m-%d")
            types.append("unknown_reused_ticker" if reused else classify(tk_, row["security_name"], row["is_etf"], row["is_test_issue"]))
            names.append("" if reused else row["security_name"])
        else:
            types.append(classify(tk_, "", 0, 0))
            names.append("")
    secs_df["type"] = types
    secs_df["security_name"] = names
    secs_df["first_date"] = dates[secs_df["first"].to_numpy()]
    secs_df["last_date"] = dates[secs_df["last"].to_numpy()]
    secs_df["ended"] = secs_df["last"] < T - 5

    # ---- stock-days that duplicate another security (same company under two keys) -------------------------
    close_k = np.column_stack(cols["close"])[:, idx_keep]
    src_k = np.column_stack(srcs)[:, idx_keep]
    with np.errstate(invalid="ignore", divide="ignore"):
        lr = np.round(np.log(close_k[1:] / close_k[:-1]) * 1e4)
    dup = np.zeros(close_k.shape, dtype=bool)
    n_bars_k = secs_df["n_bars"].to_numpy()
    is_listed = (secs_df["kind"] == "listed").to_numpy()
    # sessions on which a security is matched under the ticker it is named after
    own = np.zeros(close_k.shape, dtype=bool)
    root = {int(sid): str(nm_).split("@")[0] for sid, nm_ in zip(secs_df["sec_id"], secs_df["name"])}
    for sid, tk_, lo_, hi_ in zip(tmap_df["sec_id"], tmap_df["ticker"], tmap_df["lo"], tmap_df["hi"]):
        if tk_ == root[int(sid)]:
            own[int(lo_):int(hi_), int(sid)] = True
    dup_pairs = {}
    for b0 in range(0, T - 1 - 60, 30):
        blk = lr[b0:b0 + 60]
        okb = np.isfinite(blk).all(axis=0) & ((blk != 0).sum(axis=0) >= 40)
        sig = {}
        for j in np.flatnonzero(okb):
            key = blk[::2, j].tobytes()
            if key in sig:
                i = sig[key]
                conf_i = np.isin(src_k[b0 + 1:b0 + 61, i], (1, 2)).mean()
                conf_j = np.isin(src_k[b0 + 1:b0 + 61, j], (1, 2)).mean()
                rank_i = (bool(own[b0 + 30, i]), round(conf_i, 2), bool(is_listed[i]), int(n_bars_k[i]))
                rank_j = (bool(own[b0 + 30, j]), round(conf_j, 2), bool(is_listed[j]), int(n_bars_k[j]))
                lose, win = (j, i) if rank_i >= rank_j else (i, j)
                dup[b0:b0 + 61, lose] = True
                dup_pairs[(int(win), int(lose))] = dup_pairs.get((int(win), int(lose)), 0) + 1
                sig[key] = win
            else:
                sig[key] = j
    nm = secs_df["name"].to_numpy()
    pd.DataFrame([{"kept": nm[w], "dropped": nm[l], "blocks": c} for (w, l), c in dup_pairs.items()]).to_csv(out_dir / "qa" / "duplicates.csv", index=False)
    np.save(out_dir / "dup.npy", dup)
    log("duplicate stock-days masked:", int(dup.sum()), "in", len(dup_pairs), "pairs")
    del close_k, lr

    np.save(out_dir / "dates.npy", dates.to_numpy())
    for f in FIELDS + ["tr", "splitf"]:
        np.save(out_dir / f"{f}.npy", np.column_stack(cols[f])[:, idx_keep])
    np.save(out_dir / "src.npy", np.column_stack(srcs)[:, idx_keep])
    secs_df.to_parquet(out_dir / "securities.parquet", index=False)
    tmap_df["lo_date"] = dates[tmap_df["lo"].to_numpy()]
    tmap_df["hi_date"] = dates[np.minimum(tmap_df["hi"].to_numpy(), T) - 1]
    tmap_df.to_parquet(out_dir / "ticker_map.parquet", index=False)
    summary = {"sessions": T, "first": str(dates[0].date()), "last": str(dates[-1].date()), "securities": int(len(secs_df)),
               "by_kind": secs_df["kind"].value_counts().to_dict(), "by_type": secs_df["type"].value_counts().to_dict(),
               "ended_before_data_end": int(secs_df["ended"].sum()),
               "listed_event_kinds": ev["kind"].value_counts().to_dict() if len(ev) else {},
               "split_detector_flagged": int(len(heur)), "split_detector_confirmed": int(heur["confirmed"].sum()) if len(heur) else 0,
               "true_large_splits_listed": int(len(big_true)),
               "bars_from_primary_in_listed": n_fill_primary, "bars_flat_filled": n_fill_flat,
               "splits_applied_primary_only": applied["how"].value_counts().to_dict() if len(applied) else {},
               "vendor_splits_rejected_primary_only": len(rejected),
               "snapshot_sessions": [str(d.date()) for d in dates[stale_day]], "snapshot_closes_repaired": n_stale_fixed,
               "spike_rows_dropped": n_spike, "dividends_used": n_div, "dividends_skipped": n_div_skip}
    (out_dir / "qa" / "panel_summary.json").write_text(json.dumps(summary, indent=1))
    log("done", {k: v for k, v in summary.items() if k != "snapshot_sessions"})
    return summary


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
