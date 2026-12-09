"""The vectorised scenario modules against naive per-cell re-computation on a random panel."""
import numpy as np
import pandas as pd
import pytest

from screenbt import indicators as ind
from screenbt.features import Features
from screenbt.scenarios import Context, s00, s01, s02, s03
from conftest import random_panel


@pytest.fixture(scope="module")
def ctx():
    p = random_panel(T=900, S=30, seed=7, vol=0.025)
    T = p.shape[0]
    mk = 100 * np.exp(np.cumsum(np.random.default_rng(9).normal(0.0003, 0.01, T)))
    regime = pd.DataFrame({"panic": np.zeros(T, dtype=bool)}, index=p.dates)
    return Context(panel=p, feat=Features(p), regime=regime, mkt_close=mk)


def cells(mask, n=40, seed=0):
    mask = mask.copy()
    mask[:300] = False                    # the real universe also requires 280 sessions of history
    t, s = np.nonzero(mask)
    if len(t) == 0:
        return []
    pick = np.random.default_rng(seed).choice(len(t), size=min(n, len(t)), replace=False)
    return list(zip(t[pick], s[pick]))


def test_s00_gate_and_exclusions(ctx):
    sg = s00.build(ctx)
    p, rsi = ctx.panel, ind.rsi_wilder(ctx.panel.close)
    assert sg.gate.any()
    for t, s in cells(sg.gate):
        assert rsi[t, s] < 30
        sma50 = p.close[t - 49:t + 1, s].mean()
        assert sg.excl["X2_fence"][t, s] == (p.close[t, s] < 0.75 * sma50)
        assert sg.excl["X1_rsi_lt15"][t, s] == (rsi[t, s] < 15)
        band = 2 if 20 <= rsi[t, s] <= 25 else (1 if 25 < rsi[t, s] < 30 else 0)
        assert sg.score["SC1_rsi_band"][t, s] == band
        newlow = [p.close[u, s] < p.close[u - 19:u, s].min() for u in range(t - 4, t + 1)]
        assert sg.score["SC3_stabilised"][t, s] == (not any(newlow))


def test_s01_gate_and_exclusions(ctx):
    sg = s01.build(ctx)
    p, rsi = ctx.panel, ind.rsi_wilder(ctx.panel.close)
    assert sg.gate.any()
    for t, s in cells(sg.gate):
        assert rsi[t - 29:t + 1, s].min() < 30 and 40 <= rsi[t, s] <= 55
        sma20 = p.close[t - 19:t + 1, s].mean()
        assert p.close[t, s] > sma20
        low30 = p.low[t - 29:t + 1, s].min()
        assert sg.excl["X1_chase"][t, s] == ((p.close[t, s] > 1.10 * sma20) or (p.close[t, s] > 1.20 * low30))
        newlow = [p.close[u, s] < p.close[u - 19:u, s].min() for u in range(t - 4, t + 1)]
        assert sg.excl["X2_relapse"][t, s] == any(newlow)
        assert sg.score["SC2_ma20_rising"][t, s] == (sma20 > p.close[t - 24:t - 4, s].mean())


def test_s01_higher_low_is_known_without_hindsight(ctx):
    lo = ctx.panel.low
    hl, idx, intact = s01.higher_low(lo, 2)
    for t, s in cells(idx > 0, seed=2):
        i = idx[t, s]
        assert i <= t - 2                                           # two confirming bars have printed
        assert lo[i, s] < lo[i - 2:i, s].min() and lo[i, s] < lo[i + 1:i + 3, s].min()
        assert hl[t, s] == lo[i, s]
        assert intact[t, s] == (lo[i + 1:t + 1, s].min() > lo[i, s])


def test_s02_gate_and_exclusions(ctx):
    sg = s02.build(ctx)
    p, rsi = ctx.panel, ind.rsi_wilder(ctx.panel.close)
    assert sg.gate.any()
    for t, s in cells(sg.gate):
        c = p.close[:, s]
        m50, m200 = c[t - 49:t + 1].mean(), c[t - 199:t + 1].mean()
        assert c[t] > m200 and m50 > m200 and 35 <= rsi[t, s] <= 50 and -0.10 <= c[t] / m50 - 1 <= -0.03
        hh = p.high[t - 252:t, s].max()
        assert sg.excl["X3_depth"][t, s] == (1 - c[t] / hh > 0.20)
        b200 = [c[u] < c[u - 199:u + 1].mean() for u in range(t - 9, t + 1)]
        assert sg.excl["X2_trend_break"][t, s] == any(b200)
        # distribution guard, reading A: sessions after the day of the 52-week high
        win = p.high[t - 252:t, s]
        peak = t - 252 + int(np.flatnonzero(win == win.max())[-1])
        heavy = False
        for u in range(peak + 1, t + 1):
            av = p.volume[u - 90:u, s].mean()
            heavy |= (c[u] < c[u - 1]) and (p.volume[u, s] >= 1.5 * av)
        assert sg.excl["X1_distribution"][t, s] == heavy


def test_s03_leg_a_reference_breakout(ctx):
    sg = s03.build(ctx, leg_b_mode="none")
    p = ctx.panel
    assert sg.gate.any()
    for t, s in cells(sg.gate):
        c = p.close[:, s]
        found = None
        for d in range(t - 9, t + 1):                               # earliest qualifying breakout in the window
            hh = p.high[d - 252:d, s].max()
            vr = p.volume[d, s] / p.volume[d - 90:d, s].mean()
            if c[d] > hh and vr >= 1.5 and c[t] > hh:
                found = (d, hh)
                break
        assert found is not None
        assert sg.extra["brk_idx"][t, s] == found[0]
        assert sg.extra["pivot"][t, s] == pytest.approx(found[1], rel=1e-6)
        assert sg.excl["X2_extended"][t, s] == (c[t] / found[1] - 1 > 0.10)


def test_s03_leg_b_base_rules(ctx):
    p = ctx.panel
    brk, piv, blen, depth, _ = s03.leg_b(p.high, p.low, p.close)
    assert brk.any()
    for t, s in cells(brk, seed=4):
        a = int(t - blen[t, s])                                     # anchor day of the base
        assert t - a >= 40
        assert (p.high[a - 40:a, s] < p.high[a, s]).all()           # swing high
        assert piv[t, s] == pytest.approx(p.high[a:t, s].max())
        assert (p.close[a + 1:t, s] <= np.maximum.accumulate(p.high[a:t, s])[:-1]).all()   # base not broken before t
        assert p.close[t, s] > piv[t, s]
        assert depth[t, s] == pytest.approx(1 - p.low[a:t, s].min() / piv[t, s]) and depth[t, s] <= 0.35
