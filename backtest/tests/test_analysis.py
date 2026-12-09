"""Trade selection and the statistics of a trade set, on hand-made event tables."""
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from screenbt import analysis as an
from screenbt import stats as st
from screenbt.sim import STOP, TARGET, TIME


def fake_data(T: int = 400) -> an.Data:
    """A Data object without files: one session per business day, every session in regime R1."""
    D = object.__new__(an.Data)
    D.dates = pd.bdate_range("2019-01-01", periods=T)
    D.T = T
    D.month, D.n_months = st.month_index(D.dates)
    D.year = D.dates.year.to_numpy()
    D.regime = np.array(["R1"] * T, dtype=object)
    D.regime_flat = D.regime
    D.snapshot = np.zeros(T, dtype=bool)
    D.above_vix25 = np.zeros(T, dtype=bool)
    D.flat = np.zeros(T, dtype=bool)
    D.season = np.ones(T, dtype=bool)
    D.t_main, D.t_ext, D.t_s04, D.t_end, D.t_clean, D.t_recent = 0, 0, 0, T, 0, 0
    D.base = pd.DataFrame({"base_12_8_target": np.full(T, 0.40), "r1_last30": np.ones(T, dtype=bool)})
    D.mkt_open = D.mkt_close = None
    D._ev = {}
    return D


def events(rows) -> pd.DataFrame:
    """rows: (sec, t, ret, reason, hold)"""
    df = pd.DataFrame(rows, columns=["sec", "t", "ret_12_8", "reason_12_8", "hold_12_8"])
    df["base_12_8"] = 0.0
    return df


ARM = an.default_arm("S00")


def test_one_position_per_stock():
    df = events([(0, 10, 0.12, TARGET, 5), (0, 12, -0.08, STOP, 2), (0, 15, 0.01, TIME, 3), (1, 12, 0.12, TARGET, 1)])
    tr = an.take_trades(df, np.ones(len(df), dtype=bool), ARM)
    # the stock-0 signal on day 12 falls inside the first trade (exit on day 15); the one on day 15 is free again
    assert tr["t"].tolist() == [10, 15, 12]
    assert len(an.take_trades(df, np.ones(len(df), dtype=bool), ARM, deoverlap=False)) == 4


def test_cool_down_after_a_stop_only():
    df = events([(0, 10, -0.08, STOP, 2), (0, 12, 0.12, TARGET, 3), (0, 17, 0.12, TARGET, 1),
                 (1, 10, 0.12, TARGET, 2), (1, 12, 0.12, TARGET, 1)])
    all_ = np.ones(len(df), dtype=bool)
    assert an.take_trades(df, all_, ARM)["t"].tolist() == [10, 12, 17, 10, 12]
    # five sessions after the stop on day 12: the day-12 signal of stock 0 is skipped, day 17 is taken;
    # stock 1 ended at its target and may be bought again at once
    assert an.take_trades(df, all_, ARM, cool=5)["t"].tolist() == [10, 17, 10, 12]


def test_once_per_key_is_decided_inside_the_walk():
    """A key whose first signal falls inside an open position must still be tradable on its next signal."""
    df = events([(0, 10, 0.01, TIME, 10), (0, 12, 0.02, TIME, 2), (0, 21, 0.03, TIME, 2), (0, 30, 0.04, TIME, 2)])
    df["key"] = [1.0, 2.0, 2.0, 2.0]
    arm = replace(ARM, once="key")
    tr = an.take_trades(df, np.ones(len(df), dtype=bool), arm)
    # key 2: day 12 is blocked by the open position, day 21 becomes its one trade, day 30 is a repeat
    assert tr["t"].tolist() == [10, 21]
    assert an.take_trades(df, np.ones(len(df), dtype=bool), arm, deoverlap=False)["t"].tolist() == [10, 12]


def test_forward_lock_out_uses_the_given_exit():
    df = events([(0, 10, 0.12, TARGET, 1), (0, 12, 0.12, TARGET, 1), (0, 80, 0.12, TARGET, 1)])
    t = df["t"].to_numpy()
    assert an.take_trades(df, np.ones(3, dtype=bool), ARM, exit_idx=t + 63)["t"].tolist() == [10, 80]


