# Methodology

How the back-test in this folder was built, what it can and cannot say, and every choice that goes beyond
the text of the prompts. The results are in [REPORT.md](REPORT.md); every number there is read from the
tables in `results/tables/` when the report is built.

## 1. What is tested

Each prompt asks a language model to screen stocks through shared fundamental hard gates, a
scenario-specific technical or event module (hard gates, exclusions, a 0–6 scorecard), to rank the
survivors and to write a report on the first one with an entry, a profit target, a stop and a six-month
horizon. The back-test codes the part of this that is a rule:

| Part of the prompt | Tested | How |
| :-- | :-- | :-- |
| Universe (market cap, liquidity, share type) | yes | point in time, US listings only |
| Step 0 regime table | yes | S&P 500 proxy, VIX, slope of the 200-day average |
| Technical / event module: hard gates, exclusions, scorecard | yes | daily bars, section 5 |
| Entry wording and invalidation exit of the Investment Summary | yes | as separate "arms", section 6 |
| Target, stop, horizon | yes | bracket order simulation, section 6 |
| Fundamental hard gates: free cash flow, Altman Z, leverage and coverage, EPS growth, PEG, EV/EBITDA against own history | partly | rebuilt from statements and consensus snapshots, as an overlay, section 7 |
| Scored fundamentals and the ranking weights | partly | the components that exist in the data, section 7 |
| Analyst price-target upside, average broker recommendation, industry rank | no | no historical data |
| Existential-news exclusion, low-quality-beat exclusion, company guidance, 13F and insider items, per-analyst estimate revisions | no | no historical data; the three scorecard items concerned score 0 for every stock |
| The model's own judgement: the DCF, the choice of the first-ranked name, the "Soft Pass" fallback | no | not a rule |
| London listings | no | no data |

So the test answers "would the stocks that pass the mechanical screen have reached the target before the
stop, and did they do better than other stocks bought on the same day?". It does not test what a language
model does with the prompt on a given day.

## 2. Data

| Data | Source | Coverage |
| :-- | :-- | :-- |
| Daily prices, unadjusted, with split and dividend tables | DoltHub `post-no-preference/stocks` | 2011-01-03 to 2026-12-04; collected live since 2018-02-26, so names delisted after that date are kept |
| Second price source for cross-checking | Hugging Face `AYUSHKHAIRE/all-stock-market-data-daily-updates` (Yahoo-derived, CC0) | split-adjusted, names still listed only |
| Zacks Rank and style scores, weekly | DoltHub `post-no-preference/earnings` | from 2017-10 |
| Consensus EPS and sales estimates, weekly | same | from 2017-10 |
| Reported EPS against consensus, per quarter | same | from 2016 |
| Earnings calendar with time of day | same | from 2020-01 |
| Income statement, balance sheet, cash flow | same | annual from fiscal 2012, quarterly from mid-2016, keyed by fiscal period end |
| VIX | CBOE | daily |
| S&P 500 index level | FRED | used only to patch the SPY close on sessions where its bar is missing or is a vendor intraday snapshot |
| 3-month Treasury yield | DoltHub `post-no-preference/rates` | for the Sharpe-ratio item |
| Security type | DoltHub `post-no-preference/stocks`, symbol table (an archive of the Nasdaq Trader symbol directory with the date each symbol was last seen) | all symbols in the archive; a ticker missing from it is typed from its symbol pattern |

`scripts/01_download.sh` to `scripts/04_download_crosscheck.py` fetch everything; `scripts/run_all.sh` runs the
whole chain. The current Nasdaq Trader listing files and the Fama-French factor file that `01_download.sh` also
fetches are not read by any step.
Nothing is committed from the downloads.

### 2.1 Price panel (`screenbt/data/master.py`)

The primary source is unadjusted and keyed by ticker, the cross-check source is adjusted and keyed by
today's company. The two are reconciled security by security:

* a ticker that was used by two companies is cut into two securities (22,029 primary tickers give 20,925
  securities; 10,349 pass a minimum-liquidity floor, of which 7,073 are treated as equity: 6,674 common shares
  or ADRs and 399 securities of unknown type whose ticker now belongs to another company);
