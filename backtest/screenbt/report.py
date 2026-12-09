"""Builds the validation report from the result tables.

    python -m screenbt.report RES_DIR TEMPLATE OUT_MD [--px RES_PX_DIR]

The template is Markdown. Text inside double braces is a Python expression that is evaluated against the
helpers of this module, for example `{{ pct(H('S02').target) }}` or `{{ t_arms('S03') }}`. Every number of
the report is therefore looked up in the CSV tables when the report is built; a placeholder that cannot be
evaluated stops the build instead of printing a stale figure. `{{ check(condition, 'claim') }}` prints
nothing and stops the build when a statement made in the prose is no longer true of the tables.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

MINUS = "−"
KEYS = ("S00", "S01", "S02", "S03", "S04")
NEW = ("S01", "S02", "S03", "S04")
# names of the exit rules in exit_study.csv
BRACKETS = ("+12 % / -8 %", "+15 % / -10 %", "+18 % / -12 %", "+24 % / -16 %", "+30 % / -20 %",
            "stop 2 x ATR, target 3 x ATR", "stop 3 x ATR, target 4.5 x ATR")
EXITS = BRACKETS + ("stop -8 % only (no target)", "target +12 % only (no stop)", "hold 21 sessions", "hold 63 sessions",
                    "hold 126 sessions")
MIN_EFF_MONTHS = 5    # below this many effective signal months a bootstrap range is not shown
BASE_EXIT = {"S00": "+12 % / -8 %", "S01": "+12 % / -8 %", "S02": "+12 % / -8 %", "S03": "+15 % / -10 %",
             "S04": "+12 % / -8 %"}
NAMES = {"S00": "S00 Deep-Oversold (control)", "S01": "S01 Early-Stage Recovery", "S02": "S02 Pullback in an Uptrend",
         "S03": "S03 Momentum Breakout", "S04": "S04 Earnings-Surprise Drift"}
SHORT = {"S00": "S00 oversold (control)", "S01": "S01 early recovery", "S02": "S02 pullback", "S03": "S03 breakout",
         "S04": "S04 earnings drift"}
OWN = {"S00": "R1 panic", "S01": "R1 panic", "S02": "R3 + R4 uptrend", "S03": "R4 calm uptrend",
       "S04": "earnings season, any regime"}
REGIME = {"R1": "R1: index below its 200-day average, VIX above 25", "R2": "R2: index below its 200-day average, VIX 25 or lower",
          "R3": "R3: index above its 200-day average, VIX 18 or higher or a flat 200-day average",
          "R4": "R4: index above its 200-day average, VIX below 18, 200-day average not flat", "ALL": "All sessions"}
BRACKET = {"S00": "+12% / −8%", "S01": "+12% / −8%", "S02": "+12% / −8%", "S03": "+15% / −10%", "S04": "+12% / −8%"}
GROUP_LABEL = {"PRIMARY": "Its own regime", "SECONDARY": "Secondary regime (R2)", "OFF": "Regimes the table calls off-regime",
               "ELSEWHERE": "All sessions outside its own regime", "ALL": "All sessions", "R1": "R1", "R2": "R2", "R3": "R3",
               "R4": "R4", "SEASON": "Earnings-season weeks", "OFFSEASON": "Outside the earnings season"}
GROUPS = {"S00": ("PRIMARY", "ELSEWHERE", "R1", "R2", "R3", "R4", "ALL"),
          "S01": ("PRIMARY", "SECONDARY", "OFF", "R1", "R2", "R3", "R4", "ALL"),
          "S02": ("PRIMARY", "ELSEWHERE", "R1", "R2", "R3", "R4", "ALL"),
          "S03": ("PRIMARY", "ELSEWHERE", "R1", "R2", "R3", "R4", "ALL"),
          "S04": ("PRIMARY", "OFFSEASON", "R1", "R2", "R3", "R4", "ALL")}
ONE_POSITION = "one position per stock"
ARM_TEXT = {
    ("S00", "A"): "Simple version: bought at the next open, +12% / −8% bracket",
    ("S00", "B"): "As written: bought only after five sessions without a new 20-session closing low",
    ("S01", "A"): "Simple version: bought at the next open, +12% / −8% bracket",
    ("S01", "Bx"): "Next open, with the prompt's exit on a close below the higher low",
    ("S01", "Be"): "The prompt's limit entry (at the 20-day average or the higher low), bracket only",
    ("S01", "B"): "As written: limit entry and higher-low exit",
    ("S02", "A"): "Simple version: bought at the next open, +12% / −8% bracket",
    ("S02", "Be"): "The prompt's entry (only on a turn-signal day), bracket only",
    ("S02", "Bx"): "Next open, with the prompt's exit on a close below the 200-day or 100-day average",
    ("S02", "B"): "As written: turn-signal entry and moving-average exit",
    ("S03", "A"): "Simple version: bought at the next open, +15% / −10% bracket",
    ("S03", "Be"): "The prompt's entry (only within 5% above the breakout level), bracket only",
    ("S03", "Bx"): "Next open, with the prompt's exit on a close below the breakout level on above-average volume",
    ("S03", "B"): "As written: buy-zone entry and failed-breakout exit",
    ("S03", "Bnv"): "Buy-zone entry, exit on any close below the breakout level",
    ("S03", "A12"): "Next open with the +12% / −8% bracket (allowed by the prompt when the pivot is within 8%)",
    ("S04", "A"): "Simple version: bought at the next open, +12% / −8% bracket",
    ("S04", "Be"): "The prompt's entry (not before the second session after the reaction day), bracket only",
    ("S04", "Bx"): "Next open, with the prompt's exit on a close below the gap floor",
    ("S04", "B"): "As written: consolidation entry and gap-floor exit",
}
ARM_BASE = {
    ("S00", "B"): "any stock bought on the same entry day",
    ("S01", "Be"): "the same limit order in every stock above its 20-day average",
    ("S01", "B"): "the same limit order and exit in every stock above its 20-day average",
    ("S02", "Bx"): "every uptrend stock, same exit rule",
    ("S02", "B"): "every uptrend stock, same exit rule",
}
RULE_TEXT = {
    "X1_rsi_lt15": "RSI below 15 (\"falling knife\")",
    "X2_fence": "More than 25% below the 50-day average",
    "X1_chase": "Chase guard: more than 10% above the 20-day average or 20% above the 30-session low",
    "X2_relapse": "Relapse guard: a 20-session closing low made within the past five sessions",
    "X3_carryover": "Carry-over: RSI low below 15 fewer than 10 sessions ago",
    "X1_distribution": "Distribution guard: heavy-volume down day inside the pullback",
    "X2_trend_break": "Trend-break guard: close below the 200-day average in the last 10 sessions",
    "X3_depth": "Depth guard: more than 20% below the 52-week high",
    "X1_rsi_gt80": "RSI above 80",
    "X2_extended": "More than 10% above the breakout level",
    "X2_exhausted": "Exhausted reaction: more than 20% above the pre-report close",
}
ITEM_TEXT = {
    "SC1_rsi_band": "RSI in a scored band", "SC2_divergence": "Bullish RSI divergence", "SC3_stabilised": "Price stabilisation",
    "SC4_capitulation_vol": "Capitulation volume exhausted",
    "SC1_higher_low": "Higher low confirmed", "SC2_ma20_rising": "20-day average rising",
    "SC3_updown_volume": "Up-day volume above down-day volume", "SC4_macd_cross": "MACD crossed up in the last 10 sessions",
    "SC1_light_volume": "Pullback on below-average volume", "SC2_support_100dma": "No close below the 100-day average in the last 5 sessions",
    "SC3_rel_strength": "6-month relative strength above the index", "SC4_ma200_rising": "200-day average rising", "SC5_turn": "Turn signal",
    "SC1_rsi_60_75": "RSI between 60 and 75", "SC2_volume_2x": "Breakout volume at least twice the average",
    "SC3_tight_base": "Base at most 25% deep", "SC4_est_revision": "FY1 estimate above its level 90 days ago",
    "SC5_rs_new_high": "Relative-strength line at a 52-week high", "SC6_buy_zone": "Within 5% of the breakout level",
    "SC1_revenue_beat": "Revenue beat", "SC3_zacks_rank1": "Zacks Rank 1", "SC4_report_volume_2x": "Report-day volume at least twice the average",
    "SC5_second_beat": "Second EPS beat in a row", "SC6_op_margin_up": "Operating margin up year on year",
}


# ---- formatting -----------------------------------------------------------------------------------------
def _exit_name(name) -> str:
    return (str(name).replace(" %", "%").replace("/ -", "/ " + MINUS).replace("stop -", "stop " + MINUS)
            .replace(" x ATR", " × ATR"))


_SIGNED_ZERO = re.compile(r"^[+-](0(?:\.0+)?%?)$")


def _neg(s: str) -> str:
    """Typographic minus sign; a value that rounds to zero is shown without a sign."""
    m = _SIGNED_ZERO.match(s)
    return m.group(1) if m else s.replace("-", MINUS)


def isnum(x) -> bool:
    try:
        return x is not None and bool(np.isfinite(float(x)))
    except (TypeError, ValueError):
        return False


def pct(x, d: int = 1) -> str:
    """Share or level: 0.433 -> 43.3%"""
    return "n/a" if not isnum(x) else _neg(f"{float(x) * 100:.{d}f}%")


def spct(x, d: int = 2) -> str:
    """Signed return: 0.0035 -> +0.35%"""
    return "n/a" if not isnum(x) else _neg(f"{float(x) * 100:+.{d}f}%")


def pts(x, d: int = 1) -> str:
    """Signed difference of two shares in percentage points: 0.024 -> +2.4"""
    return "n/a" if not isnum(x) else _neg(f"{float(x) * 100:+.{d}f}")


def pp(x, d: int = 2) -> str:
    """Unsigned size in percentage points: 0.0061 -> 0.61"""
    return "n/a" if not isnum(x) else _neg(f"{float(x) * 100:.{d}f}")


def num(x) -> str:
    return "n/a" if not isnum(x) else f"{int(round(float(x))):,}"


def dec(x, d: int = 1) -> str:
    return "n/a" if not isnum(x) else _neg(f"{float(x):.{d}f}")


def pval(x) -> str:
    if not isnum(x):
        return "n/a"
    x = float(x)
    if x < 0.001:
        return "< 0.001"
    if x >= 0.995:
        return "> 0.99"
    return f"{x:.3f}" if x < 0.1 else f"{x:.2f}"


def rng(lo, hi, d: int = 2, f=spct) -> str:
    return f"{f(lo, d)} to {f(hi, d)}"


def est(x, lo, hi, d: int = 2, f=spct) -> str:
    """Estimate with its 95 % range: +0.35% (−0.10% to +0.80%)"""
    return f"{f(x, d)} ({f(lo, d)} to {f(hi, d)})" if isnum(lo) and isnum(hi) else f(x, d)


def esti(x, lo, hi, d: int = 2, f=spct) -> str:
    """The same for use inside parentheses: +0.35%, range −0.10% to +0.80%"""
    return f"{f(x, d)}, range {f(lo, d)} to {f(hi, d)}" if isnum(lo) and isnum(hi) else f(x, d)


def cap(s: str) -> str:
    return s[0].upper() + s[1:] if s else s


def few(r) -> bool:
    """True when a result rests on fewer than MIN_EFF_MONTHS effective signal months; its range and p are then
    not shown (METHODOLOGY.md, section 8)."""
    return isnum(r.get("eff_months")) and float(r.eff_months) < MIN_EFF_MONTHS


def est_r(r, x: str = "excess", lo: str = "ex_lo", hi: str = "ex_hi", d: int = 2, f=spct) -> str:
    """`est` for one table row, without the range when the row rests on too few effective months."""
    return f(r[x], d) if few(r) else est(r[x], r.get(lo), r.get(hi), d, f)


def pval_r(r, p: str = "ex_p") -> str:
    return "" if few(r) or not isnum(r.get(p)) else pval(r[p])


def check(cond, claim: str) -> str:
    """Guards a sentence of the report: renders as nothing when the claim holds in the tables and stops the
    build when it does not, so the prose cannot drift away from the numbers after a re-run."""
    if not bool(cond):
        raise AssertionError(f"claim no longer holds: {claim}")
    return ""


def table(headers: list[str], rows: list[list], align: str | None = None) -> str:
    align = align or ("l" + "r" * (len(headers) - 1))
    line = {"l": ":--", "r": "--:", "c": ":-:"}
    out = ["| " + " | ".join(headers) + " |", "| " + " | ".join(line[a] for a in align) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(v).replace("|", "/") for v in r) + " |")
    return "\n".join(out)


# ---- data ---------------------------------------------------------------------------------------------
class Tables:
    def __init__(self, res: Path, px: Path | None = None):
        self.res, self.px = Path(res), (Path(px) if px else None)
        self._c: dict = {}

    def get(self, name: str, px: bool = False) -> pd.DataFrame:
        key = (name, px)
        if key not in self._c:
            d = self.px if px else self.res
            self._c[key] = pd.read_csv(d / f"{name}.csv")
        return self._c[key]

    def has(self, name: str, px: bool = False) -> bool:
        d = self.px if px else self.res
        return d is not None and (d / f"{name}.csv").exists()


def _one(df: pd.DataFrame, mask, what: str, show: str | None = None) -> pd.Series:
    r = df[np.asarray(mask, dtype=bool)]
    if len(r) != 1:
        have = f"; have {sorted(set(df[show].astype(str)))[:40]}" if show and show in df else ""
        raise KeyError(f"{what}: {len(r)} rows{have}")
    return r.iloc[0]


def _has(col: pd.Series, part: str) -> pd.Series:
    return col.astype(str).str.contains(part, regex=False)


class Report:
    def __init__(self, res: Path, px: Path | None = None):
        self.T = Tables(res, px)

    # ---- single rows -----------------------------------------------------------------------------------
    def H(self, key: str, arm: str = "A", group: str = "PRIMARY", px: bool = False) -> pd.Series:
        h = self.T.get("headline", px)
        return _one(h, (h.scenario == key) & (h.arm == arm) & (h.group == group), f"headline {key}/{arm}/{group}")

    def PT(self, key: str, px: bool = False) -> pd.Series:
        p = self.T.get("primary_tests", px)
        return _one(p, p.scenario == key, f"primary_tests {key}")

    def F(self, key: str, k: int, group: str = "PRIMARY", basis: str = ONE_POSITION) -> pd.Series:
        f = self.T.get("forward_returns")
        return _one(f, (f.scenario == key) & (f.sessions_ahead == k) & (f.group == group) & f.basis.str.startswith(basis),
                    f"forward {key}/{k}/{group}/{basis}")

    def X(self, key: str, exit_: str, group: str = "PRIMARY", fixed: bool = False) -> pd.Series:
        """One row of the exit study (one position per stock under each rule; `fixed` = entries held fixed)."""
        e = self.T.get("exit_study_fixed" if fixed else "exit_study")
        return _one(e[e.scenario == key], (e[e.scenario == key].exit == exit_) & (e[e.scenario == key].group == group),
                    f"exit study {key}/{exit_}", "exit")

    def XF(self, key: str, exit_: str, group: str = "PRIMARY") -> pd.Series:
        return self.X(key, exit_, group, fixed=True)

    def RD(self, a: str, b: str, measure: str = "target rate, +12") -> pd.Series:
        """Universe result in regime a minus regime b (regime_differences.csv)."""
        d = self.T.get("regime_differences")
        return _one(d, (d.a == a) & (d.b == b) & d.measure.str.startswith(measure), f"regime difference {a}-{b}/{measure}")

    def CB(self, set_part: str, statistic: str = "selection edge") -> pd.Series:
        """Error rate of the bootstrap at a nominal 5 % (calibration.csv)."""
        d = self.T.get("calibration")
        return _one(d, (d["set"] == set_part) & d.statistic.str.startswith(statistic), f"calibration {set_part}/{statistic}", "set")

    def PF(self, key: str, fact_part: str) -> pd.Series:
        """One fact about how a prompt's rule behaves on the data (prompt_facts.csv)."""
        f = self.T.get("prompt_facts")
        d = f[f.scenario == key]
        exact = d.fact == fact_part
        return _one(d, exact if exact.any() else _has(d.fact, fact_part), f"prompt fact {key}/{fact_part}", "fact")

    def B(self, group: str, window: str = "2018") -> pd.Series:
        b = self.T.get("baseline_by_regime")
        return _one(b, b["window"].str.startswith(window) & (b.group == group), f"baseline {group}/{window}")

    def P(self, key: str, rule_part: str) -> pd.Series:
        p = self.T.get("paired_arms")
        d = p[p.scenario == key]
        return _one(d, _has(d.rule, rule_part), f"paired {key}/{rule_part}", "rule")

    def FU(self, key: str, set_part: str, group: str = "PRIMARY") -> pd.Series:
        f = self.T.get("funnel")
        d = f[(f.scenario == key) & (f.group == group)]
        return _one(d, _has(d.set, set_part), f"funnel {key}/{set_part}", "set")

    def S(self, key: str, variant_part: str) -> pd.Series:
        s = self.T.get("sensitivities")
        d = s[s.scenario == key]
        return _one(d, _has(d.variant, variant_part), f"sensitivity {key}/{variant_part}", "variant")

    def FAM(self, measure: str, weighting_part: str = "equal") -> pd.Series:
        f = self.T.get("family_test")
        return _one(f, (f.measure == measure) & _has(f.weighting, weighting_part), f"family {measure}/{weighting_part}")

    def RF(self, key: str, measure: str) -> pd.Series:
        f = self.T.get("regime_fit")
        d = f[f.scenario == key]
        return _one(d, d.measure == measure, f"regime_fit {key}/{measure}", "measure")

    def K3(self, bucket_part: str) -> pd.Series:
        f = self.T.get("s03_extras")
        return _one(f, _has(f.bucket, bucket_part), f"s03_extras {bucket_part}", "bucket")

    def K4(self, bucket_part: str) -> pd.Series:
        f = self.T.get("s04_extras")
        return _one(f, _has(f.bucket, bucket_part), f"s04_extras {bucket_part}", "bucket")

    def G4(self, set_part: str) -> pd.Series:
        f = self.T.get("s04_gates")
        return _one(f, _has(f.set, set_part), f"s04_gates {set_part}", "set")

    def X0(self, bucket_part: str, group: str = "PRIMARY") -> pd.Series:
        f = self.T.get("s00_extras")
        d = f[f.group == group]
        return _one(d, _has(d.bucket, bucket_part), f"s00_extras {bucket_part}/{group}", "bucket")

    def X1(self, arm: str, baseline_part: str, group: str = "PRIMARY") -> pd.Series:
        f = self.T.get("s01_extras")
        d = f[(f.arm == arm) & (f.group == group)]
        return _one(d, d.baseline.str.startswith(baseline_part), f"s01_extras {arm}/{baseline_part}/{group}", "baseline")

    def X2(self, arm: str, baseline_part: str) -> pd.Series:
        f = self.T.get("s02_extras")
        d = f[f.arm == arm]
        return _one(d, d.baseline.str.startswith(baseline_part), f"s02_extras {arm}/{baseline_part}", "baseline")

    def T1(self, key: str, set_part: str, arm: str = "A") -> pd.Series:
        f = self.T.get("tier1_trades")
        d = f[(f.scenario == key) & (f.arm == arm)]
        return _one(d, _has(d.set, set_part), f"tier1_trades {key}/{set_part}", "set")

    def TN(self, key: str, ranking: str, n: int = 3, pool: str = "technical passers") -> pd.Series:
        t = self.T.get("top_n")
        d = t[(t.scenario == key) & (t.group == "PRIMARY") & (t.top_n == n)]
        return _one(d, (d.pool == pool) & d.ranking.str.startswith(ranking), f"top_n {key}/{ranking}/{n}/{pool}", "ranking")

    def EX(self, key: str, rule_part: str, set_part: str = "alone") -> pd.Series:
        x = self.T.get("exclusions")
        d = x[x.scenario == key]
        return _one(d, _has(d.rule, rule_part) & _has(d.set, set_part), f"exclusions {key}/{rule_part}", "rule")

    def SI(self, key: str, item_part: str) -> pd.Series:
        x = self.T.get("scorecard_items")
        d = x[x.scenario == key]
        return _one(d, _has(d["item"], item_part), f"scorecard item {key}/{item_part}", "item")

    def SB(self, key: str) -> pd.Series:
        b = self.T.get("scorecard_buckets")
        return b[b.scenario == key].sort_values("score").iloc[0]

    def Y(self, key: str, year: int) -> pd.Series:
        y = self.T.get("by_year")
        return _one(y, (y.scenario == key) & (y.year == year), f"by_year {key}/{year}")

    def EP(self, key: str, start_part: str) -> pd.Series:
        e = self.T.get("by_episode")
        d = e[e.scenario == key]
        return _one(d, d.start.astype(str).str.startswith(start_part), f"by_episode {key}/{start_part}", "start")

    def R(self, key: str, group: str = "PRIMARY_RECENT") -> pd.Series:
        r = self.T.get("recent")
        return _one(r, (r.scenario == key) & (r.group == group), f"recent {key}/{group}")

    def V(self, key: str, reading_part: str, arm: str = "A") -> pd.Series:
        v = self.T.get("variants")
        d = v[(v.scenario == key) & (v.arm == arm)]
        return _one(d, _has(d.reading, reading_part), f"variants {key}/{reading_part}", "reading")

    def FO(self, key: str, rule_part: str) -> pd.Series:
        f = self.T.get("fundamentals_overlay")
        d = f[f.scenario == key]
        return _one(d, _has(d.rule, rule_part), f"fundamentals_overlay {key}/{rule_part}", "rule")

    def TD(self, key: str, px: bool = False) -> pd.Series:
        """Stop-outs and holding periods of a screen's planned-test trades (trade_detail.csv)."""
        t = self.T.get("trade_detail", px)
        return _one(t, t.scenario == key, f"trade_detail {key}")

    def CAL(self, year: int | None = None) -> pd.Series:
        """Sessions per regime in one year, or summed over the main window (2018 onwards)."""
        c = self.T.get("regime_calendar")
        if year is not None:
            return _one(c, c.year == year, f"regime_calendar {year}")
        return c[c.year >= 2018].drop(columns="year").sum()

    # ---- counts used in the text -----------------------------------------------------------------------
    def episodes_up(self, key: str = "S00") -> tuple[int, int]:
        """(episodes in which the picks made money on average, episodes with trades)"""
        e = self.T.get("by_episode")
        d = e[(e.scenario == key) & (e.n_trades > 0)]
        return int((d["mean"] > 0).sum()), int(len(d))

    def episodes_base_up(self, key: str = "S00") -> tuple[int, int]:
        """(episodes in which any stock bought on the picks' signal days made money on average, episodes with trades)"""
        e = self.T.get("by_episode")
        d = e[(e.scenario == key) & (e.n_trades > 0)]
        return int((d["base"] > 0).sum()), int(len(d))

    def episodes_beat(self, key: str = "S00") -> tuple[int, int]:
        """(episodes in which the picks beat the same-day universe, episodes with trades)"""
        e = self.T.get("by_episode")
        d = e[(e.scenario == key) & (e.n_trades > 0)]
        return int((d["excess"] > 0).sum()), int(len(d))

    def years_beat(self, key: str) -> tuple[int, int]:
        y = self.T.get("by_year")
        d = y[(y.scenario == key) & (y.n_trades > 0)]
        return int((d["excess"] > 0).sum()), int(len(d))

    def years_up(self, key: str) -> tuple[int, int]:
        y = self.T.get("by_year")
        d = y[(y.scenario == key) & (y.n_trades > 0)]
        return int((d["mean"] > 0).sum()), int(len(d))

    def n_items(self, key: str, p_max: float = 0.05) -> tuple[int, int]:
        """(scorecard items whose 'with minus without' difference is positive with p below p_max, items tested)"""
        x = self.T.get("scorecard_items")
        d = x[(x.scenario == key) & x["diff"].notna()]
        return int(((d["diff"] > 0) & (d.p_le0 < p_max)).sum()), int(len(d))

    def items_count(self, p_max: float = 0.05) -> tuple[int, int, int]:
        """Scorecard items over all screens: (point went with a better result, with a worse result, items tested),
        each at the one-sided level p_max."""
        x = self.T.get("scorecard_items")
        d = x[x["diff"].notna()]
        return int((d.p_le0 < p_max).sum()), int((d.p_le0 > 1 - p_max).sum()), int(len(d))

    def items_range_count(self) -> tuple[int, int]:
        """Scorecard items over all screens whose 95 % range lies wholly above zero, and wholly below."""
        x = self.T.get("scorecard_items")
        return int((x.diff_lo > 0).sum()), int((x.diff_hi < 0).sum())

    def overlay_count(self, tier: str = "T1", p_max: float = 0.05) -> tuple[int, int, int]:
        """Single fundamental rules of one tier over all screens: (passers ahead, failers ahead, rules tested),
        each at the one-sided level p_max. The combined rows ("ALL modelled gates", "at least half") are left out."""
        f = self.T.get("fundamentals_overlay")
        d = f[f.rule.str.startswith(tier + " ") & f["diff"].notna() & ~f.rule.str.contains("ALL modelled|at least half")]
        return int((d.p_le0 < p_max).sum()), int((d.p_le0 > 1 - p_max).sum()), int(len(d))

    def overlay_all_positive(self) -> list[str]:
        """Fundamental rules that exist under the same name in all five screens and whose passers did better than
        their failers in every one of them."""
        f = self.T.get("fundamentals_overlay")
        out = []
        for rule, d in f[f["diff"].notna()].groupby("rule"):
            if d.scenario.nunique() == len(KEYS) and bool((d["diff"] > 0).all()):
                out.append(str(rule))
        return sorted(out)

    def overlay_range(self, rule_part: str) -> tuple[float, float]:
        """Smallest and largest 'pass minus fail' difference of one fundamental rule over the screens."""
        f = self.T.get("fundamentals_overlay")
        d = f[_has(f.rule, rule_part) & f["diff"].notna()]
        return float(d["diff"].min()), float(d["diff"].max())

    # ---- tables ----------------------------------------------------------------------------------------
    def t_outcomes(self) -> str:
        rows = []
        for k in KEYS:
            r = self.H(k)
            rows.append([NAMES[k], OWN[k], BRACKET[k], num(r.n_trades), f"{pct(r.target)} / {pct(r.stop)} / {pct(1 - r.target - r.stop)}",
                         pct(r.breakeven), est(r["mean"], r.mean_lo, r.mean_hi)])
        return table(["Screen", "Its own regime", "Bracket", "Trades", "Target first / stop first / held to the end",
                      "Target rate needed to break even", "Mean return per trade (95% range)"], rows, "lllrrrr")

    def t_selection(self) -> str:
        rows = []
        for k in KEYS:
            r = self.PT(k)
            rows.append([SHORT[k], f"{pct(r.target)} / {spct(r['mean'])}", f"{pct(r.base_target)} / {spct(r.base)}",
                         est(r.excess, r.ex_lo, r.ex_hi), pval(r.ex_p), pval(r.ex_p_holm) if r.role == "tested" else "control",
                         f"{pp(r.mde)} pp", f"{est(r.hit_edge, r.hit_lo, r.hit_hi, 1, pts)}; p {pval(r.hit_p)}"])
        return table(["Screen (own regime)", "Picks: target hit / mean", "Any stock, same day: target hit / mean",
                      "Selection edge per trade (95% range)", "p", "p, Holm-adjusted", "Smallest edge the test would find",
                      "Target-hit edge in points (95% range); p"], rows)

    def t_weightings(self) -> str:
        rows = []
        for k in KEYS:
            r = self.H(k)
            rows.append([SHORT[k], "each trade", f"{pct(r.target)} / {spct(r['mean'])}", f"{pct(r.base_target)} / {spct(r.base)}",
                         est(r.excess, r.ex_lo, r.ex_hi)])
            rows.append(["", "each signal day", f"{pct(r.day_target)} / {spct(r.day_mean)}", f"{pct(r.day_base_target)} / {spct(r.day_base)}",
                         est(r.day_excess, r.day_lo, r.day_hi)])
            rows.append(["", "each signal month", f"{pct(r.mo_target)} / {spct(r.mo_mean)}", f"{pct(r.mo_base_target)} / {spct(r.mo_base)}",
                         spct(r.mo_excess)])
            rows.append(["", "each trade, at most 100 per month", "", "", est(r.cap_excess, r.cap_lo, r.cap_hi)])
        return table(["Screen (own regime)", "Equal weight on", "Picks: target hit / mean", "Any stock, same day: target hit / mean",
                      "Selection edge (95% range)"], rows, "llrrr")

    def t_regime_diffs(self) -> str:
        d = self.T.get("regime_differences")
        d = d[d.measure.str.startswith("target rate, +12")]
        rows = []
        for _, r in d.iterrows():
            rows.append([f"{r.a} minus {r.b}", f"{pct(r.a_value)} vs {pct(r.b_value)}", est(r["diff"], r.diff_lo, r.diff_hi, 1, pts),
                         f"{pct(r.a_early, 0)} vs {pct(r.b_early, 0)}", f"{pct(r.a_late, 0)} vs {pct(r.b_late, 0)}"])
        return table(["Regimes compared", "Target reached first, any stock", "Difference in points (95% range)",
                      "March 2018 to 2022", "2023 to May 2026"], rows, "lrrrr")

    def t_concentration(self) -> str:
        rows = []
        for k in KEYS:
            r = self.H(k)
            rows.append([SHORT[k], num(r.n_trades), num(r.n_stocks), num(r.n_days), num(r.n_months), dec(r.eff_months, 1),
                         pct(r.top3_month_share, 0), f"{int(r.top_year)}: {pct(r.top_year_trade_share, 0)} of trades, "
                         f"{pct(r.top_year_day_share, 0)} of signal days", pct(r.reentry5, 0)])
        return table(["Screen (own regime)", "Trades", "Stocks", "Signal days", "Signal months", "Effective months",
                      "Share of trades in the 3 busiest months", "Busiest year",
                      "Trades opened within 5 sessions of the same stock's previous exit"], rows)

    def t_arms(self, key: str, group: str = "PRIMARY") -> str:
        h = self.T.get("headline")
        d = h[(h.scenario == key) & (h.group == group)]
        rows = []
        for _, r in d.iterrows():
            mixed = not bool(r.like_for_like)
            base = ARM_BASE.get((key, r.arm), "any stock, plain bracket †" if mixed else "any stock bought at the same open, same bracket")
            rows.append([ARM_TEXT.get((key, r.arm), f"{r.arm}: {r.arm_label}"), num(r.n_signals), num(r.n_trades), pct(r.target), pct(r.stop),
                         pct(r.invalid) if isnum(r.invalid) and r.invalid > 0 else "", dec(r.hold, 0),
                         est_r(r, "mean", "mean_lo", "mean_hi"), base, est_r(r)])
        return table(["How the pick is traded", "Signals", "Trades", "Target first", "Stop first", "Sold by the prompt's exit rule",
                      "Sessions held (mean)", "Mean per trade (95% range)", "Compared with", "Picks minus that (95% range)"], rows,
                     "lrrrrrrrlr")

    def t_decomp(self) -> str:
        h = self.T.get("headline")
        d = h[(h.group == "PRIMARY") & h.sel_excess.notna()]
        rows = []
        for _, r in d.iterrows():
            rows.append([SHORT[r.scenario], ARM_TEXT.get((r.scenario, r.arm), f"{r.arm}: {r.arm_label}"), num(r.n_trades), spct(r["mean"]),
                         est(r.sel_excess, r.sel_lo, r.sel_hi), est(r.exit_diff, r.exit_lo, r.exit_hi), pval(r.exit_p)])
        return table(["Screen (own regime)", "How the pick is traded", "Trades", "Mean per trade",
                      "Selection: the same entries under the plain bracket, minus the same-day universe (95% range)",
                      "Effect of the prompt's exit rule on those entries (95% range)", "Share of resamples in which the exit rule did not help"],
                     rows, "llrrrrr")

    def t_regimes(self, key: str, arm: str = "A") -> str:
        h = self.T.get("headline")
        d = h[(h.scenario == key) & (h.arm == arm)]
        rows, seen = [], set()
        for g in GROUPS[key]:
            if g not in set(d.group):
                continue
            r = d[d.group == g].iloc[0]
            sig = (int(r.sessions), int(r.n_trades))
            if g in ("R1", "R2", "R3", "R4") and sig in seen:        # the same sessions as the own or secondary regime above
                continue
            seen.add(sig)
            label = GROUP_LABEL[g] + (f" ({OWN[key]})" if g == "PRIMARY" else "")
            if not isnum(r.get("mean")):
                rows.append([label, num(r.sessions), num(r.n_trades), "", "", "", "", ""])
                continue
            rows.append([label, num(r.sessions), num(r.n_trades), pct(r.target), est_r(r, "mean", "mean_lo", "mean_hi"),
                         f"{pct(r.base_target)} / {spct(r.base)}", est_r(r), pval_r(r)])
        return table(["Sessions", "Count", "Trades", "Target hit", "Mean per trade (95% range)", "Any stock, same day: hit / mean",
                      "Selection edge (95% range)", "p"], rows)

    def t_baseline(self) -> str:
        rows = []
        for g in ("R1", "R2", "R3", "R4", "ALL"):
            r = self.B(g)
            rows.append([REGIME[g], num(r.sessions), pct(r.target_12_8), est(r.mean_12_8, r.lo_12_8, r.hi_12_8), pct(r.target_15_10),
                         spct(r.mean_15_10), spct(r.fwd126, 1), spct(r.mkt_fwd126, 1)])
        return table(["Regime on the signal day", "Sessions", "+12/−8: target hit", "+12/−8: mean per trade (95% range)",
                      "+15/−10: target hit", "+15/−10: mean", "Held 126 sessions", "S&P 500 proxy, 126 sessions"], rows)

    def t_calendar(self) -> str:
        c = self.T.get("regime_calendar")
        d = c[c.year >= 2018]
        rows = [[int(r.year), num(r.R1), num(r.R2), num(r.R3), num(r.R4), num(r.sessions)] for _, r in d.iterrows()]
        tot = self.CAL()
        rows.append(["2018 onwards", num(tot.R1), num(tot.R2), num(tot.R3), num(tot.R4), num(tot.sessions)])
        return table(["Year", "R1", "R2", "R3", "R4", "Sessions"], rows)

    def t_forward(self, group: str = "PRIMARY", basis: str = ONE_POSITION) -> str:
        f = self.T.get("forward_returns")
        vq = "excess_vs_same_vol" in f.columns
        rows = []
        for k in KEYS:
            for s in (21, 63, 126):
                r = self.F(k, s, group, basis)
                row = [SHORT[k] if s == 21 else "", {21: "1 month", 63: "3 months", 126: "6 months"}[s], num(r.n), spct(r["mean"], 1),
                       pct(r.share_up, 0), spct(r.universe, 1), est(r.excess_vs_universe, r.ex_lo, r.ex_hi, 1), pval(r.ex_p)]
                if vq:
                    row.append(est(r.excess_vs_same_vol, r.vq_lo, r.vq_hi, 1))
                row += [est(r.excess_vs_index, r.ix_lo, r.ix_hi, 1), f"{spct(r.top1_mean, 0)} / {spct(r.rand_top1_mean, 0)}",
                        f"{spct(r.without_top1, 1)} / {spct(r.rand_without_top1, 1)}"]
                rows.append(row)
        head = ["Screen", "Held", "Positions", "Picks", "Share up", "Any stock, same day", "Picks minus any stock (95% range)", "p"]
        if vq:
            head.append("Picks minus stocks of the same volatility (95% range)")
        head += ["Picks minus index (95% range)", "Best 1% of the set, edge: picks / random stocks bought the same days",
                 "Other 99%, edge: picks / random stocks"]
        return table(head, rows, "ll" + "r" * (len(head) - 2))

    def t_exits(self, key: str, group: str = "PRIMARY") -> str:
        e = self.T.get("exit_study")
        d = e[(e.scenario == key) & (e.group == group)]
        rows = []
        for _, r in d.iterrows():
            rows.append([_exit_name(r.exit), num(r.n), est(r["mean"], r.mean_lo, r.mean_hi), pct(r.win, 0), pct(r.target, 0),
                         pct(r.stop, 0), dec(r.hold, 0), pct(r.mae_worse_than_20pct, 0), spct(r.control_mean),
                         est(r.excess, r.ex_lo, r.ex_hi), est(r.excess_vq, r.vq_lo, r.vq_hi)])
        return table(["Exit rule, one position per stock", "Trades", "Mean per trade (95% range)", "Winners", "Target", "Stop",
                      "Sessions held", "Trades that were ever down 20%", "Random same-day stocks, same exit",
                      "Picks minus random stocks (95% range)", "Picks minus random stocks of similar volatility (95% range)"],
                     rows)

    def t_exit_summary(self) -> str:
        """One row per exit rule, one column per screen: mean per trade of the picks / of random same-day stocks."""
        e = self.T.get("exit_study")
        d = e[e.group == "PRIMARY"]
        rows = []
        for name in list(dict.fromkeys(d.exit)):
            row = [_exit_name(name)]
            for k in KEYS:
                r = d[(d.scenario == k) & (d.exit == name)]
                row.append(f"{spct(r['mean'].iloc[0], 1)} / {spct(r.control_mean.iloc[0], 1)}" if len(r) else "")
            rows.append(row)
        return table(["Exit rule, one position per stock: mean per trade of the picks / of random stocks bought the same day"]
                     + [SHORT[k] for k in KEYS], rows)

    def t_exit_edges(self) -> str:
        """One row per exit rule, one column per screen: picks minus random stocks of similar volatility."""
        e = self.T.get("exit_study")
        d = e[e.group == "PRIMARY"]
        rows = []
        for name in list(dict.fromkeys(d.exit)):
            row = [_exit_name(name)]
            for k in KEYS:
                r = d[(d.scenario == k) & (d.exit == name)]
                row.append(est(r.excess_vq.iloc[0], r.vq_lo.iloc[0], r.vq_hi.iloc[0], 1) if len(r) else "")
            rows.append(row)
        return table(["Exit rule, one position per stock: picks minus random same-day stocks of similar volatility (95% range)"]
                     + [SHORT[k] for k in KEYS], rows)

    def t_paired(self, key: str | None = None) -> str:
        p = self.T.get("paired_arms")
        d = p if key is None else p[p.scenario == key]
        rows = []
        for _, r in d.iterrows():
            if r.kind == "entry filter":
                what = f"{cap(r.rule)}: trades it keeps versus trades it rejects (edge over the universe)"
                rows.append([SHORT[r.scenario] if key is None else "", what, pct(r.share_taken, 0),
                             f"{spct(r.a_mean_taken)} vs {spct(r.a_mean_not_taken)}", est(r["diff"], r.diff_lo, r.diff_hi),
                             pval(r.p_le0)])
            else:
                rows.append([SHORT[r.scenario] if key is None else "", cap(r.rule), pct(r.share_taken, 0),
                             f"{spct(r.alt_mean)} vs {spct(r.a_mean_taken)}", est(r["diff"], r.diff_lo, r.diff_hi), pval(r.p_le0)])
        head = ["Screen", "Rule", "Share of the trades it applies to", "Mean per trade: with the rule vs without",
                "Difference per trade (95% range)", "Share of resamples in which the rule did not help"]
        if key is not None:
            rows = [r[1:] for r in rows]
            head = head[1:]
        return table(head, rows, "l" * (2 if key is None else 1) + "rrrr")

    def t_exclusions(self, key: str | None = None, set_part: str = "alone") -> str:
        x = self.T.get("exclusions")
        d = x if key is None else x[x.scenario == key]
        d = d[_has(d.set, set_part)]
        rows = []
        for _, r in d.iterrows():
            rows.append([SHORT[r.scenario] if key is None else "", RULE_TEXT.get(r.rule, r.rule),
                         f"{pct(r.share_alone, 0)} / {pct(r.share_of_gate_passers, 0)}", num(r.removed_trades),
                         spct(r.removed_excess), spct(r.kept_excess), est(r["diff"], r.diff_lo, r.diff_hi), pval(r.p_le0)])
        alone = set_part == "alone"
        head = ["Screen", "Exclusion rule", "Share of gate passers it flags: alone / with other rules too",
                "Trades from the stock-days only this rule flags (traded on their own)" if alone else "Trades from the stock-days it flags",
                "Edge of those trades", "Edge of the kept trades", "Kept minus those trades (95% range)",
                "Share of resamples in which the rule did not help"]
        if key is not None:
            rows = [r[1:] for r in rows]
            head = head[1:]
        return table(head, rows, "l" * (2 if key is None else 1) + "rrrrrr")

    def t_score_items(self, key: str | None = None) -> str:
        x = self.T.get("scorecard_items")
        d = x if key is None else x[x.scenario == key]
        rows = []
        for _, r in d.iterrows():
            rows.append([SHORT[r.scenario] if key is None else "", ITEM_TEXT.get(r["item"], r["item"]), dec(r.max_points, 0), pct(r.share_awarded, 0),
                         spct(r.excess_with), spct(r.excess_without), est(r["diff"], r.diff_lo, r.diff_hi), pval(r.p_le0)])
        head = ["Screen", "Scorecard item", "Points", "Share of trades that get it", "Edge with the point", "Edge without",
                "Difference (95% range)", "Share of resamples in which the point did not help"]
        if key is not None:
            rows = [r[1:] for r in rows]
            head = head[1:]
        return table(head, rows, "l" * (2 if key is None else 1) + "rrrrrr")

    def t_score_slopes(self) -> str:
        b = self.T.get("scorecard_buckets")
        rows = []
        for k in KEYS:
            d = b[b.scenario == k].sort_values("score")
            if len(d) == 0:
                continue
            r0, lo_, hi_ = d.iloc[0], d.iloc[0], d.iloc[-1]
            rows.append([SHORT[k], f"{dec(lo_.score, 0)} to {dec(hi_.score, 0)}", est(r0.slope_per_point, r0.slope_lo, r0.slope_hi),
                         pval(r0.slope_p_le0), f"{spct(lo_.excess)} (n = {num(lo_.n_trades)})", f"{spct(hi_.excess)} (n = {num(hi_.n_trades)})"])
        return table(["Screen (own regime)", "Scores seen", "Change in edge per extra point (95% range)",
                      "Share of resamples with no rise", "Edge at the lowest score", "Edge at the highest score"], rows)

    def t_score_buckets(self, key: str) -> str:
        b = self.T.get("scorecard_buckets")
        d = b[b.scenario == key].sort_values("score")
        rows = [[dec(r.score, 0), pct(r.share, 0), num(r.n_trades), pct(r.target), spct(r["mean"]), spct(r.excess)] for _, r in d.iterrows()]
        return table(["Scorecard total", "Share of trades", "Trades", "Target hit", "Mean per trade", "Selection edge"], rows, "rrrrrr")

    def t_funnel(self, group: str = "PRIMARY") -> str:
        rows = []
        for k in KEYS:
            a, b = self.FU(k, "technical module", group), self.FU(k, "hard gates only", group)
            c, d = self.FU(k, "unknown = pass", group), self.FU(k, "unknown = fail", group)
            rows.append([SHORT[k], num(a.sessions), num(a.universe_names), dec(b["median"], 0), dec(a["median"], 0),
                         f"{dec(c['median'], 0)} / {dec(d['median'], 0)}", f"{pct(a.share_zero, 0)}",
                         f"{pct(c.share_zero, 0)} / {pct(d.share_zero, 0)}", f"{pct(c.share_lt3, 0)} / {pct(d.share_lt3, 0)}"])
        return table(["Screen (own regime)", "Sessions", "Stocks in the universe", "Pass the technical hard gates (median per session)",
                      "After the technical exclusions", "After the fundamental hard gates that can be rebuilt (unknown = pass / fail)",
                      "Sessions with no technical passer", "Sessions with nothing left after the fundamental gates (pass / fail)",
                      "Sessions with fewer than 3 left (pass / fail)"], rows)

    def t_tier1(self, arm: str = "A") -> str:
        t = self.T.get("tier1_trades")
        rows = []
        for k in KEYS:
            h = self.H(k)
            rows.append([SHORT[k], "technical module only", num(h.n_trades), pct(h.target), spct(h["mean"]), est(h.excess, h.ex_lo, h.ex_hi),
                         pval(h.ex_p)])
            d = t[(t.scenario == k) & (t.arm == arm)]
            for _, r in d.iterrows():
                rows.append(["", r.set, num(r.n_trades), pct(r.target), spct(r["mean"]), est_r(r), pval_r(r)])
        return table(["Screen (own regime)", "Stocks traded", "Trades", "Target hit", "Mean per trade", "Selection edge (95% range)", "p"],
                     rows, "llrrrrr")

    def t_overlay(self, key: str, t1_only: bool = False) -> str:
        f = self.T.get("fundamentals_overlay")
        d = f[f.scenario == key]
        if t1_only:
            d = d[d.rule.str.startswith("T1") | d.rule.str.startswith("(")]
        rows = [[r.rule, pct(r.evaluable, 0), pct(r.pass_rate, 0), f"{num(r.n_pass)} / {num(r.n_fail)}", spct(r.excess_pass),
                 spct(r.excess_fail), est(r["diff"], r.diff_lo, r.diff_hi), pval(r.p_le0)] for _, r in d.iterrows()]
        return table(["Fundamental rule (as modelled)", "Trades where it can be evaluated", "Pass rate", "Trades passing / failing",
                      "Edge of passers", "Edge of failers", "Pass minus fail (95% range)", "Share of resamples in which the rule did not help"],
                     rows)

    def t_topn(self, n: int = 3, pool: str = "technical passers") -> str:
        t = self.T.get("top_n")
        rows = []
        for k in KEYS:
            d = t[(t.scenario == k) & (t.group == "PRIMARY") & (t.pool == pool) & (t.top_n == n)]
            if len(d) == 0:
                continue
            rnd = d[d.ranking.str.startswith("random")].iloc[0]
            means = " / ".join(spct(d[d.ranking == rk].iloc[0]["mean"]) for rk in ("composite", "tech")) + f" / {spct(rnd['mean'])}"
            row = [SHORT[k], num(d.pool_days.iloc[0]), dec(d.pool_names_per_day.iloc[0], 0), means]
            for rk in ("composite", "tech"):
                r = d[d.ranking == rk].iloc[0]
                row += [est_r(r), f"{est_r(r, 'vs_pool', 'vs_pool_lo', 'vs_pool_hi')}; p {pval_r(r, 'vs_pool_p')}"]
            row.append(f"{spct(rnd.excess)} (± {pp(rnd.seed_sd)} between draws)")
            rows.append(row)
        return table(["Screen (own regime)", "Sessions with a passer", "Passers per such session (mean)",
                      "Mean per trade: prompt's ranking / technical score / at random",
                      f"Top {n} by the prompt's ranking weights: edge over the universe",
                      "Same picks minus the average passer of the day", f"Top {n} by technical score: edge over the universe",
                      "Same picks minus the average passer of the day",
                      f"{n} passer{'s' if n > 1 else ''} picked at random: edge over the universe"], rows)

    def t_sens(self, key: str, kinds: tuple | None = None) -> str:
        s = self.T.get("sensitivities")
        d = s[s.scenario == key]
        if kinds:
            d = d[d.kind.isin(kinds)]
        rows, last = [], None
        for _, r in d.iterrows():
            rows.append([cap(r.kind) if r.kind != last else "", cap(r.variant), num(r.n_trades),
                         pct(r.target) if isnum(r.get("target")) else "", spct(r["mean"]) if isnum(r.get("mean")) else "",
                         est_r(r), pval_r(r)])
            last = r.kind
        return table(["What is changed", "Variant", "Trades", "Target hit", "Mean per trade", "Selection edge (95% range)", "p"], rows,
                     "llrrrrr")

    def t_variants(self, key: str, arm: str = "A") -> str:
        v = self.T.get("variants")
        d = v[(v.scenario == key) & (v.arm == arm)]
        rows = [[cap(r.reading), num(r.n_signals), num(r.n_trades), pct(r.target), spct(r["mean"]), est(r.excess, r.ex_lo, r.ex_hi),
                 pval(r.ex_p)] for _, r in d.iterrows()]
        return table(["Reading of the undefined rule", "Signals", "Trades", "Target hit", "Mean per trade", "Selection edge (95% range)",
                      "p"], rows)

    def t_years(self, key: str) -> str:
        y = self.T.get("by_year")
        d = y[y.scenario == key]
        rows = [[int(r.year), num(r.n_trades), pct(r.target), pct(r.base_target), spct(r["mean"]), spct(r.base), spct(r.excess)]
                for _, r in d.iterrows() if isnum(r.get("mean"))]
        return table(["Year of the signal", "Trades", "Target hit", "Any stock, same day", "Mean per trade", "Any stock, same day (mean)",
                      "Selection edge"], rows)

    def t_episodes(self, key: str = "S00") -> str:
        e = self.T.get("by_episode")
        d = e[e.scenario == key]
        rows = []
        for _, r in d.iterrows():
            if not isnum(r.get("mean")):
                rows.append([f"{pd.Timestamp(r.start).date()} to {pd.Timestamp(r.end).date()}", num(r.regime_sessions), num(r.n_trades),
                             "", "", "", "", ""])
                continue
            rows.append([f"{pd.Timestamp(r.start).date()} to {pd.Timestamp(r.end).date()}", num(r.regime_sessions), num(r.n_trades),
                         pct(r.target, 0), pct(r.base_target, 0), spct(r["mean"], 1), spct(r.base, 1), dec(r.hold, 0)])
        return table(["Panic episode", "R1 sessions", "Trades", "Target hit", "Any stock, same day", "Mean per trade",
                      "Any stock, same day (mean)", "Sessions held (mean)"], rows)

    def t_family(self) -> str:
        f = self.T.get("family_test")
        lab = {"excess": "Selection edge per trade", "hit_edge": "Target-hit rate minus the universe's (points)",
               "stop_edge": "Stop-out rate minus the universe's (points)",
               "other_edge": "Share ended by the time limit or delisting, minus the universe's (points)"}
        rows = []
        for _, r in f.iterrows():
            fm = spct if r.measure == "excess" else pts
            # p is the share of resamples at or below zero: a test of an advantage only for the first two measures
            pv = pval(r.p_le0) if r.measure in ("excess", "hit_edge") else ""
            rows.append([lab.get(r.measure, r.measure), r.weighting, num(r.n_trades), fm(r.estimate), f"{fm(r.lo)} to {fm(r.hi)}", pv])
        return table(["Measure", "Weighting of the four screens", "Trades", "Estimate", "95% range", "p"], rows, "llrrrr")

    def t_regime_fit(self) -> str:
        f = self.T.get("regime_fit")
        rows = []
        for _, r in f.iterrows():
            share = r.measure.startswith("target-hit")
            fa = (lambda v: pct(v)) if r.measure == "target-hit rate" else (pts if share else spct)
            fd = pts if share else spct
            rows.append([SHORT[r.scenario], cap(r.measure), f"{fa(r.own)} (n = {num(r.n_own)})", f"{fa(r.elsewhere)} (n = {num(r.n_elsewhere)})",
                         f"{fd(r['diff'])} ({fd(r.diff_lo)} to {fd(r.diff_hi)})", pval(r.p_le0)])
        return table(["Screen", "Measure", "In its own regime", "On all other sessions", "Own minus other (95% range)",
                      "Share of resamples in which its own regime was not better"], rows, "llrrrr")

    def _cut_table(self, f: pd.DataFrame, share: bool = True) -> str:
        rows = []
        for i, (_, r) in enumerate(f.iterrows()):
            first = i == 0 or f.cut.iloc[i - 1] != r.cut
            row = [cap(r.cut) if first else "", cap(r.bucket)]
            if share:
                row.append(pct(r.share_of_signals, 0) if isnum(r.get("share_of_signals")) else "")
            few = isnum(r.get("eff_months")) and r.eff_months < MIN_EFF_MONTHS      # too few months for a range
            row += [num(r.n_trades), pct(r.target) if isnum(r.get("target")) else "", spct(r["mean"]) if isnum(r.get("mean")) else "",
                    (spct(r.excess) if few else est(r.excess, r.get("ex_lo"), r.get("ex_hi"))) if isnum(r.get("excess")) else "",
                    pval(r.ex_p) if isnum(r.get("ex_p")) and not few else ""]
            rows.append(row)
        head = ["Split", "Bucket"] + (["Share of signals"] if share else []) + ["Trades", "Target hit", "Mean per trade",
                                                                                "Selection edge (95% range)", "p"]
        return table(head, rows, "ll" + "r" * (len(head) - 2))

    def t_s03_kinds(self) -> str:
        return self._cut_table(self.T.get("s03_extras"))

    def t_s04_extras(self) -> str:
        return self._cut_table(self.T.get("s04_extras"), share=False)

    def t_s04_gates(self) -> str:
        g = self.T.get("s04_gates")
        names = {"fails only g_surprise": "Passes every gate except the EPS surprise above 5%",
                 "fails only g_fy1": "Passes every gate except the FY1 revision of 3% or more",
                 "fails only g_gap": "Passes every gate except the report-day gap of 3% or more",
                 "fails only g_held": "Passes every gate except \"gap held on every close since\""}
        rows = [[names.get(r.set, cap(r.set)), num(r.n_trades), pct(r.target), spct(r["mean"]), est(r.excess, r.ex_lo, r.ex_hi),
                 pval(r.ex_p), est(r.diff_kept_minus_set, r.diff_lo, r.diff_hi)] if not str(r.set).startswith("difference") else
                [cap(r.set), num(r.n_trades), "", "", est(r.excess, r.ex_lo, r.ex_hi), pval(r.ex_p), ""] for _, r in g.iterrows()]
        return table(["Stock-days traded instead of the full gate", "Trades", "Target hit", "Mean per trade", "Selection edge (95% range)",
                      "p", "Full gate minus this set (95% range)"], rows)

    def t_s00_switch(self) -> str:
        f = self.T.get("s00_extras")
        return self._cut_table(f[f.cut.str.startswith("systemic")])

    def t_s00_entry(self) -> str:
        f = self.T.get("s00_extras")
        d = f[f.cut == "stabilised entry"]
        rows = []
        for _, r in d.iterrows():
            if r.bucket.startswith("waiting minus"):
                rows.append([GROUP_LABEL.get(r.group, r.group), cap(r.bucket), num(r.n_trades), "", est(r["mean"], r.mean_lo, r.mean_hi), "",
                             "", pval(r.mean_p)])
            else:
                rows.append([GROUP_LABEL.get(r.group, r.group), cap(r.bucket), num(r.n_trades), pct(r.target), est(r["mean"], r.mean_lo, r.mean_hi),
                             f"{pct(r.base_target)} / {spct(r.base)}" if isnum(r.base_target) else spct(r.base),
                             est(r.excess, r.ex_lo, r.ex_hi), pval(r.ex_p)])
        return table(["Sessions", "How the signal is traded", "Trades", "Target hit", "Mean per trade (95% range)",
                      "Its baseline: target hit / mean", "Minus its baseline (95% range)", "p"], rows, "llrrrrrr")

    def t_s01_entry(self) -> str:
        f = self.T.get("s01_extras")
        rows = []
        for _, r in f.iterrows():
            rows.append([GROUP_LABEL.get(r.group, r.group), {"Be": "limit entry, bracket exit", "B": "limit entry and higher-low exit"}.get(r.arm, r.arm),
                         cap(r.baseline), num(r.n_trades), pct(r.target), spct(r["mean"]), spct(r.base), est(r.excess, r.ex_lo, r.ex_hi),
                         pval(r.ex_p)])
        return table(["Sessions", "Arm", "Baseline", "Trades", "Target hit", "Mean per trade", "Baseline mean",
                      "Picks minus baseline (95% range)", "p"], rows, "lllrrrrrr")

    def t_s02_baselines(self) -> str:
        f = self.T.get("s02_extras")
        rows = []
        for _, r in f.iterrows():
            rows.append([ARM_TEXT.get(("S02", r.arm), f"{r.arm}: {r.arm_label}"), cap(r.baseline), num(r.n_trades), spct(r["mean"]), spct(r.base),
                         est(r.excess, r.ex_lo, r.ex_hi), pval(r.ex_p)])
        return table(["How the pick is traded", "Baseline", "Trades", "Mean per trade", "Baseline mean", "Picks minus baseline (95% range)", "p"], rows,
                     "llrrrrr")

    def t_recent(self) -> str:
        rows = []
        for k in KEYS:
            for g, lab in (("PRIMARY_RECENT", "its own regime"), ("ALL_RECENT", "all sessions")):
                r = self.R(k, g)
                if not isnum(r.get("mean")):
                    rows.append([SHORT[k] if g == "PRIMARY_RECENT" else "", lab, num(r.sessions), num(r.n_trades), "", "", "", "", ""])
                    continue
                edge = est(r.excess, r.ex_lo, r.ex_hi) if r.eff_months >= MIN_EFF_MONTHS else \
                    f"{spct(r.excess)} (no range: {dec(r.eff_months, 0)} independent months)"
                rows.append([SHORT[k] if g == "PRIMARY_RECENT" else "", lab, num(r.sessions), num(r.n_trades), pct(r.target), spct(r["mean"]),
                             f"{pct(r.base_target)} / {spct(r.base)}", edge,
                             f"{spct(r.fwd63_mean, 1)} ({pct(r.fwd63_share_up, 0)} up) vs {spct(r.fwd63_universe, 1)}"
                             if isnum(r.get("fwd63_mean")) else ""])
        return table(["Screen", "Sessions", "Count", "Trades", "Target hit", "Mean per trade", "Any stock, same day: hit / mean",
                      "Selection edge (95% range)", "Held 3 months, no bracket: picks vs any stock"], rows, "llrrrrrrr")

    def t_price_only(self) -> str:
        if not self.T.has("headline", px=True):
            return "_Price-only run not available._"
        rows = []
        for k in KEYS:
            a, b = self.H(k), self.H(k, px=True)
            rows.append([SHORT[k], f"{num(a.n_trades)} / {num(b.n_trades)}", f"{pct(a.target)} / {pct(b.target)}",
                         f"{spct(a['mean'])} / {spct(b['mean'])}", f"{spct(a.excess)} / {spct(b.excess)}", f"{pval(a.ex_p)} / {pval(b.ex_p)}"])
        return table(["Screen (own regime)", "Trades: dividends reinvested / price only", "Target hit", "Mean per trade", "Selection edge",
                      "p"], rows)

    # ---- build ------------------------------------------------------------------------------------------
    def namespace(self) -> dict:
        ns = {k: getattr(self, k) for k in dir(self) if not k.startswith("_") and callable(getattr(self, k))}
        ns.update({"pct": pct, "spct": spct, "pts": pts, "pp": pp, "num": num, "dec": dec, "pval": pval, "rng": rng, "est": est, "esti": esti,
                   "NAMES": NAMES, "SHORT": SHORT, "KEYS": KEYS, "NEW": NEW, "BRACKETS": BRACKETS, "EXITS": EXITS,
                   "BASE_EXIT": BASE_EXIT, "MIN_EFF_MONTHS": MIN_EFF_MONTHS, "check": check, "abs": abs, "min": min, "max": max,
                   "round": round, "float": float, "int": int, "len": len, "sum": sum, "all": all, "any": any, "sorted": sorted})
        return ns

    def render(self, template: str) -> str:
        ns = {"__builtins__": {}, **self.namespace()}                   # as globals, so comprehensions see the helpers

        def sub(m: re.Match) -> str:
            expr = m.group(1).strip()
            try:
                return str(eval(expr, ns))                              # noqa: S307 - our own template
            except Exception as e:                                       # a stale placeholder must stop the build
                raise RuntimeError(f"placeholder {{{{ {expr} }}}} failed: {e!r}") from e

        return re.sub(r"\{\{(.+?)\}\}", sub, template, flags=re.S)


def main(argv: list[str]) -> None:
    px = None
    if "--px" in argv:
        i = argv.index("--px")
        px = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    res, template, out = Path(argv[0]), Path(argv[1]), Path(argv[2])
    text = re.sub(r"\n{3,}", "\n\n", Report(res, px).render(template.read_text()))   # claim guards leave empty lines
    out.write_text(text)
    print(f"wrote {out} ({len(text):,} characters)")


if __name__ == "__main__":
    main(sys.argv[1:])
