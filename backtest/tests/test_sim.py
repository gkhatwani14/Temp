import numpy as np
import pytest

from screenbt import sim
from conftest import make_panel, random_panel

COST = 0.001


def one(bars, horizon=126, **kw):
    """bars: list of (open, high, low, close); the signal is on bar 0, entry at the open of bar 1."""
    a = np.array(bars, dtype=float)
    p = make_panel(a[:, :1], a[:, 1:2], a[:, 2:3], a[:, 3:4])
    w = sim.bracket_wide(p, 0.12, 0.08, horizon=horizon)
    e = sim.bracket_events(p, np.array([0]), np.array([1]), 0.12, 0.08, horizon=horizon, **kw)
    return w, e


def test_target_intraday():
    w, e = one([(100, 100, 100, 100), (100, 105, 99, 104), (104, 113, 103, 110)])
    assert w.ret[0, 0] == pytest.approx(0.12 - COST) and w.reason[0, 0] == sim.TARGET and w.hold[0, 0] == 2
    assert e.ret[0] == pytest.approx(0.12 - COST) and e.exit_idx[0] == 2


def test_stop_intraday_and_same_bar_goes_to_stop():
    w, e = one([(100, 100, 100, 100), (100, 113, 91, 100)])
    assert w.ret[0, 0] == pytest.approx(-0.08 - COST) and w.reason[0, 0] == sim.STOP and w.both[0, 0]
    assert e.ret[0] == pytest.approx(-0.08 - COST) and e.both[0]
    _, e2 = one([(100, 100, 100, 100), (100, 113, 91, 100)], stop_first=False)
    assert e2.ret[0] == pytest.approx(0.12 - COST) and e2.reason[0] == sim.TARGET


def test_gap_through_stop_fills_at_the_open():
    w, e = one([(100, 100, 100, 100), (100, 101, 99, 100), (85, 86, 84, 85)])
    assert w.ret[0, 0] == pytest.approx(-0.15 - COST) and w.gap[0, 0] and w.reason[0, 0] == sim.STOP
    assert e.ret[0] == pytest.approx(-0.15 - COST)


def test_gap_through_target_fills_at_the_open():
    w, e = one([(100, 100, 100, 100), (100, 101, 99, 100), (120, 121, 119, 120)])
    assert w.ret[0, 0] == pytest.approx(0.20 - COST) and w.reason[0, 0] == sim.TARGET
    assert e.ret[0] == pytest.approx(0.20 - COST)


def test_time_exit_at_the_close_of_the_last_session():
    bars = [(100, 100, 100, 100)] + [(100, 101, 99, 100)] * 4 + [(100, 103, 99, 103)] + [(103, 150, 50, 100)]
    w, e = one(bars, horizon=5)
    assert w.reason[0, 0] == sim.TIME and w.hold[0, 0] == 5 and w.ret[0, 0] == pytest.approx(0.03 - COST)
    assert e.reason[0] == sim.TIME and e.exit_idx[0] == 5 and e.ret[0] == pytest.approx(0.03 - COST)


def test_delisting_sells_at_the_last_close():
    nan = np.nan
    w, e = one([(100, 100, 100, 100), (100, 101, 99, 100), (100, 104, 99, 104), (nan, nan, nan, nan), (nan, nan, nan, nan)])
    assert w.reason[0, 0] == sim.ENDED and w.ret[0, 0] == pytest.approx(0.04 - COST) and w.hold[0, 0] == 2
    assert e.reason[0] == sim.ENDED and e.exit_idx[0] == 2 and e.ret[0] == pytest.approx(0.04 - COST)


def test_no_entry_without_a_bar_and_open_trades_stay_open():
    w, e = one([(100, 100, 100, 100), (np.nan,) * 4])
    assert np.isnan(w.ret[0, 0]) and np.isnan(e.ret[0])
    w, e = one([(100, 100, 100, 100), (100, 101, 99, 100), (100, 101, 99, 100)])
    assert np.isnan(w.ret[0, 0]) and w.reason[0, 0] == 0        # panel ends with the trade open
    assert np.isnan(e.ret[0])


def test_invalidation_sells_at_the_next_open():
    bars = [(100, 100, 100, 100), (100, 101, 99, 100), (100, 101, 96, 97), (95, 111.5, 94, 111), (111, 113, 110, 112)]
    _, e = one(bars, inv_level=np.array([98.0]))
    assert e.reason[0] == sim.INVALID and e.exit_idx[0] == 3 and e.ret[0] == pytest.approx(-0.05 - COST)
    _, e = one(bars)                                             # without the rule the trade runs to the target
    assert e.reason[0] == sim.TARGET and e.exit_idx[0] == 4