def test_stats_row_weightings_and_break_even():
    D = fake_data()
    # month 0 (January 2019): 4 trades on one day; month 1: 1 trade
    rows = [(i, 5, 0.119, TARGET, 3) for i in range(2)] + [(i, 5, -0.081, STOP, 2) for i in range(2, 4)] + [(9, 30, 0.119, TARGET, 4)]
    df = events(rows)
    df["base_12_8"] = [0.01, 0.01, 0.01, 0.01, 0.05]
    s = an.stats_row(D, df, ARM, n_signals=5, boot=False)
    assert s["n_trades"] == 5 and s["n_days"] == 2 and s["n_months"] == 2
    assert s["target"] == pytest.approx(0.6) and s["mean"] == pytest.approx((3 * 0.119 - 2 * 0.081) / 5)
    assert s["excess"] == pytest.approx(s["mean"] - (4 * 0.01 + 0.05) / 5)
    # per signal day: day 5 has mean 0.019, day 30 has 0.119
    assert s["day_mean"] == pytest.approx((0.019 + 0.119) / 2) and s["day_target"] == pytest.approx(0.75)
    assert s["day_excess"] == pytest.approx(((0.019 - 0.01) + (0.119 - 0.05)) / 2)
    assert s["mo_mean"] == pytest.approx(s["day_mean"])                  # one signal day per month here
    assert s["eff_months"] == pytest.approx(25 / 17) and s["top3_month_share"] == pytest.approx(1.0)
    # break-even: the target share at which 0.119 wins and 0.081 losses cancel
    assert s["breakeven"] == pytest.approx(0.081 / 0.200)
    assert s["target"] - s["breakeven"] == pytest.approx(s["mean"] / 0.200)
    # hit rate against the universe's 40 %
    assert s["base_target"] == pytest.approx(0.40) and s["hit_edge"] == pytest.approx(0.20)


def test_capped_month_weighting():
    D = fake_data()
    big = [(i, 5, 0.05, TIME, 1) for i in range(300)]            # 300 trades in one month, excess +5 %
    small = [(1000 + i, 30, -0.05, TIME, 1) for i in range(100)]   # 100 trades in the next, excess -5 %
    s = an.stats_row(D, events(big + small), ARM, boot=True)
    assert s["excess"] == pytest.approx(0.025)
    assert s["cap_excess"] == pytest.approx(0.0)                 # each month counts for 100 trades
    assert s["mo_excess"] == pytest.approx(0.0)
    assert s["ex_lo"] <= s["excess"] <= s["ex_hi"] and s["mde"] == pytest.approx(an.MDE_FACTOR * s["ex_se"])


def test_early_exit_arm_is_split_into_selection_and_exit():
    D = fake_data()
    df = events([(0, 5, 0.119, TARGET, 9), (1, 6, -0.081, STOP, 4), (2, 40, 0.03, TIME, 126)])
    df["base_12_8"] = 0.01
    df["ret_x"], df["reason_x"], df["hold_x"] = [0.02, -0.081, -0.01], [4, STOP, 4], [3, 4, 10]
    df["exit_x"], df["entry_x"] = df["t"] + df["hold_x"], df["t"] + 1
    arm = an.event_arm("S02", "x", "Bx", "exit rule", inv=True)   # set against the plain-bracket universe
    assert arm.mixed
    s = an.stats_row(D, df, arm, boot=False)
    assert s["sel_excess"] == pytest.approx(np.mean([0.119, -0.081, 0.03]) - 0.01)
    assert s["exit_diff"] == pytest.approx(np.mean([0.02 - 0.119, 0.0, -0.01 - 0.03]))
    assert s["excess"] == pytest.approx(s["sel_excess"] + s["exit_diff"])
    assert np.isnan(s["hit_edge"]) and np.isnan(s["base_target"])
    # with a baseline that uses the same exit the comparison is like for like again
    df["base_x"], df["base_x_target"] = 0.0, 0.25
    like = replace(arm, base="base_x", base_target="base_x_target")
    assert not like.mixed
    s2 = an.stats_row(D, df, like, boot=False)
    assert s2["hit_edge"] == pytest.approx(0.0 - 0.25) and s2["sel_excess"] == pytest.approx(s["sel_excess"])