* a split is accepted when the unadjusted price confirms it; the vendor's split table is incomplete before
  2014-03 and contains wrongly dated rows, so splits are also detected from the price itself and checked
  against the second source (3,298 splits on listed names, 1,753 on delisted names, 178 vendor records
  rejected);
* 11 sessions on which the vendor stored an intraday snapshot instead of the close are repaired and never
  used as a signal day;
* on liquid bars the two sources differ by more than 1 % on about 0.1 % of closes.

All indicators and all simulated trades use prices adjusted for splits and with cash distributions
reinvested (total return). Special and liquidating distributions enter only where the vendor's dividend table
records them. At least one is missing: a large cash distribution in January 2026 appears as a fall of about
84 % in one stock, which one S03 trade (the worst trade of all five screens) and the baseline trades open in
that stock on that day carry; it moves no reported average by as much as 0.01 point. Charting packages usually show split-adjusted prices without dividends, so a
moving average or RSI here can differ slightly from the one on a chart; `results/tables_price_only/` repeats
the whole analysis on price-only data.

### 2.2 Fundamentals (`screenbt/fundamentals.py`)

The statement tables carry the fiscal period end but no filing date. A statement becomes usable 45 days
after a quarter end, 75 days after the quarter that closes a fiscal year, 90 days after a fiscal-year end,
and never before the earnings date of that period where the calendar has one. Weekly rank and estimate
snapshots become usable on the first session after their date and are dropped after 21 days without a
newer one.

Three properties of the vendor data needed explicit handling:

* **Share basis.** Reported share counts and per-share figures are a mixture of "as reported" and
  "restated for later splits". The basis of each row is recovered from the continuity of the share count.
  The price factor of the panel also contains spin-off adjustments, which change the price but not the
  share count; the two are separated so that market capitalisation before a spin-off uses the price that
  was paid. A computed market cap above 20,000 times the daily traded value is treated as unknown.
* **Financial companies.** The vendor fills current-asset lines for banks and insurers, so they cannot be
  recognised from the layout of the balance sheet. A company is flagged as financial from its balance
  sheet: fixed assets below 10 % of assets, and either investments above half of the assets or sales below
  35 % of assets with liabilities above 75 %. The flag is a heuristic. It also catches some property
  trusts, and a few operating companies with unusual balance sheets (payroll processors, for example).
  Flagged companies are exempt from the Altman test, as the prompts say; no substitute solvency score
  is computed for them.
* **Cash flow.** Quarterly cash-flow rows mix year-to-date and single-quarter figures, so free cash flow
  comes from annual rows only.

## 3. Universe

Point in time on every session (`screenbt/universe.py`): common shares and ADRs with a real bar that day,
at least 280 sessions of history, average traded value over the previous 90 sessions above $10 million and
a market capitalisation above $1 billion. The "strict" universe requires a known market cap; the "lenient"
one (a sensitivity) also admits names whose share count is unknown. Between about 1,400 and 2,200 names
qualify per session in the main window (median about 1,950).

The main window runs from 2018-03-01 to 2026-05-05, which leaves 148 sessions of data after the last signal:
room for the longest entry wait (up to 21 sessions) and a full six-month (126-session) trade. S04 starts on 2020-02-01 because the earnings calendar does. Before 2018-02-26 the
price source holds only names that were still alive around 2020, so the earlier years (2014 to 2018) are
shown as a survivor-only sensitivity (the "extended window" rows of the sensitivity tables, and the
`PRIMARY_EXT` rows of `forward_returns.csv` for the held picks) and are not part of any headline number. A residual survivorship
effect remains in the first year and a half of the main window (names that delisted soon after the vendor
started collecting are under-represented); the row "signals from 2019-10 only" in the sensitivity tables
repeats every headline without that period.

## 4. Market regime

From the Step 0 table of prompts S01 to S04 (`screenbt/market.py`), using SPY as the index proxy, the
close of the VIX and the 200-day average of the index:

* index at or below its 200-day average: R1 if the VIX is above 25, otherwise R2;
* index above its 200-day average: R3 if the VIX is 18 or higher or the 200-day average is flat (it has
  changed by less than 2 % over 60 sessions), otherwise R4.

Two points of the table are not settled by its text:

