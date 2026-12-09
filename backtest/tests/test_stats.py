import numpy as np
import pandas as pd

from screenbt import stats as st


def test_month_index():
    d = pd.DatetimeIndex(["2018-11-30", "2018-12-03", "2019-01-02", "2019-01-03"])
    m, n = st.month_index(d)
    assert m.tolist() == [0, 1, 2, 2] and n == 3


def test_boot_mean_covers_the_truth_and_is_reproducible():
    rng = np.random.default_rng(0)
    month = np.repeat(np.arange(96), 30)
    shock = np.repeat(rng.normal(0, 0.03, 96), 30)                 # common monthly shock -> clustered data
    v = 0.01 + shock + rng.normal(0, 0.05, len(month))
    a = st.boot_mean(v, month, 96)
    b = st.boot_mean(v, month, 96)
    assert a == b
    assert a["lo"] < 0.01 < a["hi"]
    naive = 1.96 * v.std() / np.sqrt(len(v))
    assert (a["hi"] - a["lo"]) / 2 > 2 * naive                    # clustering widens the interval


def test_boot_diff_sign():
    month = np.repeat(np.arange(60), 20)
    rng = np.random.default_rng(1)
    a = 0.02 + rng.normal(0, 0.02, len(month))
    b = rng.normal(0, 0.02, len(month))
    d = st.boot_diff(a, month, b, month, 60)
    assert d["lo"] > 0 and d["p_le0"] == 0.0


def test_boot_diff_gives_no_range_for_small_groups():
    assert (st.MIN_DIFF_TRADES, st.MIN_DIFF_MONTHS) == (30, 5)      # the rule METHODOLOGY.md states
    month = np.repeat(np.arange(60), 20)
    rng = np.random.default_rng(2)
    a = 0.02 + rng.normal(0, 0.02, len(month))
    b = a[:29] - 0.01                                                # 29 trades: the difference only
    d = st.boot_diff(a, month, b, month[:29], 60)
    assert np.isclose(d["diff"], a.mean() - b.mean())
    assert np.isnan(d["lo"]) and np.isnan(d["hi"]) and np.isnan(d["p_le0"])
    d = st.boot_diff(a, month, a[:40], np.repeat(np.arange(4), 10), 60)     # 40 trades in 4 months
    assert np.isfinite(d["diff"]) and np.isnan(d["lo"])
    d = st.boot_diff(a, month, a[:40], np.repeat(np.arange(5), 8), 60)      # 40 trades in 5 months
    assert np.isfinite(d["lo"]) and np.isfinite(d["hi"]) and np.isfinite(d["p_le0"])
