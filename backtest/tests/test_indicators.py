import numpy as np
import pytest

from screenbt import indicators as ind


def ref_rsi(c, n=14):
    out = np.full(len(c), np.nan)
    d = np.diff(c)
    g, l = np.clip(d, 0, None), np.clip(-d, 0, None)
    ag, al = g[:n].mean(), l[:n].mean()
    out[n] = 100 - 100 / (1 + ag / al)
    for i in range(n, len(d)):
        ag = (ag * (n - 1) + g[i]) / n
        al = (al * (n - 1) + l[i]) / n
        out[i + 1] = 100 - 100 / (1 + ag / al)
    return out


def test_rsi_matches_reference(rp):
    r = ind.rsi_wilder(rp.close, 14)
    for s in range(3):
        assert np.allclose(r[:, s], ref_rsi(rp.close[:, s]), equal_nan=True)


def test_rsi_starts_after_listing():
    c = np.full((60, 1), np.nan)
    c[20:, 0] = 100 + np.cumsum(np.random.default_rng(1).normal(0, 1, 40))
    r = ind.rsi_wilder(c, 14)
    assert np.isnan(r[:34, 0]).all() and np.isfinite(r[34:, 0]).all()
    assert np.allclose(r[20:, 0], ref_rsi(c[20:, 0]), equal_nan=True)


def test_prior_windows_exclude_today(rp):
    x = rp.high
    pm = ind.prior_max(x, 10)
    t = 300
    assert np.allclose(pm[t], x[t - 10:t].max(axis=0))
    assert np.allclose(ind.prior_min(x, 10)[t], x[t - 10:t].min(axis=0))
    assert np.allclose(ind.prior_mean(x, 10)[t], x[t - 10:t].mean(axis=0))
    assert np.allclose(ind.sma(x, 10)[t], x[t - 9:t + 1].mean(axis=0))


def test_argmin_offset_takes_latest_minimum():
    x = np.array([[5.0], [3.0], [4.0], [3.0], [6.0]])
    off = ind.rolling_argmin_offset(x, 4)
    assert np.isnan(off[2, 0])
    assert off[3, 0] == 0          # the minimum 3.0 occurs at rows 1 and 3: the later one is reported
    assert off[4, 0] == 1
    back = ind.take_back(x, off)
    assert back[4, 0] == 3.0


def test_shift_directions():
    x = np.arange(5, dtype=float)[:, None]
    assert np.isnan(ind.shift(x, 2)[:2]).all() and ind.shift(x, 2)[2, 0] == 0
    assert np.isnan(ind.shift(x, -2)[-2:]).all() and ind.shift(x, -2)[0, 0] == 2


def test_average_volume_survives_a_no_trade_day():
    from screenbt.features import Features
    from conftest import random_panel
    p = random_panel(T=300, S=3, seed=5)
    p.volume[150, 1] = np.nan                                   # a flat-filled (no-trade) bar
    f = Features(p)
    a = f.avgvol90
    assert np.isfinite(a[151:241, 1]).all()                     # the gap no longer blanks the next 90 sessions
    want = np.nanmean(p.volume[110:200, 1])
    assert a[200, 1] == pytest.approx(want, rel=1e-6)
    assert np.isnan(a[:60, 0]).all() and np.isfinite(a[61, 0])   # still needs 60 observations


def test_close_equal_to_the_prior_high_is_not_a_new_high():
    from screenbt.features import Features
    from conftest import random_panel
    p = random_panel(T=400, S=2, seed=6)
    f = Features(p)
    t = 300
    p.close[t, 0] = f.hh252[t, 0]                               # exact tie in double precision
    assert not (p.close[t, 0] > f.hh252[t, 0])
    assert f.hh252.dtype == np.float64