* "index above its 200-day average with the VIX above 25" fits no row unless the 200-day average is flat (89 of
  the 126 such sessions in the main window; the other 37 are R3 under the flat-slope clause). All 126 are put in
  R3; for S02 and S04, the screens whose own regime includes R3, the sensitivity tables show the result without
  the 89 and without all 126.
* the R3 row can also be read as "a flat 200-day average means R3 wherever the index is". That reading is
  available as a sensitivity (`regime: a flat 200-day slope overrides R1 / R2`).

Each screen is judged in the regime the table names as primary for it: R1 for S00 and S01, R3 and R4 for
S02, R4 for S03. S04 is "any regime, earnings season only"; the season is taken as calendar days 8 to 49
after the end of a calendar quarter. The S00 prompt itself contains no regime table; R1 is what the newer
prompts assign to it, and its results on all sessions are always shown next to the R1 results.

## 5. The technical and event modules

Each module is in `screenbt/scenarios/`; the header of each file lists its rules. A signal is a stock-day
that passes the hard gates and no exclusion, evaluated on the close.

The readings used for terms that the prompts leave undefined or incomplete, and the definitions the prompts
give that the code follows as written:

| Screen | Term | Reading used | Alternatives reported |
| :-- | :-- | :-- | :-- |
| S00 | price stabilisation | as defined in the prompt: no new 20-session closing low on any of the last 5 sessions | |
| S00 | falling-knife floor (wait for the reading to base above 15) | only an RSI below 15 on the signal day is excluded; no waiting period | |
| S00 | wait for stabilisation before entry | first session within 20 sessions of the signal on which the test holds; no entry otherwise | |
| S00 | bullish divergence | inside the last 20 sessions the lowest close comes after the lowest RSI, at a lower close and a higher RSI | |
| S00 | capitulation volume | as defined in the prompt: the heaviest down day of the last 20 sessions traded at least twice its 90-day average, lies at least 5 sessions back, and down-day volume has shrunk since | |
| S01 | confirmed higher low | a low that is below the two lows on each side, later than the 30-session low, above it, and not yet undercut | |
| S01 | pullback entry | day-limit order at the higher of the 20-day average and the higher low, on the session after each passing day | |
| S02 | "the pullback" | the sessions since the 52-week high | the current run of closes below the 50-day average; the sessions since the highest high of the last 50 |
| S02 | support | the 100-day average (the "prior breakout level" alternative is not coded) | |
| S02 | turn signal | as defined in the prompt: RSI above its value three sessions earlier, or a close in the upper third of the day's range with above-average volume; "above-average volume" read as above the 90-day average | |
| S02 | relative strength | (close / close 126 sessions earlier) divided by the same ratio for the index, above 1 | |
| S03 | base | starts at a high above the highs of the 40 sessions before it and ends with the first close above the highest high since; at least 40 sessions long, at most 35 % deep | close above the high of the prior 40 sessions; 52-week-high breakouts only |
| S03 | which breakout counts when several fall inside the 10-session window | the earliest | |
| S03 | pivot of a new 52-week-high breakout | the prior 52-week intraday high | |
| S03 | late-stage base | fourth or later base breakout since the stock's low last fell more than 35 % below its running peak, each counted base having begun after the previous counted breakout (a proxy); computed as a label, not applied as an exclusion | |
| S04 | guidance raised | the prompt's own fallback for every stock: on the signal day, the latest FY1 consensus snapshot dated on or after the reaction day and already visible is at least 3 % above the last snapshot before the announcement (a stock that fails on the first post-report snapshot can pass on a later one within the 10-session window) | the same test using the latest snapshot visible by the ninth session after the reaction day, treated as known from the reaction day (an upper bound that borrows up to nine sessions of hindsight) |
| S04 | reaction day | the report day for a report before the open, the next session for a report after the close; for a report without a time of day (about a fifth of the calendar) the busier of the two sessions by volume, usable only from the close of the second; an announcement dated on a non-trading day reacts on the next session | |
| S04 | consolidation before entry | not before the second session after the reaction day | |

Items that cannot be computed are left out of the gates (news, low-quality beat) or score 0 for every
stock (13F and insider buying, "three or more analysts raised estimates"). The maximum reachable
scorecard total is therefore 5 for S00, S01 and S04.

## 6. Trades