def test_reentry_share():
    df = events([(0, 10, -0.08, STOP, 2), (0, 12, -0.08, STOP, 2), (0, 40, 0.12, TARGET, 2), (1, 10, 0.12, TARGET, 2)])
    assert an.reentry_share(df, ARM) == pytest.approx(0.25)       # only the day-12 trade follows an exit within 5 sessions


def test_holm_adjustment():
    assert an.holm(np.array([0.01, 0.04, 0.03, 0.20])).tolist() == pytest.approx([0.04, 0.09, 0.09, 0.20])


def test_group_days_respect_snapshots_season_and_episodes():
    D = fake_data(60)
    D.regime = np.array(["R1"] * 10 + ["R4"] * 20 + ["R1"] * 10 + ["R3"] * 20, dtype=object)
    D.regime_flat = D.regime
    D.snapshot[4] = True
    D.season = np.arange(60) % 2 == 0
    assert D.group_days("S00", "PRIMARY").sum() == 19            # R1 sessions without the snapshot session
    assert D.group_days("S00", "ELSEWHERE").sum() == 40
    assert D.group_days("S04", "PRIMARY").sum() == 29            # every regime, earnings season only, no snapshot
    assert D.group_days("S04", "ELSEWHERE").sum() == 30
    ep = D.episode_ids("S00")
    assert ep[0] == 0 and ep[35] == 1 and ep[15] == -1 and ep[4] == -1


def test_boot_mean_weights():
    month = np.repeat([0, 1], [300, 100])
    v = np.r_[np.full(300, 0.05), np.full(100, -0.05)]
    w = np.r_[np.full(300, 1 / 3), np.ones(100)]
    assert st.boot_mean(v, month, 12)["mean"] == pytest.approx(0.025)
    b = st.boot_mean(v, month, 12, weights=w)
    assert b["mean"] == pytest.approx(0.0) and b["n"] == 400


def test_top1_comparison_sets_the_picks_against_random_same_day_stocks():
    T, N = 50, 200
    rng = np.random.default_rng(3)
    vals = np.exp(rng.normal(0.0, 0.4, (T, N))) - 1.0                 # right-skewed forward returns
    D = fake_data(T)
    D._ufwd = {"fwd126_val": vals.ravel().astype(np.float32), "fwd126_ptr": np.arange(T + 1, dtype=np.int64) * N}
    D.base = D.base.assign(base_fwd126=vals.mean(axis=1))
    t = np.repeat(np.arange(T), 20)
    ex = vals[t, rng.integers(0, N, len(t))] - vals.mean(axis=1)[t]    # picks without skill
    out = an.top1_comparison(D, ex, t, 126)
    s = np.sort(ex)[::-1]
    assert np.isclose(out["top1_mean"], s[:10].mean()) and np.isclose(out["without_top1"], s[10:].mean())
    # the best 1 % of any skewed set lies far above its mean, so without it any set trails the average stock
    assert out["top1_mean"] > 1.0 and out["rand_top1_mean"] > 1.0 and out["rand_without_top1"] < 0
    assert abs(out["without_top1"] - out["rand_without_top1"]) < out["rand_wo_hi"] - out["rand_wo_lo"]
    # ten points of skill move the picks' other 99 % clear of the random sets, whose draws do not change
    skilled = an.top1_comparison(D, ex + 0.10, t, 126)
    assert np.isclose(skilled["rand_without_top1"], out["rand_without_top1"])
    assert skilled["without_top1"] > skilled["rand_wo_hi"]
    # without the universe file only the picks' own columns are filled
    D2 = fake_data(T)
    D2._ufwd, D2.base = None, D.base
    alone = an.top1_comparison(D2, ex, t, 126)
    assert np.isfinite(alone["top1_mean"]) and np.isnan(alone["rand_top1_mean"])


def test_below200_within_looks_only_at_the_next_sessions():
    D = fake_data(10)
    above = np.ones(10, dtype=bool)
    above[[3, 8]] = False
    D.base = D.base.assign(above200=above)
    # session t is flagged when one of sessions t+1 .. t+2 closes below the average; session t itself does not count
    assert D.below200_within(2).tolist() == [False, True, True, False, False, False, True, True, False, False]
