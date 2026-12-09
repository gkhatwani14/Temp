# Result tables

`tables/` holds the run with dividends reinvested (the basis of the report); `tables_price_only/` the same
analysis on price-only returns. All returns are fractions (0.012 = 1.2 %). Simulated trades (bracket arms,
exit rules, their baselines and controls) are after 10 basis points of costs per round trip; buy-and-hold
returns (`forward_returns.csv`, the `fwd*` and `mkt_fwd*` columns and the 126-session rows of
`regime_differences.csv`) are before costs.
Written by `python -m screenbt.analysis`, `python -m screenbt.exits`, `python -m screenbt.calibration` and
`python -m screenbt.prompt_facts` (see `scripts/run_all.sh`).

## Common columns

| Column | Meaning |
| :-- | :-- |
| `scenario` | S00 deep oversold (control), S01 early recovery, S02 pullback, S03 breakout, S04 earnings drift |
| `group` | sessions on which signals are taken: `PRIMARY` = the regime the prompts' table names for the screen (S04: earnings-season weeks in any regime), `SECONDARY`, `OFF`, `ELSEWHERE` = everything outside `PRIMARY`, `R1`..`R4`, `ALL`, `SEASON`, `OFFSEASON` |
| `arm` | how a signal is traded: `A` = bought at the next open, bracket only; the other arms apply the prompt's own entry or exit wording (see `arm_label`) |
| `sessions`, `like_for_like`, `n_no_outcome` | sessions in the group; `like_for_like` is `False` where an arm's early exit is set against a baseline held under the plain bracket, so that `excess` mixes the choice of stocks with the effect of the exit rule (no hit-rate comparison is then given); `n_no_outcome` counts signals without a trade (no tradable bar at the entry, or a limit or delayed entry that never filled) |
| `n_signals`, `n_trades` | stock-days that pass the screen, and the trades left after the one-position-per-stock rule |
| `n_days`, `n_stocks`, `n_months` | distinct signal days, stocks and signal months among the trades |
| `eff_months` | effective number of signal months (inverse Herfindahl index of trades per month) |
| `mean`, `median`, `win` | return per trade, and the share of trades with a positive return |
| `hold`, `profit_factor` | average holding period in sessions, and gross gains over gross losses |
| `target`, `stop`, `time`, `invalid`, `delisted` | share of trades that ended at the target, at the stop, at the 126th session, by the prompt's exit rule, or because the stock stopped trading |
| `avg_target`, `avg_stop`, `avg_other`, `breakeven` | mean return of each kind of exit, and the target rate at which the trade set would have broken even |
| `base`, `base_target`, `base_stop` | mean return, target rate and stop-out rate of the baseline: every stock of the universe bought at the same open with the same bracket |
| `excess` | selection edge: mean of (trade return − baseline of its day) |
| `hit_edge`, `stop_edge` | target rate minus the baseline's target rate, and stop-out rate minus the baseline's stop-out rate, in fractions of 1. A positive `hit_edge` with a `stop_edge` near zero means fewer trades ran out of time, not that fewer lost |
| `*_lo`, `*_hi`, `*_p` | 95 % range from the month-block bootstrap, and the share of resamples at or below zero (`mean_*`, `ex_*`, `base_*`, `hit_*`, `stop_edge_*`, `day_*` for the per-day edge, `day_mean_*` for the per-day mean, `cap_*`, `vs_mkt_*`). `calibration.csv` measures how often these ranges exclude a true zero |
| `ex_se`, `mde` | bootstrap standard error of `excess`, and the smallest true edge whose 95 % range would lie wholly above zero with 80 % probability (2.80 standard errors) |
| `diff`, `diff_lo`, `diff_hi`, `p_le0` | a difference between two groups of trades with its range and the share of resamples at or below zero; the range and p are left empty when either group has fewer than 30 trades or trades in fewer than 5 signal months |
| `day_*`, `mo_*`, `cap_*` | the same statistics with equal weight per signal day, per signal month, and per trade with at most 100 trades a month |
| `mkt_same_period`, `vs_mkt` | return of the index proxy over the holding period of each trade, and the trade minus it |
| `sel_excess`, `exit_diff` | for arms with an exit rule: edge of the same entries under the plain bracket, and the change the exit rule makes |
| `top3_month_share`, `top_year*`, `reentry5` | concentration: share of trades in the three busiest months, the busiest year, and the share of trades opened within five sessions of the same stock's previous exit |

## Tables