`screenbt/sim.py`. The same conventions apply to every screen and to the baseline:

* the signal is read on the close of day t and the stock is bought at the open of day t+1;
* target and stop are fixed at entry: +12 % and −8 %, or +15 % and −10 % for S03;
* on every session from the entry session on, in this order: from the second session, an open at or below
  the stop sells at the open and an open at or above the target sells at the open; then, on the entry session
  too, a low at or below the stop sells at the stop, also when the high of the same bar reaches the target,
  and a high at or above the target sells at the target; a trade still open at the close of its 126th session
  (the entry session counts as the first) is sold at that close;
* a stock that stops trading while held is sold at its last close;
* 10 basis points are deducted from every round trip.

The stop is therefore not a floor under the loss: a stock that opens below its stop from the second session
on is sold at that open. `trade_detail.csv` gives, for the pre-specified test of each screen, the share of
stop-outs that happened this way and their mean return, the 1st percentile and the worst trade (with its year), and the mean,
median and upper quartile of the holding period.

One position per stock: a new signal in a stock is ignored while its previous trade is open; the as-written
arms of S03 and S04 also take at most one trade per breakout or per earnings event. The sensitivity tables
also show every signal counted, a five-session pause after a stop, and, for S00, S01 and S03, one trade per
stock per regime episode (a new episode starts after more than five sessions outside the regime).

Each screen is shown in several arms:

* **A, as identified**: every signal is bought at the next open and held with the bracket only. This is the
  arm of the pre-specified test.
* **The prompt's entry wording**: the stabilisation wait (S00), the limit entry (S01), the turn-signal day
  (S02), the 5 % buy zone (S03), the two-session consolidation (S04).
* **The prompt's invalidation exit**: a close below the higher low (S01), below the 200-day or the named
  100-day average (S02), below the pivot on above-average volume (S03), below the report-day low or the
  pre-report close (S04), sold at the next open.
* **Both together.**
* **Closing-basis stop** (`paired_arms.csv`): the stop is triggered only by a close at or below it and sold at
  the next open; the target is still taken intraday or on an opening gap. The prompts do not say whether the
  stop is intraday or on the close.
* S03 also has **Bnv** (buy-zone entry, exit on any close below the pivot) and **A12** (next open with the
  +12 % / −8 % bracket, which the prompt allows when the pivot is within 8 % of the entry).

`paired_arms.csv` sets each of the prompts' own rules against arm A on the same signals: an exit rule as the
mean difference of the two returns of each trade, an entry filter (S02's turn-signal day, S03's buy zone) as
the edge of the trades it keeps minus the edge of those it rejects. S04's entry wait does not drop a signal, it
buys later, so it is compared as a strategy: the mean of all trades with the wait minus the mean of all trades
without it.

**Other exit rules** (`screenbt/exits.py`). Twelve exit rules are compared for each screen in its own regime:
five fixed brackets from +12 % / −8 % to +30 % / −20 %, two brackets scaled to the stock's own 14-day average
true range (stop at 2 or 3 times, target at 1.5 times the stop, the stop kept between 4 % and 30 %), the stop
without a target, the target without a stop, and plain holds of 21, 63 and 126 sessions. Each rule is run as its
own strategy with one position per stock, so a longer exit takes fewer trades. Two control sets are run under
the same rule: five stocks drawn at random from the universe at the same open, and five drawn from the fifth
of the universe that the pick's 60-session volatility falls in that day. A first version applied every exit to
the fixed trade set of arm A; under a long exit that holds several positions in one stock at once (a stock
stopped out is often bought again days later) and roughly doubled the apparent gain of long exits for the
oversold screen. It is kept as `exit_study_fixed.csv`; the report quotes it only to show the size of this
distortion, never as a result.

## 7. Fundamental overlay

The fundamental hard gates are rebuilt where the data allows and applied on top of the technical module,
once counting an unknown value as a pass and once as a fail:

