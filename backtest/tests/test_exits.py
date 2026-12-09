"""The exit-rule study: volatility-scaled brackets, control draws and one position per stock."""
from __future__ import annotations

from types import SimpleNamespace

import numpy as np

from screenbt import analysis as an
from screenbt import exits, sim


def test_scaled_bracket_keeps_reward_to_risk_and_is_clipped(rp):
    atr = exits.atr_pct(rp)
    assert atr.shape == rp.close.shape and np.isnan(atr[:13]).all() and np.isfinite(atr[20:]).all()
    spec = dict(exits.variants(atr))["stop 2 x ATR, target 3 x ATR"]
    t, s = np.array([100, 200, 300, 5]), np.array([0, 3, 7, 1])
    b = spec(t, s)
    assert np.allclose(b["tp"], 1.5 * b["sl"]) and b["sl"].min() >= 0.04 and b["sl"].max() <= 0.30
    assert np.isclose(b["sl"][3], 0.08)                       # no ATR yet: 2 x the 4 % default
    wide = dict(exits.variants(np.full_like(atr, 0.5)))["stop 2 x ATR, target 3 x ATR"](t, s)
    assert np.allclose(wide["sl"], 0.30)


def test_controls_come_from_the_universe_and_the_same_volatility_fifth(rp):
    T, S = rp.close.shape
    strict = np.ones((T, S), dtype=bool)
    strict[:, 11] = False                                     # never in the universe
    volq = np.tile(np.arange(S) % 5, (T, 1)).astype(np.int8)
    volq[:, 4] = -1                                           # unknown volatility: falls back to the whole pool
    R = SimpleNamespace(T=T, U=SimpleNamespace(strict=strict), p=rp, volq=volq)
    t = np.repeat(np.array([50, 51, 400]), 40)
    s = np.tile(np.array([0, 1, 2, 4]), 30)
    c = exits.controls(R, t, 5, seed=1)
    assert c.shape == (len(t), 5) and not (c == 11).any()
    v = exits.controls(R, t, 1, seed=1, sec=s)                # k = 1: a fifth of 12 stocks is too small for more
    assert not (v == 11).any()
    known = s != 4
    assert (volq[t[known][:, None], v[known]] == volq[t[known], s[known]][:, None]).all()
    assert len(np.unique(volq[t[~known][:, None], v[~known]])) > 1


def test_a_longer_exit_takes_fewer_trades_with_one_position_per_stock(rp):
    # one stock signalling on every session: a 21-session hold can only take about every 21st signal
    t = np.arange(100, 400, dtype=np.int64)
    s = np.zeros(len(t), dtype=np.int64)
    order = np.lexsort((t, s))
    held = {}
    for horizon in (21, 63):
        a = sim.bracket_events(rp, s, t + 1, tp=np.inf, sl=1.0, horizon=horizon)
        take = an._deoverlap(s, t, a.exit_idx, np.isfinite(a.ret), order)
        tt, xx = t[take], a.exit_idx[take]
        assert (tt[1:] >= xx[:-1]).all()                      # no two positions open at once
        assert (a.hold[take] == horizon).all()                  # the entry session counts as the first
        held[horizon] = int(take.sum())
    assert held[21] > held[63] > 0 and held[21] <= 300 // 21 + 1