def test_limit_fill_checks_only_the_stop_on_the_entry_bar():
    bars = [(100, 100, 100, 100), (102, 115, 97, 99), (99, 100, 98, 99), (99, 111, 99, 110)]
    a = np.array(bars, dtype=float)
    p = make_panel(a[:, :1], a[:, 1:2], a[:, 2:3], a[:, 3:4])
    e = sim.bracket_events(p, np.array([0]), np.array([1]), 0.12, 0.08, entry_px=np.array([98.0]))
    assert e.reason[0] == sim.TARGET and e.exit_idx[0] == 3 and e.ret[0] == pytest.approx(0.12 - COST)
    e = sim.bracket_events(p, np.array([0]), np.array([1]), 0.12, 0.08, entry_px=np.array([106.0]))
    assert e.reason[0] == sim.STOP and e.exit_idx[0] == 1           # low 97 <= 106 * 0.92


def test_closing_basis_stop():
    bars = [(100, 100, 100, 100), (100, 101, 91, 99), (99, 100, 90, 91), (90, 95, 89, 94)]
    _, e = one(bars, close_stop=True)
    assert e.reason[0] == sim.STOP and e.exit_idx[0] == 3 and e.ret[0] == pytest.approx(-0.10 - COST)


def test_events_agree_with_wide_on_random_data():
    p = random_panel(T=500, S=8, seed=3, vol=0.03)
    w = sim.bracket_wide(p, 0.12, 0.08, horizon=40)
    t, s = np.meshgrid(np.arange(0, 480), np.arange(8), indexing="ij")
    t, s = t.ravel(), s.ravel()
    e = sim.bracket_events(p, s, t + 1, 0.12, 0.08, horizon=40)
    a, b = w.ret[t, s], e.ret
    assert np.array_equal(np.isfinite(a), np.isfinite(b))
    ok = np.isfinite(a)
    assert np.allclose(a[ok], b[ok], atol=1e-6)
    assert np.array_equal(w.reason[t, s][ok], e.reason[ok])
    assert np.array_equal(t[ok] + w.hold[t, s][ok], e.exit_idx[ok])


def test_deoverlap_one_position_per_stock():
    sec = np.array([0, 0, 0, 0, 1])
    t = np.array([10, 11, 15, 16, 11])
    exit_idx = np.array([15, 20, 30, 40, 12])
    take = sim.deoverlap(sec, t, exit_idx)
    assert take.tolist() == [True, False, True, False, True]
    take = sim.deoverlap(sec, t, exit_idx, valid=np.array([False, True, True, True, True]))
    assert take.tolist() == [False, True, False, False, True]


def test_a_price_equal_to_a_level_in_decimal_terms_is_a_touch():
    # 50.0 * 1.12 = 56.00000000000001 in binary floating point; a high of exactly 56.0 must still hit the target
    w, e = one([(50, 50, 50, 50), (50, 51, 49, 50), (50, 56.0, 49.5, 55)])
    assert w.reason[0, 0] == sim.TARGET and w.hold[0, 0] == 2 and w.ret[0, 0] == pytest.approx(0.12 - COST)
    assert e.reason[0] == sim.TARGET and e.exit_idx[0] == 2
    w, e = one([(50, 50, 50, 50), (50, 51, 49, 50), (50, 50.5, 46.0, 47)])
    assert w.reason[0, 0] == sim.STOP and e.reason[0] == sim.STOP


def test_limit_order_filled_at_the_open_is_an_ordinary_open_entry():
    # the day-limit order is above the open: it fills at the open, so the whole bar follows the fill
    bars = [(100, 100, 100, 100), (98, 111, 97, 110), (110, 111, 109, 110)]
    a = np.array(bars, dtype=float)
    p = make_panel(a[:, :1], a[:, 1:2], a[:, 2:3], a[:, 3:4])
    e = sim.bracket_events(p, np.array([0]), np.array([1]), 0.12, 0.08, entry_px=np.array([98.0]))
    assert e.reason[0] == sim.TARGET and e.exit_idx[0] == 1 and e.ret[0] == pytest.approx(0.12 - COST)
    # the same bar with an intraday fill at 99: the high may have come before the fill -> not a target
    bars = [(100, 100, 100, 100), (104, 112, 97, 110), (110, 110.5, 109, 110)]
    a = np.array(bars, dtype=float)
    p = make_panel(a[:, :1], a[:, 1:2], a[:, 2:3], a[:, 3:4])
    e = sim.bracket_events(p, np.array([0]), np.array([1]), 0.12, 0.08, entry_px=np.array([99.0]))
    assert e.reason[0] == 0 or e.exit_idx[0] != 1


def test_forward_return_values_a_stock_that_stops_trading_at_its_last_close():
    nan = np.nan
    bars = [(100, 100, 100, 100), (100, 101, 99, 100), (100, 104, 99, 104), (nan,) * 4, (nan,) * 4, (nan,) * 4]
    a = np.array(bars, dtype=float)
    p = make_panel(a[:, :1], a[:, 1:2], a[:, 2:3], a[:, 3:4])
    f = sim.forward_return(p, 4)
    assert f[0, 0] == pytest.approx(0.04)                       # bought at 100 on bar 1, last close 104
    assert np.isnan(f[2, 0])                                     # no entry bar after the series ended
    assert np.isnan(sim.forward_return(p, 5)[1, 0])              # window runs past the end of the panel