| Gate | Proxy |
| :-- | :-- |
| Positive free cash flow | operating cash flow minus capital expenditure of the latest fiscal year |
| Altman Z above 3 | the standard five-ratio score with the market value of equity on the day; financial companies exempt |
| Leverage and coverage | net debt to EBITDA and interest coverage from the latest statements |
| 3-year EPS growth above 10 % a year | compound growth of annual EPS over three fiscal years |
| Forward PEG cap | price over FY1 consensus EPS, divided by the growth from FY1 to FY2 in percent |
| EV/EBITDA against its own history | percentile of today's multiple among the month-end multiples of the past five years (at least three years of history), and its ratio to the three-year mean |
| FY1 growth above 10 % (S03) | FY1 consensus EPS against the latest reported annual EPS |

These are approximations of what a data terminal would show. The gates on analyst-target upside and broker
recommendation cannot be rebuilt and would remove further names, so the funnel widths in the report are
upper bounds, with one exception: S03's cap at the 90th percentile of the stock's own EV/EBITDA range admits a
higher multiple when FY1 EBITDA growth exceeds 25 %, and with no EBITDA consensus in the data that exception is
not applied.

Two further gaps concern S04. Its EV/EBITDA cap (75th percentile) is meant to use the post-report trailing
EBITDA; with the fixed statement lags of section 2.2, the reported quarter's statement is not yet usable on the
signal day for 77 % of S04's technical passers (median: 41 days after the quarter end), so their multiple uses
the previous quarter's EBITDA (`prompt_facts.csv`). And its tier-2 list replaces the recent-beat item with
free-cash-flow growth in the reported quarter, which is not modelled; appendix C of the report shows the beat
item for S04 with that label.

**Ranking.** Each prompt ranks its passers with a weighted composite and writes its report on the first name.
The composite is rebuilt from the components that exist in the data: the technical scorecard, five quality
items, the EV/EBITDA percentile against the stock's own history, Zacks Rank with the 13-week estimate revision,
days to the next earnings date, 6- and 12-month momentum where the prompt uses it, and for S04 the size and age
of the surprise. Every component is ranked from 0 to 100 among the passers of the day (a missing value counts
as 50) and the prompt's weights are rescaled to leave out the analyst-target component (10 to 20 % of the
weight), which has no history. The first, the first three and the first five names by this composite are
compared with the same number of passers drawn at random (20 random rankings). This approximates the ranking
rule; it does not reproduce what a language model would rank first.

## 8. Baseline and statistics

**Baseline.** For every session, the same bracket is simulated for every stock of the strict universe
bought at the next open. The *selection edge* of a trade is its return minus the mean return of that
day's universe trades. It answers "did the screen pick better stocks than a random liquid large-cap bought
on the same day?", which is not the same question as "did the picks go up?". Both are reported. Arms with
their own entry or exit rule get a baseline with the same rule where one can be built: the limit order of
S01 is placed in every stock above its 20-day average, and the moving-average exit of S02 is applied to
every stock in an uptrend.

**Uncertainty.** Signals cluster in time and holding periods overlap, so trades are not independent. All
ranges come from a circular block bootstrap that resamples whole calendar months of signals in blocks of
six months (4,000 draws). The 95 % range is the 2.5th to 97.5th percentile; p is the share of draws at or
below zero, one-sided.

**How far the ranges can be trusted.** A double bootstrap (`screenbt/calibration.py`, `calibration.csv`)
measures how often this test calls a true zero significant. The signal months of a trade set are centred
so that their true mean is zero, 4,000 null histories are drawn from them with the same block scheme, and
the report's test, with 2,000 bootstrap draws instead of 4,000, is applied to each. The report's conclusions
are one-sided ("the range lies above zero", nominally 2.5 % under a true zero). For the selection edge in the
screen's own regime the range lay wholly above zero in 2.3 % and 2.6 % of the null histories for S03 and S04,
4.3 % for S02, and 8.9 % and 10.6 % for the two panic screens (S01, S00). For the mean per trade of the panic
screens, whose trades sit in 6 to 10 effective months, it did so in 16 % (S01) and 30 % (S00).
`p_for_5pct` is the p below which a true zero is called significant in 5 % of the null histories: about 0.01
for the selection edge of S00 and S01, 0.03 to 0.06 for S02 to S04. The report therefore requires a p below
about 0.01 for a selection result of the panic screens, confirms nothing from their average-trade ranges
alone, and treats a range that only just clears zero as unproven.

