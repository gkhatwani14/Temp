"""No signal field at session t may change when the bars after t change.

Each technical module is built twice: on a random panel and on a copy whose bars after a cut-off session are
replaced by a different random path. Every gate, exclusion, scorecard item and extra field must agree up to
the cut-off."""
import numpy as np
import pandas as pd
import pytest

from screenbt.features import Features
from screenbt.scenarios import Context, s00, s01, s02, s03
from conftest import make_panel, random_panel

CUT = 700
# entry plans that look forward on purpose: the trade is only opened once the wait is over
FORWARD_BY_DESIGN = {"stab_wait"}


def _ctx(p, mk):
    T = p.shape[0]
    panic = np.zeros(T, dtype=bool)
    panic[::7] = True                                     # exercise the S00 panic switch as well
    regime = pd.DataFrame({"panic": panic}, index=p.dates)
    return Context(panel=p, feat=Features(p), regime=regime, mkt_close=mk)


@pytest.fixture(scope="module")
def pair():
    a = random_panel(T=900, S=40, seed=21, vol=0.03)
    b = random_panel(T=900, S=40, seed=22, vol=0.03)
    T = a.shape[0]
    mix = {}
    for name in ("open", "high", "low", "close", "volume"):
        x, y = getattr(a, name).copy(), getattr(b, name)
        scale = (a.close[CUT] / b.close[CUT]) if name != "volume" else 1.0
        x[CUT + 1:] = y[CUT + 1:] * scale                 # a different future, spliced without a jump
        mix[name] = x
    c = make_panel(mix["open"], mix["high"], mix["low"], mix["close"], mix["volume"])
    rng = np.random.default_rng(3)
    mk_a = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.01, T)))
    mk_c = mk_a.copy()
    mk_c[CUT + 1:] = mk_a[CUT] * np.exp(np.cumsum(rng.normal(-0.001, 0.02, T - CUT - 1)))
    return _ctx(a, mk_a), _ctx(c, mk_c)


def _same(x, y, name):
    x, y = np.asarray(x)[:CUT + 1], np.asarray(y)[:CUT + 1]
    if x.dtype.kind == "f":
        ok = np.isclose(x, y, rtol=1e-5, atol=1e-8, equal_nan=True)
    else:
        ok = x == y
    assert ok.all(), f"{name}: {int((~ok).sum())} cells up to the cut-off depend on later bars"


@pytest.mark.parametrize("mod,kwargs", [(s00, {}), (s01, {}), (s02, {}), (s02, {"reading": "B"}), (s02, {"reading": "D"}),
                                        (s03, {}), (s03, {"leg_b_mode": "window"}), (s03, {"leg_b_mode": "none"})])
def test_no_lookahead(pair, mod, kwargs):
    a, c = pair
    sa, sc = mod.build(a, **kwargs), mod.build(c, **kwargs)
    assert sa.gate[:CUT + 1].any()
    _same(sa.gate, sc.gate, "gate")
    for group in ("excl", "score", "extra"):
        da, dc = getattr(sa, group), getattr(sc, group)
        assert da.keys() == dc.keys()
        for k in da:
            if k in FORWARD_BY_DESIGN:
                continue
            _same(da[k], dc[k], f"{group}.{k}")
    if sa.penalty is not None:
        _same(sa.penalty, sc.penalty, "penalty")