| File | Content |
| :-- | :-- |
| `primary_tests.csv` | the one pre-specified test per screen (arm A, own regime), with the Holm-adjusted p-values of the four new screens |
| `headline.csv` | every arm of every screen in every group of sessions |
| `trade_detail.csv` | the trades of the pre-specified test (arm A, own regime): `n_stops` and `stop_mean` (stop-outs and their mean return), `gap_share_of_stops` and `gap_stop_mean` (the stop-outs sold at an open below the stop, and their mean return), `p01` and `worst` (1st percentile and lowest trade return), `worst_year` (the year of the worst trade's signal), `share_below_m20` (share of trades that lost more than 20 %), `hold_mean`, `hold_median`, `hold_p75` (holding period in sessions) and `share_hold_le5` (share of trades that ended within five sessions) |
| `baseline_by_regime.csv` | what the universe did under each bracket and held 21 / 63 / 126 sessions, by regime, with the three counts of `regime_calendar.csv` for each window |
| `regime_differences.csv` | the universe's result in one regime minus another, with one draw of months for both (`diff_lo`, `diff_hi`, `p_le0`); each regime's value before 2023 (`*_early`) and from 2023 (`*_late`); `r2_sessions` = share of the session-to-session variance that the four regime labels explain |
| `regime_calendar.csv` | sessions per regime and year; `above_vix25` = index above its 200-day average with VIX above 25, `unassigned` = the same with a slope that is not flat (no row of the regime table covers it; counted as R3), `flat_below` = index below a flat 200-day average (R1 / R2 here, R3 under the other reading) |
| `regime_fit.csv` | each screen inside its own regime against the same screen everywhere else |
| `by_year.csv`, `by_episode.csv` | arm A by year of the signal, and (S00, S01) by panic episode |
| `recent.csv` | the latest 18 months on their own |
| `exclusions.csv` | what each exclusion rule removes, against what the screen keeps; `set` = the stock-days removed by this rule alone, or every stock-day it flags (some are removed by another rule as well); `share_of_gate_passers` = share of the stock-days that pass the hard gates which the rule flags, `share_alone` = share that only this rule removes |
| `scorecard_items.csv`, `scorecard_buckets.csv` | trades with and without each scorecard point; results by scorecard total and the slope per point |
| `paired_arms.csv` | the prompts' entry and exit rules, a looser S03 exit (any close below the pivot) and the stop taken on a closing basis, each applied to the same signals as arm A; an entry filter is the edge of the trades it keeps minus that of those it rejects; S04's entry wait (`kind` = `entry wait`) is compared as a strategy, all trades with the wait against all trades without it |
| `funnel.csv` | names per session after the technical gates, the exclusions and the modelled fundamental gates |
| `fundamentals_overlay.csv`, `tier1_trades.csv` | pass rate of each modelled fundamental rule among the trades, passers against failers, and the headline with the fundamental gates applied |
| `top_n.csv` | buying only the N best-ranked passers of each session, against random passers |
| `forward_returns.csv` | picks held 5 / 21 / 63 / 126 sessions without target or stop, on two bases (one position per stock, and the bracket trade set); `universe` = the mean forward return of every universe stock on the same days, `index` = the index proxy's; `top1_mean` / `without_top1` = the edge over the universe of the picks' best 1 % and of the other 99 %, `rand_top1_mean` / `rand_without_top1` the same for random same-day universe stocks (200 sets, range `rand_wo_lo` to `rand_wo_hi`); `excess_vs_same_vol` = against stocks of the pick's volatility quintile; group `PRIMARY_EXT` = the screen's own regime in the survivor-only years 2014-01 to 2018-02 (one position per stock; no S04) |
| `exit_study.csv` | twelve exit rules, each run with one position per stock on every signal of the screen in its own regime; `excess` is against five random same-day stocks under the same rule, `excess_vq` against five random same-day stocks from the pick's volatility quintile |
| `exit_study_fixed.csv` | the same exit rules applied to the fixed set of "as identified" trades. Positions in one stock overlap under the longer exits, which inflates them for screens that re-enter often; kept as a cross-check only |
| `sensitivities.csv` | arm A under other conventions (trade counting, regime reading, window, simulator, universe, baseline); for S01 also the weeks after a panic, split by whether the index was still below its 200-day average or back above it, and the latter by what the index did in the next 30 sessions (known only afterwards) |
| `variants.csv` | alternative readings of terms the prompts leave undefined |
| `family_test.csv` | the four new screens tested jointly: the selection edge (`excess`), and how the mix of exits differs from the baseline's: `hit_edge`, `stop_edge` and `other_edge` (= −(`hit_edge` + `stop_edge`), the change in the share of trades that ran out of time or delisted). The three shares sum to zero; they are not parts of the edge |
| `s00_extras.csv` … `s04_extras.csv`, `s04_gates.csv` | screen-specific splits |
| `calibration.csv` | error rate of the bootstrap ranges: in how many of the null histories (trade sets whose signal months were centred to a true mean of zero) the 95 % range excludes zero (`range_excludes_zero`, 0.05 if the ranges were right), lies wholly above zero (`range_above_zero`, 0.025 if right), or p falls below 0.05, 0.02 or 0.01 (`p_below_005`, `p_below_002`, `p_below_001`); `p_for_5pct` = the p below which a true zero is called significant in 5 % of the null histories |
| `prompt_facts.csv` | counts quoted in the report's lists of problems in the prompt text: how often a rule applies, how often the regime label changes, how far a stop or a breakout level sits from the close, and for S04 how often the reported quarter's statement is not yet usable on the signal day; `n` is the number of stock-days or sessions behind each value |
