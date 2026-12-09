import numpy as np
import pandas as pd
import pytest

from screenbt import report as R


def test_number_formats():
    assert R.spct(0.0035) == "+0.35%"
    assert R.spct(-0.0035) == "−0.35%"
    assert R.pct(0.433) == "43.3%"
    assert R.pts(-0.024) == "−2.4"
    assert R.pval(0.0698) == "0.070" and R.pval(0.242) == "0.24" and R.pval(0.0004) == "< 0.001"
    assert R.est(0.0035, -0.001, 0.008) == "+0.35% (−0.10% to +0.80%)"
    assert R.est(0.0035, np.nan, 0.008) == "+0.35%"


def test_ranges_hidden_below_the_effective_month_floor():
    many = pd.Series({"excess": 0.003, "ex_lo": -0.001, "ex_hi": 0.007, "ex_p": 0.2, "eff_months": R.MIN_EFF_MONTHS})
    few = many.copy()
    few["eff_months"] = R.MIN_EFF_MONTHS - 0.1
    assert not R.few(many) and R.few(few)
    assert R.est_r(many) == "+0.30% (−0.10% to +0.70%)" and R.pval_r(many) == "0.20"
    assert R.est_r(few) == "+0.30%" and R.pval_r(few) == ""
    unknown = many.drop("eff_months")                              # no month count: the range is shown
    assert not R.few(unknown) and R.est_r(unknown) == R.est_r(many)


def test_check_stops_the_build():
    assert R.check(True, "holds") == ""
    with pytest.raises(AssertionError):
        R.check(False, "does not hold")
