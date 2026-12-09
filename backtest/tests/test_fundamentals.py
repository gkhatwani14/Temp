import numpy as np
import pandas as pd

from screenbt import fundamentals as fd


def factor_column(T, events, first=0, last=None):
    """Cumulative price factor of one security: `events` = [(session, ratio)], NaN outside [first, last]."""
    last = T - 1 if last is None else last
    col = np.ones(T)
    for e, r in events:
        col[:e] *= r
    col[:first] = np.nan
    col[last + 1:] = np.nan
    return col


def test_a_plain_forward_split_and_a_reverse_split_change_the_share_count():
    sf = np.column_stack([factor_column(100, [(40, 2.0)]), factor_column(100, [(40, 1 / 7.5)]),
                          factor_column(100, [(40, 1.05)])])
    share_f, spin_f = fd.share_factors(sf)
    assert np.allclose(share_f, sf) and np.allclose(spin_f, 1.0)


def test_a_spin_off_adjustment_is_kept_out_of_the_share_basis():
    sf = factor_column(100, [(30, 3.0), (60, 1.323)])[:, None]
    share_f, spin_f = fd.share_factors(sf)
    assert np.allclose(share_f[:30, 0], 3.0) and np.allclose(share_f[30:, 0], 1.0)
    assert np.allclose(spin_f[:60, 0], 1.323) and np.allclose(spin_f[60:, 0], 1.0)
    assert np.allclose(share_f * spin_f, sf)


def test_two_opposite_factors_close_together_are_an_artifact_not_a_spin_off():
    sf = factor_column(300, [(100, 0.2594), (170, 3.637)])[:, None]
    share_f, spin_f = fd.share_factors(sf)
    assert np.allclose(share_f, sf) and np.allclose(spin_f, 1.0)
    # the same factors a year apart are two separate events
    sf = factor_column(600, [(100, 0.2594), (400, 3.637)])[:, None]
    assert np.allclose(fd.share_factors(sf)[1][:400, 0], 3.637)


def test_factors_stay_nan_outside_the_life_of_a_security():
    sf = factor_column(100, [(50, 1.487)], first=10, last=89)[:, None]
    share_f, spin_f = fd.share_factors(sf)
    assert np.isnan(share_f[:10]).all() and np.isnan(spin_f[90:]).all()
    assert np.allclose(spin_f[10:50, 0], 1.487) and np.allclose(share_f[10:90, 0], 1.0)


def test_split_basis_of_a_security_that_stops_trading_before_the_panel_ends():
    """Rows as first reported: 100 shares before a 2:1 split, 200 after; the series ends at session 70."""
    col = fd._filled(factor_column(100, [(40, 2.0)], first=5, last=70))
    shares = np.array([100.0, 100.0, 200.0, 200.0, 200.0])
    p_idx = np.array([10, 30, 50, 65, 80])                  # the last period ends after the last bar
    f = fd._split_basis(shares, p_idx, p_idx + 5, col)
    assert np.allclose(f, [2.0, 2.0, 1.0, 1.0, 1.0])
    # the same history with the early rows restated by the vendor after the split
    f = fd._split_basis(np.full(5, 200.0), p_idx, p_idx + 5, col)
    assert np.allclose(f, 1.0)


def test_split_basis_never_returns_nan_for_a_valid_share_count():
    rng = np.random.default_rng(3)
    for _ in range(50):
        first, last = int(rng.integers(0, 40)), int(rng.integers(60, 100))
        ev = [(int(rng.integers(first + 1, last)), float(rng.choice([2.0, 0.5, 3.0, 1.5])))]
        col = fd._filled(factor_column(100, ev, first=first, last=last))
        p_idx = np.sort(rng.integers(0, 100, 8))
        f = fd._split_basis(rng.uniform(50, 150, 8), p_idx, np.minimum(p_idx + 5, 99), col)
        assert np.isfinite(f).all()


def test_financial_signature():
    ev = pd.DataFrame({
        "sec_id": [0, 0, 1, 1, 2, 2, 3, 3, 4],
        "total_assets": [1000.0] * 9,
        "sales_best": [40.0, 45.0, 900.0, 950.0, 150.0, 160.0, 200.0, 210.0, np.nan],
        "net_property_and_equipment": [5.0, 5.0, 300.0, 300.0, 700.0, 700.0, np.nan, np.nan, 5.0],
        "total_liabilities": [900.0, 910.0, 600.0, 600.0, 800.0, 800.0, 300.0, 300.0, 900.0],
        "investments_and_advances": [200.0, 200.0, 0.0, 0.0, 0.0, 0.0, 700.0, 700.0, 0.0],
    })
    fin = fd.financial_flag(ev)
    assert (fin[ev.sec_id == 0] == 1).all()            # a bank: slow assets, no plant, liabilities 90 % of assets
    assert (fin[ev.sec_id == 1] == 0).all()            # a retailer
    assert (fin[ev.sec_id == 2] == 0).all()            # a utility: slow assets and high debt, but plant-heavy
    assert (fin[ev.sec_id == 3] == 1).all()            # an investment-heavy balance sheet (insurer, property trust)
    assert fin[ev.sec_id == 4].isna().all()            # nothing to judge by


def test_heavy_share_issuance_between_reverse_splits_is_judged_by_market_value():
    """400 M shares at $0.50, diluted tenfold, then a 1:40 reverse split: 100 M shares at $2.00.
    The share count alone suggests the early row was restated (400 M is closer to 100 M than 10 M is);
    the market value ($200 M before and after) shows it was not."""
    col = fd._filled(factor_column(100, [(50, 1 / 40)]))
    px = np.where(np.arange(100) < 50, 0.50 * 40, 2.00)       # price per share on today's basis
    f = fd._split_basis(np.array([400e6, 100e6]), np.array([20, 80]), np.array([25, 85]), col, px)
    assert np.allclose(f, [1 / 40, 1.0])
    # without prices the count decides, as before
    f = fd._split_basis(np.array([400e6, 100e6]), np.array([20, 80]), np.array([25, 85]), col)
    assert np.allclose(f, [1.0, 1.0])


def test_share_count_outliers_are_dropped_and_trends_are_kept():
    adj = np.array([200.0, 205.0, 1500.0, 204.0, 203.0, 201.0, 199.0])
    out = fd._drop_outliers(adj)
    assert np.isnan(out[2]) and np.isfinite(np.delete(out, 2)).all()
    growing = 10.0 * 3.0 ** np.arange(8)                      # a company that triples its share count every quarter
    assert np.isfinite(fd._drop_outliers(growing)).all()
    step = np.array([100.0] * 5 + [500.0] * 5)                # a lasting change of level is not an outlier
    assert np.isfinite(fd._drop_outliers(step)).all()