**Differences between regimes.** `regime_differences.csv` compares the universe's result in two regimes
with one bootstrap: the same draw of months is applied to both, so that a month that holds sessions of
both regimes moves both means at once. Each session counts once. The table also gives each regime's value
before 2023 and from 2023 on, and the share of the session-to-session variance of the universe result that
the four regime labels explain.

**Pre-specified tests.** One test per new screen, fixed before the results were seen: arm A, in the
screen's own regime, mean selection edge above zero. The four p-values are adjusted with Holm's method.
S00 is the control and is not part of the family. Everything else in the report (the other arms, the
hit-rate comparisons, every split by rule, year or regime) is exploratory, and with roughly fifteen looks
per screen some nominally small p-values are expected by chance.

**Smallest detectable edge.** For each test the report gives the true edge whose 95 % range would lie wholly
above zero with 80 % probability (2.80 bootstrap standard errors). An edge below that size cannot be confirmed
or ruled out by this sample.

**Small groups.** A difference between two groups of trades (passers against failers of a rule, one bucket
against another) gets a range and a p only when each group has at least 30 trades spread over at least 5
signal months; otherwise the difference is shown without them. The report's tables also leave out the range and p of
any result that rests on fewer than 5 effective months.

**Best 1 %.** A few very large winners lift any set of stocks. The forward-return table therefore sets the
best 1 % of the picks, and the other 99 %, against the same statistic for random universe stocks bought on the
same days (200 random sets, drawn from `universe_fwd.npz`, which `screenbt/run.py` writes with every universe
stock's forward return for each session).

**Weightings.** The headline counts every trade equally, so a week in which hundreds of stocks qualify
weighs hundreds of times more than a week with one signal. The report also gives equal weight per signal
day, per signal month, and per trade with at most 100 trades a month.

**Break-even rate.** The target rate at which a set of trades breaks even depends on what the trades that
hit neither level returned, so it is computed from the realised averages of each trade set instead of the
nominal 8 ÷ 20.

## 9. Verification

* 70 unit tests (`tests/`) cover the indicators, the simulator conventions, look-ahead for S00 to S03 (a
  signal on day t does not change when later data changes), the S00 to S03 modules on constructed cases, the
  statistics (including the small-group rule), the trade-counting rules, the exit-rule study, the best-1 %
  comparison, the counting of regime runs, and the report's number formats, its rule for hiding ranges that
  rest on too few months and its build checks. The S04 module and the timing of its earnings events have no
  unit test.
* Each scenario module, the simulator, the regime table, the baseline and the statistics were re-derived
  from the prompt text and the raw data by independent reviewers who did not see the engine's code path
  for that piece. Their findings were fixed before the final run. No finding changed the direction of a
  headline result.
* The logic of each prompt was audited separately from the back-test; the audit findings quoted in the
  report were checked against the prompt text by a second reviewer. The counts that the report quotes
  for them (how often a rule binds, how far a stop sits from the entry) are written to `prompt_facts.csv`
  by `screenbt/prompt_facts.py`, so that they are re-computed with every run.
* The report is generated from the result tables (`screenbt/report.py`): every number in it is read from
  a table, and each sentence that states a direction or a comparison carries a check that stops the build
  if the tables no longer support it.

## 10. Limits that cannot be fixed with this data

* The picks of the language model are not reproduced: it buys one stock, the test buys every passer.
  The "top N" tables rank the passers with the parts of the prompts' ranking that exist in the data.
* Analyst targets, broker recommendations, per-analyst estimate revisions, news, guidance and ownership
  filings are missing, and with them two hard gates, two exclusions and three scorecard items (13F
  accumulation in S00, insider or 13F buying in S01, three or more analysts raising estimates in S04).
* Statements have no filing dates; the fixed lags are conservative on average but not exact.
* The financial-company flag and the fundamental proxies are approximations.
* US listings only. Eight years and two months of signals for S00 to S03 and six years for S04; panic
  regimes cover a handful of episodes, so the screens that live in R1 rest on few independent observations.
* Daily bars: when target and stop fall inside one bar, the stop is assumed to come first (a sensitivity
  reverses this). No slippage beyond the 10 basis points, no position limits, no taxes.
* The past eight years contain one long bull market, one crash and one bear market. Nothing here says the
  next eight will resemble them.
