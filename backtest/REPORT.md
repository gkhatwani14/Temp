# Do the four new screening prompts work? A back-test of S01–S04 against the oversold prompt

*Every number in this report is read from the tables in [`results/tables`](results/tables) when the report is built
(`python -m screenbt.report`). How the back-test works is described in [`METHODOLOGY.md`](METHODOLOGY.md).*

## 1. The short answer

You asked whether the four newer prompts would work in their own market scenarios the way the oversold prompt does.

**Judged the way you judge the oversold prompt (do the picks go up?), three of the four made money on average in their
own regime and the fourth broke even, but in the form tested (the table below) only S02's average trade has a range
above zero, and its lower end is close enough to zero that this is suggestive rather than proof.
Judged more strictly (are the picks better than any other liquid stock bought on the same day?), none of the five
screens, the oversold prompt included, shows an advantage the data can confirm.** The estimated advantage is positive
for all five, between +0.1% and +0.3% per trade, which is too small to tell apart from zero with eight years of
data. And traded with their brackets, none of the five did better than simply holding the S&P 500 over the same days
(only S04 with its fundamental gates kept was ahead, and its average trade also had a range above zero, on 96 to
124 trades, an exploratory result; section 9.7).
S01's +2.05% per trade, the largest figure in the table, rests on a few panic bursts: counted once per signal month it is
+0.79%.

What was tested is the rule-based part of each prompt: the universe filter, the technical or earnings module (hard
gates, exclusions, scorecard), the fundamental hard gates that can be rebuilt from history, and the bracket exit. It was
run on about 1,900 liquid US stocks a day from March 2018 to May 2026, each prompt in the market regime its own
regime table assigns it to. The language model's own judgment, analyst price targets, broker ratings and London-listed stocks
could not be tested.

**The table below buys every stock that passed a prompt's technical module on the day** (a median of
36 a session for S01, 8 for S02, 68 for S03 and 3 for S04), before the fundamental gates and the
ranking. The prompts themselves keep only the stocks that pass every hard gate, rank them, and write their full
report, with entry, target and stop, on the first. Rebuilt as far as the data allow (without the analyst targets),
that one stock did worse than the table for S01 and S02. On the sessions on which anything passed every rebuilt gate
(78% of S01's sessions, 35% of S02's), it lost 0.42% and 0.64% per trade and trailed
any stock bought the same day by 1.38 points (range −2.90 to +0.95) and 1.95 points
(range −3.15 to −0.83). For S04 it did better (+2.19% per trade, 1.46 points ahead of any
stock, range −0.27 to +3.32, on 81 trades); for S03 it broke even (−0.03% per
trade), as the table does; for the oversold prompt it made +2.21% per trade, 0.98 points ahead of any stock (not
confirmed). On the other sessions the prompts report on the closest miss instead (a "Soft Pass"), which could not be
tested. These checks are exploratory and rest on 81 to 218 trades (section 6.3).

*How to read the numbers.* A figure in brackets is a 95% range. If it includes zero, the data cannot tell a gain
from a loss, and the report calls the result "not confirmed"; a range that only just clears zero is also treated as
unproven. The table's "picks minus any stock" column is the one test per prompt that was fixed in advance; its other
columns, its verdicts and everything else in the report are "exploratory": a lead to test forward rather than a
result, because among dozens of comparisons some look convincing by chance. Averages are per trade unless they say
otherwise: the same amount in every trade, so sessions on which many stocks passed carry more money. "Per session"
figures (each signal day counted once) put the same amount into each session instead, split over the stocks bought
that day, and "per signal month" figures the same amount into each month with a signal, split over that month's
trades. "Points" are percentage points. The "technical module" is the
price-and-volume screen inside each prompt; "off-regime" means that the prompt's own regime table does not assign it
to that market state.

| Prompt | Tested in | Picks: share reaching the target first / mean return per trade (95% range) | Any liquid stock bought the same day: share reaching the target first / mean return | Picks minus any stock: mean return per trade (95% range) | Picks minus the S&P 500 over the same days (95% range) | Verdict |
| :-- | :-- | --: | --: | --: | --: | :-- |
| **S01 Early-Stage Recovery** | panic sessions (R1), 5,225 trades | 49.9% / +2.05% (−1.16% to +5.28%) | 48.0% / +1.76% | +0.29% (−0.69% to +1.08%) | −0.79% (−2.41% to +0.39%) | Rose with the rebound from panic, as the oversold picks do, but its average trade cannot be told from zero. No selection advantage shown. Weaker in the quiet downtrend. In the weeks after a panic, when its list is longest, the picks lost 2.84% per trade once the index was back above its 200-day average, and trailed any stock; the prompt's own table calls those days off-regime but still lets it run. |
| **S02 Pullback in an Uptrend** | uptrend sessions (R3, R4), 3,865 trades | 47.5% / +1.58% (+0.32% to +2.82%) | 45.2% / +1.25% | +0.33% (−0.15% to +0.88%) | −0.18% (−1.02% to +0.70%) | The steadiest of the five: the only one whose average trade has a range above zero, earned mostly in the nervous uptrend (R3: +2.24% per trade; calm uptrend, R4: +0.39%, not distinguishable from zero). Any stock bought on the same days made nearly as much. Stocks that were themselves in an uptrend (above their 200-day average, 50-day above the 200-day) made +1.52%, about as much as the picks: no advantage of the pullback pattern over a plain trend filter was shown. |
| **S03 Momentum Breakout** | calm-uptrend sessions (R4), 9,932 trades | 37.1% / −0.09% (−2.05% to +1.47%) | 35.6% / −0.41% | +0.32% (−0.10% to +0.73%) | −0.94% (−1.79% to −0.03%) | Broke even with its +15% / −10% bracket. The calm uptrend it is assigned to is, with the quiet downtrend, the weakest regime for bracket trades. Held for six months, the picks beat the average stock (exploratory) but trailed the S&P 500 by 2.2 points (range −5.1 to +1.5). |
| **S04 Earnings-Surprise Drift** | earnings-season weeks, any regime, 1,730 trades | 46.4% / +1.26% (−0.38% to +2.83%) | 43.8% / +0.98% | +0.28% (−0.24% to +0.75%) | −0.27% (−1.17% to +0.68%) | Made money on average, but its range includes zero, and it lost money in the two downtrend regimes (mostly in 2022). Advantage over any stock not confirmed. Held for six months, the picks beat the average stock (exploratory) and were 1.7 points ahead of the S&P 500 (range −2.0 to +5.4). |
| *S00 Deep-Oversold (your trusted prompt, as control)* | panic sessions (R1), 16,973 trades | 43.3% / +0.39% (−2.11% to +4.58%) | 42.3% / +0.29% | +0.10% (−0.22% to +0.70%) | −0.50% (−1.30% to +0.78%) | Made money in 8 of 9 panic episodes, which matches your experience; so did the average stock bought on those days. The exception was the largest: in the 2020 crash it kept buying as the market kept falling, placing 44% of all its panic trades and losing 3.3% per trade. |

"Target reached first" is the share of trades that hit the profit target (+12%, for S03 +15%) before the stop (−8%,
for S03 −10%). Compare each row with the "any liquid stock" column beside it, not with the other rows: most rows
differ in bracket or regime. That holds even for S00 and S01, which share the panic regime and the bracket. S01's
higher figures come from the days it traded, not from better picks: S00 placed 7,388 of its trades in the
February to June 2020 crash, S01 only 393. Counted once per session the two are level (48% and
47% of trades reached the target; +1.66% and +1.47% per session), and outside that episode the oversold picks reached
the target more often (56% against 49%). The S&P 500 column compares each trade with the index
(SPY, dividends included) from the same open to the same close. In these years the S&P 500, which weights large
companies more, beat the average liquid stock, so beating "any liquid stock" is not the same as beating an index fund.

**Prompt by prompt** (details in section 9.7). "Use" means: expect what the regime gives any liquid stock, as with
the oversold prompt, and not more.

* **S01:** only at small size, as a second way to buy the panic the oversold prompt buys, preferably on panic
  sessions; no trades once the index is back above its 200-day average. In the quiet downtrend its result depends on
  how the trades are weighted: +1.36% per trade, carried by the busiest sessions, but −0.10% per session and
  +1.48% per signal month, none of them confirmed. Leaving that regime out is a precaution, not a measured
  difference.
* **S02:** yes, traded simply (next open, +12% / −8%, without its extra entry and exit rules or its fundamental hard
  gates, the form tested). It has the most support of the four and earned mostly in nervous uptrends (R3); in calm
  uptrends (R4) expect little: +0.39% (−0.70% to +1.46%) per trade, about what any stock made there.
* **S03:** not yet, in either its written or its simple form; it needs a new exit and a forward test.
* **S04:** only at small size, as a forward test, with its fundamental gates kept, preferably in uptrend regimes and
  without the gap-floor exit.
* **For all four:** buy every passer, or a random choice among them, not the stock the prompt ranks first. One
  technical passer chosen at random each session made about +1.0% per trade in S02 and S04 (section 6.3), less than
  the per-trade averages in the table, which count busy sessions more; with S04's fundamental gates kept, as
  recommended, one full passer chosen at random made +2.3% per trade, but on only about 97 trades
  (section 9.7). Per session, none of the four new prompts' technical modules has an average trade with a range
  above zero, S02's included (+0.95%, range −0.02% to +1.97%).

![Share of trades that reached the target before the stop, picks against all stocks bought the same day](results/figures/fig1_hit_rates.png)

### Six things the back-test shows

1. **In this sample, the day a stock was bought mattered far more than which stock was bought, but the regime label
   captures only a small part of that.** A randomly chosen liquid stock bought with the +12% / −8% bracket reached its
   target in 48% of trades when bought in a panic session (R1), 46% in a nervous uptrend (R3), and only
   40% and 39% in a quiet downtrend (R2) and a calm uptrend (R4). That spread of about 9 points is
   several times the 1 to 3 points by which any screen's picks beat the stocks around them, but it is
   uncertain: only the gap between the nervous and the calm uptrend (+6.9 points, range +0.5 to
   +13.2) has a range above zero, and it shrank from about 12 points in 2018 to 2022 to about
   3 from 2023 on. Within every regime there were good and bad days to buy: the label explains only
   about 4% of the session-to-session variation in the target rate of any stock (section 3). In practice the regime
   step is worth keeping as a filter that keeps a screen out of conditions where it did badly, above all S01 in the
   uptrend regimes (section 9.1), not as a timing tool.
2. **Selection adds a small amount that the data cannot confirm.** Pooled over the four new prompts, the picks beat
   any stock bought the same day by +0.30% (−0.06% to +0.64%) per trade and reached their
   target 2.1 points more often (+0.3 to +3.6). Measured against stocks of similar volatility instead,
   the four edges average +0.31% (+0.30% against any stock), so the lead does not come from simply moving more.
   The higher target rate has a range above zero, but it was not the test fixed in advance: treat it as a lead to
   check in live use, not as proof. **Traded with the bracket, none of the four beat simply holding the S&P 500 over
   the same days:** the index made 0.18 (S02), 0.27 (S04), 0.79 (S01) and 0.94 (S03) points more per
   trade. Only S03's shortfall has a range that excludes zero, and only just (−1.79 to −0.03).
3. **The oversold prompt is no different.** Its picks made money in most panic episodes, as you observed, and so did
   the stocks it did not pick: the picks' advantage is +0.10% (−0.22% to +0.70%) per trade. What you have seen working
   in panics is mostly "buy liquid stocks in a panic". But the oversold prompt has no regime table, and its
   RSI-below-30 gate is not confined to selloffs: it finds more names on a panic day (a median of
   54, against 16 to 30 in the other regimes), but panic days are rare, so 72% of its signals
   came on other days. On those days its picks did about what any stock did, and in the calm uptrend (R4) they lost
   0.69% per trade and trailed any stock (exploratory). If you run it every day, the change the data suggest
   is to give it the regime step and to skip calm uptrends (sections 5 and 9.6).
4. **Two of the prompts' own exit rules lowered the results; most other rules made no measurable difference.** On
   the same entries, S02's exit on a close below the moving average lowered the average trade by 0.59 percentage
   points and S04's exit on a close below the gap floor by 0.37. Both are exploratory comparisons whose ranges only
   just exclude or reach zero. No scorecard has been shown to rank the picks: in none of the five did a higher score
   go with a measurably better result (section 6).
5. **The complete prompts are far narrower than their technical modules.** Once the fundamental hard gates that can
   be rebuilt are added, nothing is left on 65% of sessions for S02 and 69% for S04, and on 11% to 25% for
   the others. When nothing passes, the prompts tell the model to list the three closest misses as a watchlist and
   still write its full report, with entry, target and stop, on the closest one (a "Soft Pass"). For S02 and S04
   that fallback is therefore the normal output, not the exception (section 6).
6. **Held for six months without a bracket, the breakout and earnings-drift picks beat the average liquid stock**, by
   +1.8% (+0.6% to +3.3%) and +2.1% (+0.6% to +3.6%) (exploratory). The lead is spread across the picks,
   not carried by a few big winners: random stocks bought on the same days had best 1% about as large as the picks'
   best 1%, and without each set's best 1% the picks were still 1.8 and 2.1 points ahead of the random stocks
   treated the same way. Against the S&P 500 over the same six months, however, the breakout picks were
   2.2 points behind (range −5.1 to +1.5) and the earnings-drift picks 1.7 points ahead (range
   −2.0 to +5.4), neither confirmed. Holding also meant deep drawdowns: 43% of the breakout positions were
   down 20% or more at some point. In the earlier years 2014 to February 2018 (only stocks still listed later) the
   breakout picks' six-month lead was smaller, +0.5% (−0.9% to +2.0%). A bracket cuts the drift short, through its stop as
   well as its target (section 6.6). The early-recovery picks lagged when held: 2.6 points behind any stock
   (range −6.7 to +0.3) and 3.7 points behind the index (range −7.1 to −1.2).

![Mean return per trade with its 95% range](results/figures/fig2_mean_per_trade.png)

![Selection edge of each screen over all stocks bought the same day](results/figures/fig3_selection_edge.png)

### What I would change first

1. **Make the regime step complete and binding.** Give the regime table a row for every market state: it has none
   for an index above its 200-day average with the VIX above 25, and it does not say what a flat average means when
   the index is below it (together 13% of the sessions tested). Say how many closes a new reading must
   last. Where the results support it, make "off-regime" mean "no trade" instead of "run the screen anyway and note
   the mismatch": for S01 in the uptrend regimes, where its picks lost money and trailed any stock (section 9.1).
2. **Decide whether the hard gates are gates, and drop the report on a "Soft Pass".** With the hard gates that can be
   rebuilt, nothing passes on most sessions for S02 and S04. The prompts already call an empty table information and
   keep the closest misses as a watchlist, but they still have the model write a full report, with entry, target and
   stop, on a stock that failed a hard gate; they should stop at the watchlist. Where the stocks that passed every
   gate did better (S04, on few trades; perhaps S03), keep the gates. Where they did worse (S02, by a margin outside
   the noise) or no better (S01), turn the growth and valuation gates into scored items instead (sections 6.4 and
   9.1). Keeping the distress gates (free cash flow, leverage) was not tested as a set, and in S02 even the leverage
   gate's passers did no better than any stock: trade S02 in the form tested, without the fundamental gates.
3. **Trade the simple version.** Buy at the next open with the fixed bracket. Drop S02's moving-average exit and
   S04's gap-floor exit, and do not wait for S01's limit fill or S02's turn signal (sections 6.1 and 9.2 to 9.5).
4. **Do not let the ranking choose the stock.** Neither the scorecards nor the prompts' weighted ranking, as far as
   it could be rebuilt, picked better stocks. The first-ranked passer was never measurably better than one chosen at
   random, and in S01, S02 and S04 it trailed the day's average passer (by 0.82, 0.85 and 0.52 points; S02's
   range lies clearly below zero, S01's only just, S04's includes zero). The results in this report are those of
   buying every passer; if you buy fewer, choose them at random. A ranking built on an upward FY1 revision and a
   positive three-year price return would need its own test first (sections 6.3 and 6.5).
5. **Do not trade S03 yet, in either its written or its simple form, and test a longer hold for S03 and S04 at small
   size first.** With its bracket in the calm uptrend S03 broke even and trailed the S&P 500. Both screens' picks
   kept drifting ahead of the average stock for six months, which the bracket cuts short, but held they did not
   clearly beat the S&P 500 (S03 2.2 points behind, S04 1.7 ahead), and for S03 the drift was weaker in the
   earlier years. This needs a forward test before it is relied on (sections 6.2 and 6.6).
6. **Give the model the candidate list, and keep a log.** The technical modules need daily prices for about 2,000
   stocks, which the prompts assign to no source and a chat model cannot process. Compute the pass list with a
   script and record every live pick against an equal-weighted basket bought the same day (section 9.1).

### How far these conclusions reach

* The back-test checks the mechanical rules, not the language model. A model running these prompts also reads
  analyst targets, broker ratings and news, applies judgment, and writes its report on the one stock it ranks first.
  The part of that ranking that could be rebuilt did not pick better stocks than the day's average passer (section
  6.3); whether the analyst targets, the news and the model's own judgment add or subtract value, this test cannot
  see. The results in this report are those of buying every passer, not of the one stock the prompt reports on.
* "Not confirmed" is not "disproved". For S02 to S04 the data would only have detected, four times in five, an
  advantage of about 0.6 to 0.8 percentage points per trade or more; for the early-recovery screen about
  1.3 points, and in truth more, because its ranges are too narrow (section 2). An advantage the size the screens
  show, about 0.3 points, could be real and would usually go unseen here.
* Panic sessions are rare (230 of the 2,052 sessions tested). Merged when no more than 20 sessions apart, they form
  9 episodes, which belong to about six separate market events (late 2018, 2020, 2022, March 2023, spring 2025 and
  spring 2026). Everything said about S00 and S01 rests on that handful of events.

## 2. How to read the results

**A trade.** A stock that passes a screen at the close is bought at the next session's open. Everything the screen
reads is taken as it was known at that close: the universe of that day (market cap and 90-day traded value), financial
statements only 45 to 90 days after the period end, weekly estimate and rank snapshots from the session after their
date, and an earnings reaction from the release time (METHODOLOGY, sections 2.2 to 5). The stock is sold when it first
touches the profit target or the stop named in the prompt (+12% / −8%; S03: +15% / −10%), or at the close of the 126th
session if neither is reached. If one day's range contains both levels, the stop is assumed to have come first. Costs
of 0.10% per round trip are deducted. A stock is not bought again while it is still held. Dividends are included.

A stop is not a guaranteed −8% (S03: −10%). From the second session on, a stock that opens below its stop is sold at that open.
In the screens' own regimes 15% to 21% of the stop-outs happened this way, losing 9.6% (S04) to
12.3% (S03) on average, and up to 0.4% of a screen's trades lost more than a fifth, the worst about half their value,
in a single gap (one larger loss is a data error, section 7). All averages in this report include these losses; size
positions with them in mind.

**Two yardsticks.** The first is the one you use: did the picks reach their target more often than their stop, and
did the average trade make money? The second removes the market's contribution: every liquid stock in the universe is
bought at the same open with the same bracket, and the pick's return minus the average of those trades is its
*selection edge*. A screen can look excellent on the first yardstick simply because it is switched on when most
stocks rise, so both are shown throughout.

**The 95% range and p.** Signals cluster: one bad month produces hundreds of losing trades that are really one event.
The ranges come from resampling whole six-month blocks of signal months 4,000 times, which respects that clustering. A
range that includes zero means the data cannot tell a gain from a loss; p is the share of resamples in which the picks
did no better than what they are compared with. Where a result rests on fewer than five independent months, no range
or p is shown.

How often do these ranges raise a false alarm? The analysis was rerun many times on made-up histories, built from
each screen's own months but shifted so that the true advantage is zero. For S02 to S04 the range of the selection
edge wrongly lay above zero in 2% to 4% of runs, close to the 2.5% it should be, so their ranges can be
read at face value. For the two panic screens, whose signals come in a few bursts, it wrongly lay above zero in
9% (S01) and 11% (S00) of runs, and the range of their average trade in 16% to 30%. So for S00
and S01 the ranges are too narrow: a result needs a p below about 0.01 to keep false alarms near 5%, and their
average-trade ranges cannot confirm a gain on their own. For every screen, a result that only just clears zero is
treated as unproven.

**Planned test and exploration.** One test per prompt was fixed in advance: the picks of the technical module,
bought at the next open with the bracket, in the prompt's own regime, against the same-day universe. Those five rows
are the table in section 1. For the four new prompts the selection edge has a one-sided p of 0.24 (S01), 0.098
(S02), 0.070 (S03) and 0.15 (S04); adjusted for testing four prompts (Holm's method) they are 0.28 to 0.30, so
none of the four planned tests is passed. Everything else in this report (other entries and exits, single rules, scorecards, other
regimes, holding periods) is exploration: useful for deciding what to change, but with dozens of comparisons some
will look significant by chance.

**The regimes.** The prompts' Step 0 sorts each day into one of four regimes by the S&P 500's position against its
200-day average and the level of the VIX:

| Regime | Definition used | Prompts assigned to it |
| :-- | :-- | :-- |
| R1 panic | index below its 200-day average, VIX above 25 | S00 oversold, S01 early recovery (primary) |
| R2 quiet downtrend | index below its 200-day average, VIX 25 or lower | S01 early recovery (secondary) |
| R3 nervous or flat uptrend | index above its 200-day average and either VIX 18 or higher or the 200-day average flat | S02 pullback (primary) |
| R4 calm uptrend | index above its 200-day average, VIX below 18, 200-day average not flat | S02 pullback, S03 breakout (primary) |
| any regime | earnings-season weeks | S04 earnings drift |

The S00 prompt itself contains no regime table; it is tested in R1 because the newer prompts' table assigns it
there, and its result on all sessions is shown beside it in section 5.

## 3. What the regime did to any stock

The table shows what happened to *every* liquid stock in the universe, bought at the next open on every session of
each regime, with no screening at all.

| Regime on the signal day | Sessions | +12/−8: target hit | +12/−8: mean per trade (95% range) | +15/−10: target hit | +15/−10: mean | Held 126 sessions | S&P 500 proxy, 126 sessions |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| R1: index below its 200-day average, VIX above 25 | 230 | 47.7% | +1.62% (+0.15% to +4.31%) | 47.8% | +2.40% | +12.7% | +11.8% |
| R2: index below its 200-day average, VIX 25 or lower | 205 | 39.5% | +0.10% (−2.13% to +2.76%) | 37.9% | +0.29% | +6.7% | +8.7% |
| R3: index above its 200-day average, VIX 18 or higher or a flat 200-day average | 821 | 45.7% | +1.44% (+0.43% to +2.34%) | 44.7% | +2.15% | +7.8% | +8.8% |
| R4: index above its 200-day average, VIX below 18, 200-day average not flat | 796 | 38.9% | −0.08% (−1.34% to +0.92%) | 36.6% | −0.14% | +1.4% | +5.0% |
| All sessions | 2,052 | 42.7% | +0.73% (−0.04% to +1.47%) | 41.2% | +1.10% | +5.8% | +7.7% |

![Target-hit rate of all liquid stocks by the regime of the day they were bought](results/figures/fig4_regime_baseline.png)

Three things follow.

* **In this sample, buying in a panic worked for the average stock.** In R1 a random liquid stock reached +12% before
  −8% in 47.7% of trades and made +1.62% per trade (range +0.15% to +4.31%); held six months it gained +12.7% on
  average. That range only just clears zero and rests on about six market events; in simulations a range of this kind
  lay wrongly above zero in 11% of cases. This is the background against which the oversold and early-recovery
  prompts operate, and it explains most of what they deliver.
* **The calm uptrend (R4) and the quiet downtrend (R2) were the hardest regimes for a bracket trade.** A random stock
  reached +15% before −10% in only 36.6% of trades in R4 and 37.9% in R2; R4 was slightly lower, but the two
  cannot be told apart (table below). Held six months, a stock bought in R4 gained only +1.4%. The breakout prompt is
  assigned to exactly this regime. In this window calm stretches were several times followed by a sell-off (late 2018, early 2020, early
  2022); from 2023 on, trades opened in calm sessions did better (appendix B).
* **R3 was kinder than R4.** The pullback prompt, which runs in both, earned +2.24% per trade in R3 and
  +0.39% in R4, and any stock bought on its days +1.85% and +0.19%.

**How certain are these differences?** Each pair of regimes was compared with the same resampling of whole months
that is used everywhere else in this report:

| Regimes compared | Target reached first, any stock | Difference in points (95% range) | March 2018 to 2022 | 2023 to May 2026 |
| :-- | --: | --: | --: | --: |
| R1 minus R4 | 47.7% vs 38.9% | +8.8 (−0.3 to +22.5) | 46% vs 34% | 60% vs 42% |
| R3 minus R4 | 45.7% vs 38.9% | +6.9 (+0.5 to +13.2) | 46% vs 34% | 45% vs 42% |
| R1 minus R2 | 47.7% vs 39.5% | +8.1 (−3.8 to +19.9) | 46% vs 37% | 60% vs 48% |
| R1 minus R3 | 47.7% vs 45.7% | +1.9 (−5.9 to +14.3) | 46% vs 46% | 60% vs 45% |
| R2 minus R4 | 39.5% vs 38.9% | +0.7 (−10.2 to +13.6) | 37% vs 34% | 48% vs 42% |
| R2 minus R3 | 39.5% vs 45.7% | −6.2 (−17.9 to +6.9) | 37% vs 46% | 48% vs 45% |

Only the gap between the nervous and the calm uptrend has a range above zero, and most of it comes from the years
before 2023. Panic sessions did best, but they fall in so few months that their lead over the other regimes cannot
be told apart from zero. The regime label also explains only about 4% of the session-to-session variation in
the target rate of any stock: within every regime there were good and bad days to buy.

Panic sessions are rare and bunched, which limits how much can be learned about the two panic prompts:

![Sessions per year in each regime](results/figures/fig8_regime_calendar.png)

| Year | R1 | R2 | R3 | R4 | Sessions |
| :-- | --: | --: | --: | --: | --: |
| 2018 | 10 | 41 | 40 | 160 | 251 |
| 2019 | 1 | 30 | 161 | 60 | 252 |
| 2020 | 62 | 0 | 158 | 33 | 253 |
| 2021 | 0 | 0 | 145 | 107 | 252 |
| 2022 | 128 | 85 | 35 | 3 | 251 |
| 2023 | 3 | 23 | 123 | 101 | 250 |
| 2024 | 0 | 0 | 52 | 200 | 252 |
| 2025 | 18 | 24 | 82 | 126 | 250 |
| 2026 | 9 | 4 | 41 | 31 | 85 |
| 2018 onwards | 231 | 207 | 837 | 821 | 2,096 |

The table counts calendar years from January 2018 up to the last signal day (5 May 2026, so 2026 is partial) and
includes four sessions that the test leaves out because the data hold an intraday snapshot instead of the close;
hence 2,096 sessions rather than 2,052. The test window runs from 1 March 2018 to 5 May 2026 (2,052 sessions); the
last signal day leaves room inside the data for a six-month trade and for the entries that wait several days.

**A gap in the regime table.** The table has no row for "index above its 200-day average with VIX above 25 and the
average not flat": R3 as written stops at VIX 25. That state occurred on 89 of the sessions tested and
is counted as R3 here. Leaving those sessions out changes S02's edge from +0.33% to +0.21% and S04's from
+0.28% to +0.20%. The rule that R3 "takes precedence" over R4 for a flat slope also leaves
open what happens when the index is *below* a flat average. That is not a corner case: it was true on 169 of the
435 sessions below the average. This report keeps such days in R1 or R2. Together the two gaps cover 258 of the 2,052 sessions
(13%), on which two careful readers of the table can disagree. The table's "flat" (a change of less than
2% over 60 sessions) also covers an index rising at up to about 8.7% a year, so a calm, steadily rising market can
be read as R3 rather than R4. Read the other way (a flat average always
means R3), 23% of the oversold prompt's panic signals would move to the pullback prompt's regime: R1 would keep
27,232 of its 35,492 signals and lose 18% of its trades (appendix A).

## 4. The four new prompts, one by one

Each subsection shows the pre-planned test first (bought at the next open, bracket only, own regime) and then the
entry and exit the prompt actually prescribes. Only that first row's comparison with any stock bought the same day is
the planned test; its average trade, the other rows, the other regimes and everything under "Which rules earn their
place" are exploration. The last two columns of each table
compare the picks with other stocks traded the same way on the same days. Under "Problems in the prompt text" are
the defects found by reading each prompt against the data; each was checked by a second review that tried to refute
it, and the ones that did not survive are left out. A dagger (†) marks rows where the picks use the prompt's exit rule and
the comparison stocks the plain bracket, so the difference mixes stock selection with the effect of the exit;
section 6.1 separates the two.

### 4.1 S01 Early-Stage Recovery

**What the rules select.** A stock whose 14-day RSI was below 30 at some point in the last 30 sessions, has since
recovered to between 40 and 55, and has closed back above its 20-day average. Dropped: stocks that have already run
(more than 10% above the 20-day average or 20% above the 30-session low), stocks that made a new 20-session closing
low in the last five sessions, and stocks whose RSI low was below 15 fewer than ten sessions ago.

**In panic sessions (R1), its own regime**

| How the pick is traded | Signals | Trades | Target first | Stop first | Sold by the prompt's exit rule | Sessions held (mean) | Mean per trade (95% range) | Compared with | Picks minus that (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | :-- | --: |
| Simple version: bought at the next open, +12% / −8% bracket | 18,426 | 5,225 | 49.9% | 48.3% |  | 21 | +2.05% (−1.16% to +5.28%) | any stock bought at the same open, same bracket | +0.29% (−0.69% to +1.08%) |
| Next open, with the prompt's exit on a close below the higher low | 18,426 | 5,311 | 48.1% | 39.6% | 10.8% | 20 | +1.97% (−1.11% to +5.16%) | any stock, plain bracket † | +0.22% (−0.67% to +0.96%) |
| The prompt's limit entry (at the 20-day average or the higher low), bracket only | 18,426 | 3,614 | 50.7% | 47.6% |  | 20 | +2.23% (−0.92% to +5.43%) | the same limit order in every stock above its 20-day average | +0.66% (−0.21% to +1.54%) |
| As written: limit entry and higher-low exit | 18,426 | 3,726 | 45.6% | 33.1% | 20.1% | 17 | +1.97% (−0.83% to +4.96%) | the same limit order and exit in every stock above its 20-day average | +0.59% (−0.28% to +1.53%) |

* Bought at the next open, 49.9% of trades reached +12% before −8% and the average trade made +2.05%. The
  range around that average (−1.16% to +5.28%) includes zero because the 23 signal months behave like
  about 10 independent ones and three of them hold 46% of the trades.
* Any liquid stock bought at the same opens: 48.0% and +1.76%. The picks' advantage is
  +0.29% (−0.69% to +1.08%): not distinguishable from zero, and an advantage of up to about one percentage point is not
  ruled out either.
* The screen fires later in a panic than the oversold screen does, because few stocks are back above their 20-day
  average while the market is still falling. Per trade, any stock bought on S01's signal days made +1.76%, against
  +0.29% on S00's. That gap is the February to June 2020 episode, in which S00 placed 7,388 trades and S01
  393. Counting each signal day once, any stock made +1.34% on S01's days and +1.49% on S00's: the later
  timing did not find better days.
* **The limit entry the prompt prescribes** (buy on a pullback to the 20-day average or the higher low) would also
  have filled for 51% of the simple version's trades. Those are the weaker half: bought at the open instead, they
  made +1.18%, while the ones that never came back to the limit made +2.96%. On the trades that do fill, the
  better price is worth +0.79% each. Against a placebo that places the same order in every stock above its 20-day
  average, the filled picks are ahead by +0.66% (−0.21% to +1.54%), which is not confirmed.
* **The exit on a close below the higher low** triggers in 11% of trades and changes the average by
  −0.10% (−0.22% to +0.04%): no measurable effect.

**In other regimes**

| Sessions | Count | Trades | Target hit | Mean per trade (95% range) | Any stock, same day: hit / mean | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| Its own regime (R1 panic) | 230 | 5,225 | 49.9% | +2.05% (−1.16% to +5.28%) | 48.0% / +1.76% | +0.29% (−0.69% to +1.08%) | 0.24 |
| Secondary regime (R2) | 205 | 6,745 | 46.0% | +1.36% (−1.23% to +4.77%) | 45.0% / +1.17% | +0.19% (−0.39% to +0.84%) | 0.25 |
| Regimes the table calls off-regime | 1,617 | 19,713 | 38.8% | −0.19% (−1.43% to +0.98%) | 40.0% / +0.20% | −0.39% (−0.68% to −0.06%) | 0.99 |
| R3 | 821 | 12,066 | 40.7% | +0.24% (−1.28% to +1.70%) | 41.0% / +0.43% | −0.20% (−0.57% to +0.19%) | 0.83 |
| R4 | 796 | 12,001 | 37.0% | −0.61% (−1.96% to +0.57%) | 38.7% / −0.11% | −0.50% (−0.87% to −0.16%) | > 0.99 |
| All sessions | 2,052 | 26,401 | 42.9% | +0.63% (−0.49% to +1.71%) | 43.2% / +0.82% | −0.19% (−0.50% to +0.14%) | 0.88 |

* In the quiet downtrend (R2, its secondary regime) the picture is the same at a lower level: +1.36% per trade,
  advantage +0.19% (−0.39% to +0.84%). Per session it was −0.10% (range −2.03% to +2.45%): the per-trade gain
  rests on the busiest sessions (R2 sessions had a median of 73 passers, the busiest tenth 330 or more). Counted
  once per signal month it was +1.48%, ahead of the panic sessions' +0.79%: how the two regimes compare depends on
  the weighting.
* In the uptrend regimes, which the regime table marks as off-regime for this prompt (it still runs there; see
  problem 1), the picks lost 0.19% per trade
  and did worse than any stock (−0.39%, range −0.68% to −0.06%). The regime table is right to mark uptrends as
  off-regime; the prompt should stop there, not just note the mismatch.
* The prompt expects its list to fill in the weeks after a broad selloff. On sessions within 30 sessions after the
  last panic session, but no longer in panic, the picks made +0.12% per trade with a 40.2% target rate
  (8,290 trades). That average mixes two situations. While the index was still below its 200-day
  average (R2, the prompt's secondary regime) the picks made +1.56% (−1.73% to +4.96%) per trade
  (5,575 trades). Once it was back above, where the prompt's own table already calls the screen
  off-regime, they lost 2.84% per trade (2,715 trades; range −5.45% to −0.59%, which rests on a few
  events), but any stock bought on those days lost 1.79% too. Most of that loss came in rallies after which
  the index fell back below its average within weeks: there the picks lost 5.47% per trade, against
  −0.20% where the index stayed above (which kind of rally it was is known only afterwards). What held in
  both is that the picks trailed any stock: by 1.05 points over all those sessions (range 0.44 to
  1.59), and by 1.20 and 0.90 points in the two kinds of rally, which rest on too few
  independent months for a range. The screen did not find the stocks that led the rebound. Per session the picks
  were slightly down in both situations (−0.86%, range −3.22% to +2.00%, while the index was still below its
  average; −0.91%, range −2.97% to +0.64%, once it was back above), neither distinguishable from zero: the
  per-trade gain while it was still below came from the busiest sessions.

**Which rules earn their place** (exploratory)

| Exclusion rule | Share of gate passers it flags: alone / with other rules too | Trades from the stock-days only this rule flags (traded on their own) | Edge of those trades | Edge of the kept trades | Kept minus those trades (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| Chase guard: more than 10% above the 20-day average or 20% above the 30-session low | 50% / 53% | 6,278 | −1.00% | +0.29% | +1.30% (−0.10% to +2.36%) | 0.037 |
| Relapse guard: a 20-session closing low made within the past five sessions | 5% / 7% | 1,309 | +0.45% | +0.29% | −0.16% (−1.19% to +0.34%) | 0.71 |
| Carry-over: RSI low below 15 fewer than 10 sessions ago | 0% / 0% | 3 | −8.39% | +0.29% | +8.68% | n/a |

| Scorecard item | Points | Share of trades that get it | Edge with the point | Edge without | Difference (95% range) | Share of resamples in which the point did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| Higher low confirmed | 2 | 50% | +0.30% | +0.29% | +0.01% (−0.56% to +0.64%) | 0.47 |
| 20-day average rising | 1 | 13% | −0.57% | +0.42% | −0.99% (−2.07% to −0.19%) | 0.99 |
| Up-day volume above down-day volume | 1 | 56% | +0.35% | +0.22% | +0.14% (−0.60% to +0.75%) | 0.38 |
| MACD crossed up in the last 10 sessions | 1 | 81% | +0.51% | −0.61% | +1.11% (−0.23% to +3.10%) | 0.040 |

* The chase guard removes about half of the candidates, and the trades it removes did worse than the ones it keeps
  (−1.00% against +0.29% relative to any stock; difference +1.30% (−0.10% to +2.36%)). It may be
  useful, but that is not confirmed. The relapse guard made no difference. The carry-over rule flagged
  0.1% of the candidates, nearly all of them removed by another rule as well; the stock-days only it removes gave
  3 trades in eight years, too few to judge.
* The scorecard's heaviest item, the confirmed higher low (2 points), made no difference
  (+0.01%, range −0.56% to +0.64%). A rising 20-day average went with *worse* results
  (−0.99%, range −2.07% to −0.19%). Each extra scorecard point changed the advantage by
  +0.07% (−0.20% to +0.33%).
* Held for six months without the bracket, the picks trailed any stock bought the same day by
  2.6 points (range −6.7 to +0.3) and the index by 3.7 points (range −7.1 to −1.2). If this screen is used at all, it is
  as a short bracket trade, not as a way to find six-month holdings.
* A median of 36 stocks pass the technical module on a panic session; 3 remain after the fundamental hard gates
  that can be rebuilt, and nothing remains on 22% to 27% of sessions.

**Problems in the prompt text**

1. **The regime check does not stop anything.** The prompt tells the model to run the screen in any regime and
   only to mention a mismatch. In the uptrend regimes, where it is off-regime, the picks lost
   0.19% per trade and did worse than any stock bought on the same days (see above).
2. **The regime is read from a single close, and the setup appears after the panic label has gone.** No rule
   says how long a reading must hold. The label changed 206 times in 2,052 sessions, and
   16 of the 27 panic stretches lasted one or two sessions. The recovery pattern takes one to three weeks to
   form, so the list is longest when the label already says something else: a median of
   84 technical passers a session in the 30 sessions after a panic session, against 36 on panic
   sessions. What those later signals earned depended on whether the index was back above its 200-day average.
3. **The hard gates often leave nothing, and the fallback reports anyway.** With the fundamental gates that
   could be rebuilt, nothing passes on 22% to 27% of panic sessions, before the analyst-target, broker
   and news gates. The prompt then asks for a full report, with entry, target and stop, on the "closest match", a
   stock that failed a hard gate, and does not define "closest". The names that passed every rebuilt gate did no
   better than any stock bought on the same days (−0.38%, range −1.80% to +1.27%).
4. **Entry and exit cannot be executed as written.** The entry waits for a pullback to the 20-day average or the
   higher low with no order type, validity or fallback; the exit on a close below the higher low has no level
   when no higher low has formed. Read as a one-day limit order the entry filled on 51% of trades and missed the
   stronger half (see above).
5. **The scorecard's heaviest item is not fully defined, and another points the wrong way.** "Higher low confirmed"
   (2 of 6 points) is defined only as the most recent pullback low lying above the capitulation low, without saying
   how either low is found; as read here (a swing low above the 30-session low) it made no difference. The point for a rising 20-day average
   went with worse results (−0.99%, range −2.07% to −0.19%); the MACD point leaned the other way
   (+1.11%, range −0.23% to +3.10%).
6. **Inputs that are missing or do not fit.** The prompt's list of data providers assigns no source to the daily
   price history the technical gate needs. Financial companies, 21% of the technical passers on panic sessions, face
   free-cash-flow and EV/EBITDA gates that do not suit them, and, except for the leverage and EV/EBITDA gates, the
   prompt does not say whether a gate that cannot be evaluated passes or fails. The
   analyst-target gate relies on targets that the prompt itself calls inflated after a fall; with no history of
   targets, that risk could not be measured.

**Verdict.** In panic sessions the early-recovery picks rose about as often as any stock bought on those days. Per
trade they reached the target more often than the oversold picks (50% against 43%), but that is the 2020 episode, in
which S00 placed 7,388 trades and S01 393. Counted per signal day the two were level (47% and 48%), and outside
that episode the oversold picks reached the target more often (56% against 49% per trade). The data do
not show that it selects better stocks. In the weeks after a panic it made money per trade only while the index was
still below its 200-day average, and then only on the strength of its busiest sessions; once the index was back
above it, the picks trailed any stock bought on the same days. At small size it is usable as a second way to buy
panic sessions; it is not validated as a recovery screen.

### 4.2 S02 Pullback in an Uptrend

**What the rules select.** A stock in an uptrend (close above its 200-day average, 50-day average above the
200-day) whose RSI has cooled to between 35 and 50 and which closed 3% to 10% below its 50-day average. Dropped: stocks
with a heavy-volume down day "inside the pullback", stocks that closed below the 200-day average in the last ten
sessions, and stocks more than 20% below their 52-week high.

**In uptrend sessions (R3 and R4), its own regime**

| How the pick is traded | Signals | Trades | Target first | Stop first | Sold by the prompt's exit rule | Sessions held (mean) | Mean per trade (95% range) | Compared with | Picks minus that (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | :-- | --: |
| Simple version: bought at the next open, +12% / −8% bracket | 17,325 | 3,865 | 47.5% | 50.6% |  | 26 | +1.58% (+0.32% to +2.82%) | any stock bought at the same open, same bracket | +0.33% (−0.15% to +0.88%) |
| The prompt's entry (only on a turn-signal day), bracket only | 6,689 | 2,145 | 44.5% | 53.4% |  | 27 | +1.01% (−0.02% to +2.01%) | any stock bought at the same open, same bracket | −0.14% (−0.76% to +0.61%) |
| Next open, with the prompt's exit on a close below the 200-day or 100-day average | 17,325 | 4,726 | 30.2% | 15.5% | 54.2% | 13 | +0.89% (+0.02% to +1.80%) | every uptrend stock, same exit rule | −0.02% (−0.35% to +0.34%) |
| As written: turn-signal entry and moving-average exit | 6,689 | 2,543 | 27.8% | 16.0% | 56.0% | 14 | +0.50% (−0.19% to +1.23%) | every uptrend stock, same exit rule | −0.26% (−0.59% to +0.13%) |

* Bought at the next open, 47.5% of trades reached +12% before −8% and the average trade made
  +1.58% (+0.32% to +2.82%). This is the only one of the five screens whose range for the average trade lies
  above zero, and its trades are spread over 86 months, so no single episode dominates. The lower end is close to
  zero. In simulations a range of this kind lay wrongly above zero in 4% of cases rather than 2.5%, so the range
  is somewhat too narrow; but a p as small as this one (0.00975, just under 0.01) came up in only 2% of
  them, so the result survives that correction, if only just. It also needs the same amount in every trade, so that
  busy sessions carry more money: per session the average trade is +0.95% (−0.02% to +1.97%). And the test
  fixed in advance is this row's comparison with any stock, not its average trade. Treat it as suggestive rather
  than proof.
* Any liquid stock bought at the same opens: 45.2% and +1.25%, with a range that reaches down to about
  zero (+0.05% to +2.29%). The picks' advantage is
  +0.33% (−0.15% to +0.88%); they reached the target +2.3 points more often (+0.1 to +4.7).
* **Against other stocks in an uptrend the advantage disappears.** Buying every stock that is above its 200-day
  average with the 50-day above the 200-day, on the same days, made +1.52% per trade; the picks are ahead
  of that by +0.06% (−0.39% to +0.55%). Whatever lead the picks have over any stock, other
  uptrend stocks bought on the same days had too. The pullback pattern itself adds nothing that can be measured.
* **The prompt's exit rule ends most trades early and lowered the result.** Selling on a close below the 200-day
  average (or the 100-day average when that was the named support) ends 54% of trades, and the average trade lasts
  13 sessions instead of 26. The share that reaches the target falls from 47% to 30%, and on the same entries the average trade
  is 0.59 percentage points lower (range 0.06 to 1.06, which only just excludes zero). For a stock 3% to 10%
  below its 50-day average the support level is usually close by, or already above the price, so the rule is
  triggered by ordinary noise.
* **The turn-signal entry does not help.** Trades taken on a turn-signal day did no better than the rest
  (−0.42%, range −1.21% to +0.38%), and waiting for the signal discards 61% of the signals.
* Traded exactly as written (turn-signal entry, moving-average exit) the average trade made +0.50% (−0.19% to +1.23%),
  about a third of the simple version.

**In other regimes**

| Sessions | Count | Trades | Target hit | Mean per trade (95% range) | Any stock, same day: hit / mean | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| Its own regime (R3 + R4 uptrend) | 1,617 | 3,865 | 47.5% | +1.58% (+0.32% to +2.82%) | 45.2% / +1.25% | +0.33% (−0.15% to +0.88%) | 0.098 |
| All sessions outside its own regime | 435 | 837 | 44.0% | +0.74% (−0.87% to +3.40%) | 42.2% / +0.55% | +0.19% (−0.57% to +1.45%) | 0.33 |
| R1 | 230 | 500 | 41.4% | +0.29% (−1.23% to +3.47%) | 41.0% / +0.21% | +0.09% (−0.99% to +2.00%) | 0.42 |
| R2 | 205 | 438 | 47.9% | +1.61% (−1.17% to +5.36%) | 44.1% / +1.05% | +0.56% (−0.55% to +2.42%) | 0.18 |
| R3 | 821 | 2,776 | 50.7% | +2.24% (+0.76% to +3.53%) | 48.0% / +1.85% | +0.39% (−0.18% to +0.92%) | 0.096 |
| R4 | 796 | 1,942 | 41.9% | +0.39% (−0.70% to +1.46%) | 40.1% / +0.19% | +0.20% (−0.43% to +1.07%) | 0.29 |
| All sessions | 2,052 | 4,422 | 46.6% | +1.38% (+0.16% to +2.62%) | 44.6% / +1.12% | +0.26% (−0.21% to +0.76%) | 0.15 |

The nervous uptrend (R3) carried the result: +2.24% (+0.76% to +3.53%) per trade, against
+0.39% (−0.70% to +1.46%) in the calm uptrend (R4). Any stock showed the same split
(+1.85% and +0.19%).

**Which rules earn their place** (exploratory)

| Exclusion rule | Share of gate passers it flags: alone / with other rules too | Trades from the stock-days only this rule flags (traded on their own) | Edge of those trades | Edge of the kept trades | Kept minus those trades (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| Distribution guard: heavy-volume down day inside the pullback | 56% / 87% | 15,297 | +0.22% | +0.33% | +0.11% (−0.30% to +0.58%) | 0.31 |
| Trend-break guard: close below the 200-day average in the last 10 sessions | 1% / 14% | 313 | −1.09% | +0.33% | +1.42% (+0.35% to +2.60%) | 0.003 |
| Depth guard: more than 20% below the 52-week high | 2% / 24% | 933 | −0.74% | +0.33% | +1.07% (+0.16% to +2.04%) | 0.011 |

| Scorecard item | Points | Share of trades that get it | Edge with the point | Edge without | Difference (95% range) | Share of resamples in which the point did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| Pullback on below-average volume | 1 | 86% | +0.42% | −0.20% | +0.62% (−0.39% to +1.72%) | 0.13 |
| No close below the 100-day average in the last 5 sessions | 2 | 67% | +0.22% | +0.54% | −0.32% (−1.31% to +0.59%) | 0.74 |
| 6-month relative strength above the index | 1 | 75% | +0.28% | +0.48% | −0.20% (−1.17% to +0.83%) | 0.63 |
| 200-day average rising | 1 | 99% | +0.31% | +2.61% | −2.30% | n/a |
| Turn signal | 1 | 18% | −0.02% | +0.41% | −0.42% (−1.21% to +0.38%) | 0.85 |

* **The distribution guard discards seven of eight candidates for no measurable gain.** It flags 87% of the
  stocks that pass the hard gates and is the only reason for removing 56% of them. The trades from the stock-days
  only it removes did about as well as the ones kept (+0.22% against +0.33%; difference
  +0.11% (−0.30% to +0.58%)). The reason is that "the pullback" is never defined. Read as "since the 52-week high" it can be
  months long, and almost every stock has one heavy-volume down day in such a window.
* The trend-break guard and the depth guard do remove weaker trades (−1.09% and −0.74% relative to
  any stock), though mostly on stock-days that another rule removes as well: on their own they flag only
  0.6% and 1.8% of the candidates. Both look useful.
* None of the five scorecard items separates better trades from worse ones. "200-day average rising" is awarded to
  99% of the picks and so cannot rank anything. Each extra point changed the advantage by
  −0.13% (−0.51% to +0.26%).
* The undefined "pullback" changes how many signals there are far more than what they earn:

| Reading of the undefined rule | Signals | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: |
| Pullback = sessions since the 52-week high (default) | 17,325 | 3,865 | 47.5% | +1.58% | +0.33% (−0.15% to +0.88%) | 0.098 |
| Pullback = current run of closes below the 50-day MA | 48,749 | 11,004 | 46.8% | +1.42% | +0.30% (−0.02% to +0.63%) | 0.033 |
| Pullback = sessions since the highest high of the last 50 | 21,346 | 5,073 | 47.5% | +1.59% | +0.36% (−0.06% to +0.86%) | 0.049 |

**How many names it finds.** A median of 8 stocks pass the technical module per session. After the fundamental hard
gates that can be rebuilt, nothing is left on 65% to 71% of sessions and fewer than three names on
95% to 97%. The stocks that did pass everything (139 to 197 trades in eight years) made
−0.15% to +0.04% per trade and trailed any stock by about 1.5 percentage points. That sample is small, but it gives
no support to the idea that the fundamental gates improve this screen.

**Problems in the prompt text**

1. **The complete prompt usually has nothing to report, and then reports anyway.** With the rebuilt fundamental
   gates the table is empty on 65% to 71% of sessions, so the "Soft Pass" (a full report with entry, target
   and stop on the nearest miss) is this prompt's normal output, not its exception. The names that passed
   everything did worse than any stock (see above).
2. **The 100-day "support" is mostly not support.** With a close 3% to 10% below the 50-day average required, on
   46% of the signal days the stock closed below its 100-day average, where a stop "below the 100-day average" would
   sit above the entry price, and on another 27% less than 3% above it, too close to act as a stop. The 2-point scorecard item
   built on that level made no difference (−0.32%, range −1.31% to +0.59%).
3. **Three exit rules, and the closest one decides.** The prompt sets a +12% / −8% bracket, puts the stop below the
   100-day average or a prior breakout level where that lies within 8%, checks a 1.5:1 reward-to-risk ratio, speaks
   of a six-month horizon, and also sells on a close below the 200-day average or the named support. The last rule
   decides: it ended 54% of trades, halved the average holding period and lowered the result. The ratio check can
   always be met by raising the target, so it screens nothing, and the prompt does not say whether the stop is a
   resting order or a closing rule.
4. **"The pullback" is never defined**, yet the distribution guard depends on it. Measured from the 52-week high
   the guard flags 87% of the candidates; shorter readings flag fewer and change the list (table of readings above).
5. **The "relaxed" EV/EBITDA gate is in effect one test**, at or below the stock's own five-year median. It
   rejected 59% of the technical passers it could evaluate, with no sign that it helped (−0.50%, range −1.28% to +0.21%
   for passers against failers).
6. **Smaller inconsistencies.** The turn signal is one scorecard point at screening but a condition at entry,
   with no limit on how long to wait. Two scorecard points go to nearly every pick ("200-day average rising"
   99%, "light-volume pullback" 86%). The relative-strength point ("six-month return vs the S&P 500,
   ratio above 1") can be read as the stock's six-month return divided by the index's, which would give the opposite
   answer whenever the index's six-month return is negative: on 9% of this prompt's own sessions and
   24% of all sessions. The back-test used the usual reading, the ratio of the two price relatives. An
   earnings report within five weeks is rewarded twice, although a report gap can jump the fixed stop.

**Verdict.** Traded simply (buy at the next open, hold to +12% or −8%), the pullback prompt has the steadiest
record of the five: a positive average trade, spread over many separate months. Its results come from being in
uptrending stocks in an uptrending market, which other uptrend stocks bought on the same days shared; the pullback
pattern, the turn signal and the scorecard add nothing measurable, and the moving-average exit lowered the result. The
complete prompt with its fundamental gates finds nothing on about two sessions in three, and when it does find names
they trailed any stock by about 1.5 points (range below zero). The steady record is that of the technical module
bought whole, not of the prompt as written.

### 4.3 S03 Momentum Breakout

**What the rules select.** A stock that broke out within the last ten sessions (a close above its prior 52-week
high, or above the top of a base at least eight weeks long and at most 35% deep) on at least 1.5 times its average
volume, and is still above the breakout level. Dropped: stocks with RSI above 80 and stocks more than 10% above the
breakout level. The prompt's third exclusion, of late-stage bases, could not be applied (see below).

**In calm-uptrend sessions (R4), its own regime**

| How the pick is traded | Signals | Trades | Target first | Stop first | Sold by the prompt's exit rule | Sessions held (mean) | Mean per trade (95% range) | Compared with | Picks minus that (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | :-- | --: |
| Simple version: bought at the next open, +15% / −10% bracket | 60,105 | 9,932 | 37.1% | 56.8% |  | 38 | −0.09% (−2.05% to +1.47%) | any stock bought at the same open, same bracket | +0.32% (−0.10% to +0.73%) |
| The prompt's entry (only within 5% above the breakout level), bracket only | 44,413 | 8,759 | 36.6% | 57.0% |  | 39 | −0.19% (−2.18% to +1.44%) | any stock bought at the same open, same bracket | +0.22% (−0.19% to +0.61%) |
| Next open, with the prompt's exit on a close below the breakout level on above-average volume | 60,105 | 12,130 | 23.1% | 14.0% | 61.3% | 20 | −0.11% (−1.06% to +0.65%) | any stock, plain bracket † | +0.32% (−0.44% to +1.26%) |
| As written: buy-zone entry and failed-breakout exit | 44,413 | 9,529 | 20.9% | 8.7% | 68.8% | 19 | −0.07% (−0.93% to +0.65%) | any stock, plain bracket † | +0.38% (−0.43% to +1.38%) |
| Buy-zone entry, exit on any close below the breakout level | 44,413 | 9,699 | 18.1% | 4.5% | 76.1% | 16 | −0.07% (−0.76% to +0.51%) | any stock, plain bracket † | +0.39% (−0.55% to +1.52%) |
| Next open with the +12% / −8% bracket (allowed by the prompt when the pivot is within 8%) | 60,105 | 10,906 | 38.1% | 59.1% |  | 27 | −0.23% (−1.55% to +0.86%) | any stock bought at the same open, same bracket | +0.12% (−0.18% to +0.43%) |

* Bought at the next open with the prompt's +15% / −10% bracket, 37.1% of trades reached the target and
  56.8% were stopped out. With these outcomes a target rate of 37.5% is needed to break even, so the screen broke
  even: −0.09% (−2.05% to +1.47%) per trade.
* Any liquid stock bought at the same opens did slightly worse: 35.6% and −0.41%. The picks' advantage is
  +0.32% (−0.10% to +0.73%), and they reached the target +1.6 points more often (−0.2 to +3.3).
* **The regime makes bracket trades hard, but moving the screen does not help.** The calm uptrend was, with the
  quiet downtrend, the weakest regime for a bracket trade for the average stock (section 3). In the nervous uptrend
  (R3), which the regime table does not assign to this prompt, the same screen made +1.47% per trade, but any stock
  made +1.85% there. The prompt's relative advantage is in R4; its absolute results were better in R1 and R3 but worse
  in R2 (−0.35% per trade), and in every other regime the picks trailed any stock.
* **The buy-zone entry and the failed-breakout exit change the shape of the trades, not the result.** The exit rule
  sells 61% of trades, halves the average holding period (20 sessions instead of 38) and cuts stop-outs from 57% to 14%, but the average
  stays where it was (−0.11%; effect of the exit 0.00% (−0.86% to +1.11%)).
* With the +12% / −8% bracket, which the prompt allows when the pivot is within 8% of the entry (true for at least
  91% of the signals), the result is no better (−0.23% per trade).
* **It lost in the first half of the window and made money in the second.** The average trade was negative in every
  year from 2018 to 2022 and positive in every year from 2023 to 2026 (+0.80% to +1.34%), as it was for any
  stock bought on the same days in all but the last of those years.

**In other regimes**

| Sessions | Count | Trades | Target hit | Mean per trade (95% range) | Any stock, same day: hit / mean | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| Its own regime (R4 calm uptrend) | 796 | 9,932 | 37.1% | −0.09% (−2.05% to +1.47%) | 35.6% / −0.41% | +0.32% (−0.10% to +0.73%) | 0.070 |
| All sessions outside its own regime | 1,256 | 11,432 | 41.6% | +1.30% (−0.13% to +2.54%) | 43.6% / +1.77% | −0.47% (−1.13% to +0.31%) | 0.87 |
| R1 | 230 | 1,226 | 36.9% | +0.17% (−1.40% to +1.86%) | 42.0% / +0.98% | −0.81% (−3.19% to +1.28%) | 0.78 |
| R2 | 205 | 1,397 | 33.6% | −0.35% (−2.49% to +2.86%) | 36.9% / +0.04% | −0.39% (−2.11% to +1.40%) | 0.66 |
| R3 | 821 | 10,173 | 42.4% | +1.47% (−0.09% to +2.72%) | 43.8% / +1.85% | −0.38% (−1.13% to +0.55%) | 0.76 |
| All sessions | 2,052 | 17,753 | 40.5% | +0.88% (−0.51% to +2.07%) | 40.8% / +1.00% | −0.13% (−0.71% to +0.42%) | 0.65 |

**Which rules earn their place** (exploratory)

| Split | Bucket | Share of signals | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Kind of breakout | New 52-week high, previous high less than 8 weeks old (continuation) | 66% | 6,876 | 37.3% | −0.03% | +0.43% (−0.09% to +0.89%) | 0.058 |
|  | New 52-week high, previous high at most 5 sessions old | 44% | 5,160 | 37.7% | +0.07% | +0.60% (+0.01% to +1.12%) | 0.023 |
|  | Breakout from a base of 8 weeks or more (either leg) | 34% | 3,939 | 36.1% | −0.30% | +0.09% (−0.43% to +0.59%) | 0.38 |
|  | Base breakout that is also a new 52-week-high close | 25% | 2,923 | 36.2% | −0.19% | +0.30% (−0.40% to +0.95%) | 0.21 |
|  | Base breakout below the 52-week high | 9% | 1,102 | 35.6% | −0.55% | −0.40% (−1.07% to +0.40%) | 0.85 |
|  | No other breakout day in the 40 sessions before | 32% | 3,747 | 36.1% | −0.37% | −0.02% (−0.44% to +0.39%) | 0.55 |
| Late-stage tag (4th or later base, proxy) | Early (1st-3rd) | 64% | 7,021 | 38.4% | +0.02% | +0.27% (−0.19% to +0.77%) | 0.13 |
|  | Late (4th+) | 36% | 2,941 | 34.1% | −0.38% | +0.41% (−0.63% to +1.51%) | 0.21 |
| Extension above the pivot at the signal | 0-2 % | 37% | 6,592 | 36.0% | −0.28% | +0.11% (−0.34% to +0.50%) | 0.32 |
|  | 2-5 % | 37% | 6,581 | 36.8% | −0.16% | +0.27% (−0.23% to +0.76%) | 0.14 |
|  | 5-10 % | 26% | 4,956 | 37.7% | −0.19% | +0.20% (−0.30% to +0.68%) | 0.22 |
| Sessions since the breakout day | 0 (breakout day) | 13% | 6,566 | 36.9% | −0.14% | +0.28% (−0.27% to +0.80%) | 0.17 |
|  | 1-4 | 38% | 7,300 | 36.6% | −0.21% | +0.19% (−0.29% to +0.63%) | 0.21 |
|  | 5-9 | 49% | 7,178 | 36.3% | −0.25% | +0.18% (−0.28% to +0.67%) | 0.23 |
| Difference in excess | Continuation minus base of 8 weeks or more |  | 10,815 |  |  | +0.34% (−0.19% to +0.79%) | 0.084 |

| Exclusion rule | Share of gate passers it flags: alone / with other rules too | Trades from the stock-days only this rule flags (traded on their own) | Edge of those trades | Edge of the kept trades | Kept minus those trades (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| RSI above 80 | 6% / 12% | 1,812 | +0.82% | +0.32% | −0.50% (−1.33% to +0.26%) | 0.91 |
| More than 10% above the breakout level | 11% / 18% | 2,826 | +0.42% | +0.32% | −0.10% (−1.23% to +0.76%) | 0.60 |

| Scorecard item | Points | Share of trades that get it | Edge with the point | Edge without | Difference (95% range) | Share of resamples in which the point did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| RSI between 60 and 75 | 1 | 71% | +0.24% | +0.50% | −0.26% (−0.84% to +0.32%) | 0.82 |
| Breakout volume at least twice the average | 1 | 53% | +0.33% | +0.30% | +0.03% (−0.47% to +0.64%) | 0.45 |
| Base at most 25% deep | 1 | 87% | +0.32% | +0.28% | +0.05% (−1.26% to +1.21%) | 0.46 |
| Relative-strength line at a 52-week high | 1 | 47% | +0.43% | +0.21% | +0.22% (−0.60% to +1.03%) | 0.30 |
| Within 5% of the breakout level | 1 | 75% | +0.32% | +0.30% | +0.03% (−0.76% to +0.72%) | 0.47 |
| FY1 estimate above its level 90 days ago | 1 | 61% | +0.48% | +0.06% | +0.42% (−0.04% to +0.99%) | 0.035 |

* **If the screen has an advantage, it is more likely in plain new highs than in bases.** Stocks making a new
  52-week high within days of the previous one show an advantage of +0.60% (+0.01% to +1.12%); breakouts from a base of
  eight weeks or more, the pattern the prompt describes, show +0.09% (−0.43% to +0.59%), and base breakouts below the
  52-week high −0.40%. But the difference between new highs made within eight weeks of the previous one and base
  breakouts (+0.34% (−0.19% to +0.79%)) is not confirmed.
* Both exclusions remove trades that did no worse than the ones kept (RSI above 80: +0.82% against
  +0.32%; more than 10% extended: +0.42%). In a momentum screen the strongest stocks are the ones these
  rules throw out.
* Of six scorecard items only the rising FY1 estimate shows a hint of value
  (+0.42%, range −0.04% to +0.99%). Each extra point changed the advantage by +0.10% (−0.22% to +0.39%).
* The "late-stage base" exclusion cannot be applied as written (the prompt defines neither a base count nor where a
  trend starts). With a simple proxy, late-stage breakouts did no worse than other stocks bought on the same days
  (+0.41% against +0.27% for early-stage ones), although in absolute terms they reached the target less often
  (34% against 38%).
* **Simply held, the picks did beat the average stock** (exploratory). After six months without a bracket they were
  +1.8% (+0.6% to +3.3%) ahead of any stock bought the same day. The advantage is broad, not a few outliers: the
  picks' best 1% gained +157% more than the average stock, much like the best 1% of random stocks bought on the same days
  (+154%); without each set's best 1%, the picks were +0.2% against the average stock and the random stocks
  −1.6% (range −2.2% to −1.0%). Against the S&P 500 the held picks were −2.2% (−5.1% to +1.5%).
  The +15% / −10% bracket gives most of that drift up (section 6.6).

**How many names it finds.** This is the widest screen: a median of 68 technical passers per session, 3 after
the fundamental hard gates, nothing on 11% to 19% of sessions. The stocks that passed everything (291 to
426 trades) made +0.96% to +1.08% per trade, an advantage of +0.72% (−0.42% to +1.63%) to
+0.89% (−0.48% to +1.91%): better than the technical module alone, not confirmed.

**Problems in the prompt text**

1. **The breakout is not fully defined.** The prompt equates the pivot with the base high, but it does not say how a
   base is delimited, what the pivot is for a plain new 52-week high, or which day is the breakout day when several
   qualify, and its first leg (a new 52-week high) needs no base at all: 66% of the signals were new highs
   made within eight weeks of the previous one, for which the base length and depth the output table asks for do
   not exist. Two defensible readings of "a base of at least eight weeks" give different lists (appendix A).
2. **The stop, the entry and the exit describe three different trades.** The stop is said to sit just below the
   pivot, typically 7% to 10% from entry, but the pivot was a median 2.8% below the price and at least 7% below
   on only 9% of the signal days. The prompt does allow the +12% / −8% pair when the pivot is within 8%, which
   covers at least nine signals in ten, but a stop "just below the pivot" would then be about 3% away, not 8%. The
   exit on a close below the pivot comes long before either stop: it ended 61% of trades (see above). The 1.5:1
   ratio and the six-month horizon describe none of these versions.
3. **Three different limits for the distance above the pivot.** More than 10% is excluded, within 5% earns a
   point, and the entry rule buys only within 5% or on a low-volume retest of the pivot, which it does not define. A
   stock 5% to 10% above its pivot (26% of signals) passes the screen and can be ranked first, but may only be
   bought after such a retest.
4. **The exclusions remove stocks that did no worse.** RSI above 80 flags 12% of the candidates and the
   extension guard 18%; the trades they remove did at least as well as those kept. The late-stage guard rests on a
   base count the prompt does not define; under a simple count it would remove 36% of signals, which did no
   worse than other stocks bought on the same days either.
5. **The base leg has no trend condition.** A close above an eight-week base counts even well below the 52-week
   high, although the scorecard note says the gate guarantees a price near it. Such breakouts were
   9% of signals and had the weakest result of the breakout types (−0.40% against any stock).
6. **The regime it is given is one of the two hardest, and the label does not stay put.** The calm uptrend is,
   with the quiet downtrend, where a +15% / −10% bracket did worst for the average stock (section 3), and its stretches lasted a median of
   5 sessions against a holding period of up to 126. As in the other prompts, the rebuilt fundamental gates
   leave a median of 3 names a session from about 68, and a "Soft Pass" report follows when none is left.

**Verdict.** As a bracket trade in the regime it is assigned to, the breakout prompt broke even. In this sample it
did select stocks that went on to outperform the average stock over months, which is what momentum is known for, but
the bracket and the regime assignment work against it. Of the four it is the one whose trade most needs redesigning:
its picks did about as well against other stocks as the other screens' picks did, but no bracket tried did better
than break even in the calm uptrend, and in the other regimes its picks did worse on average than any stock bought on
the same days.

### 4.4 S04 Earnings-Surprise Drift

**What the rules select.** A stock that reported within the last ten sessions with earnings at least 5% above
consensus, gapped up at least 3% on the report, has held that gap on every close since, and whose FY1 consensus has
been raised by at least 3% since the report. The last condition is the prompt's own substitute for "guidance
raised"; company guidance is not available historically, so the substitute is used for every stock. Dropped:
stocks already more than 20% above the pre-report close. The earnings calendar starts in 2020, so this prompt is
tested from 2020 on.

**In earnings-season weeks, its own regime**

| How the pick is traded | Signals | Trades | Target first | Stop first | Sold by the prompt's exit rule | Sessions held (mean) | Mean per trade (95% range) | Compared with | Picks minus that (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | :-- | --: |
| Simple version: bought at the next open, +12% / −8% bracket | 6,577 | 1,730 | 46.4% | 52.9% |  | 26 | +1.26% (−0.38% to +2.83%) | any stock bought at the same open, same bracket | +0.28% (−0.24% to +0.75%) |
| The prompt's entry (not before the second session after the reaction day), bracket only | 6,512 | 1,723 | 46.4% | 52.9% |  | 26 | +1.27% (−0.38% to +2.85%) | any stock bought at the same open, same bracket | +0.27% (−0.24% to +0.75%) |
| Next open, with the prompt's exit on a close below the gap floor | 6,577 | 1,730 | 38.4% | 30.2% | 31.2% | 20 | +0.89% (−0.51% to +2.27%) | any stock, plain bracket † | −0.09% (−0.43% to +0.25%) |
| As written: consolidation entry and gap-floor exit | 6,512 | 1,653 | 38.4% | 30.0% | 31.3% | 21 | +0.88% (−0.53% to +2.29%) | any stock, plain bracket † | −0.06% (−0.42% to +0.29%) |

* Bought at the next open, 46.4% of trades reached +12% before −8% and the average trade made
  +1.26% (−0.38% to +2.83%).
* Any liquid stock bought at the same opens: 43.8% and +0.98%. The picks' advantage is
  +0.28% (−0.24% to +0.75%); they reached the target +2.5 points more often (−0.3 to +5.1).
* **The gap-floor exit lowered the result.** Selling on a close below the report-day low or the pre-report close
  ends 31% of trades, and on the same entries the average trade is 0.37 percentage points lower (range
  0.00 to 0.72, which reaches zero: a borderline result).
* **The consolidation wait changes nothing.** Because the consensus snapshot that confirms the revision arrives
  days after the report, only 65 of 6,577 signals come earlier than the second session after the reaction.
  Those early trades did badly (−2.15% over 65 trades), but the wait does not avoid them: in most of those
  earnings events it buys the same stock a session or two later, and those later entries did no better. Traded with
  the wait, the screen made +1.27% per trade over 1,723 trades, against +1.26% without it; on the same signals the
  difference is 0.00% (−0.04% to +0.04%).

**In other regimes**

| Sessions | Count | Trades | Target hit | Mean per trade (95% range) | Any stock, same day: hit / mean | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| Its own regime (earnings season, any regime) | 738 | 1,730 | 46.4% | +1.26% (−0.38% to +2.83%) | 43.8% / +0.98% | +0.28% (−0.24% to +0.75%) | 0.15 |
| Outside the earnings season | 834 | 841 | 42.7% | +0.56% (−0.88% to +2.10%) | 41.4% / +0.46% | +0.11% (−0.64% to +0.93%) | 0.40 |
| R1 | 220 | 250 | 35.6% | −0.89% (−3.49% to +1.86%) | 40.9% / +0.29% | −1.18% (−2.02% to +0.60%) | 0.93 |
| R2 | 136 | 269 | 36.4% | −0.52% | 35.8% / −0.61% | +0.09% |  |
| R3 | 634 | 1,155 | 49.2% | +1.84% (+0.06% to +3.38%) | 45.7% / +1.36% | +0.49% (−0.04% to +1.01%) | 0.035 |
| R4 | 582 | 1,061 | 45.6% | +1.10% (−1.39% to +3.06%) | 41.5% / +0.51% | +0.59% (−0.10% to +1.29%) | 0.044 |
| All sessions | 1,572 | 2,291 | 45.4% | +1.07% (−0.50% to +2.64%) | 42.7% / +0.74% | +0.33% (−0.12% to +0.78%) | 0.079 |

The prompt is assigned to "any regime". In the two uptrend regimes the picks made +1.84% and
+1.10% per trade; in the two downtrend regimes they lost 0.89% and 0.52%
(519 trades, 372 of them in 2022). The panic-session range includes zero, and the quiet-downtrend result rests on about
4 independent months, too few for a range. In the quiet downtrend any stock
bought on the same days lost about as much (−0.61%); in panic sessions any stock made +0.29% and the picks trailed it
by 1.18 points (−1.18%, range −2.02% to +0.60%), 64% of those trades in 2022. The downtrend result is mostly one difficult
year rather than a measured weakness of the screen, but in that year the picks did worse than the market in panic
sessions. Outside the earnings-season weeks the screen still fires on late reporters, with a weaker result
(+0.56%).

**Which rules earn their place** (exploratory)

| Stock-days traded instead of the full gate | Trades | Target hit | Mean per trade | Selection edge (95% range) | p | Full gate minus this set (95% range) |
| :-- | --: | --: | --: | --: | --: | --: |
| Passes every gate except the EPS surprise above 5% | 147 | 45.6% | +0.99% | +0.10% (−1.40% to +1.53%) | 0.44 | +0.17% (−1.34% to +1.73%) |
| Passes every gate except the FY1 revision of 3% or more | 5,759 | 46.0% | +1.27% | +0.18% (−0.17% to +0.51%) | 0.15 | +0.09% (−0.45% to +0.57%) |
| Passes every gate except the report-day gap of 3% or more | 1,613 | 45.4% | +1.22% | +0.47% (−0.29% to +1.07%) | 0.11 | −0.20% (−0.85% to +0.58%) |
| Passes every gate except "gap held on every close since" | 1,761 | 49.9% | +2.01% | +0.63% (−0.01% to +1.29%) | 0.027 | −0.36% (−1.08% to +0.37%) |
| No gate at all (any stock-day in a report window) | 48,014 | 44.5% | +1.03% | −0.06% (−0.35% to +0.25%) | 0.65 | +0.33% (−0.23% to +0.88%) |
| Surprise > 5 % only | 26,682 | 45.7% | +1.27% | +0.08% (−0.22% to +0.40%) | 0.30 | +0.19% (−0.34% to +0.71%) |
| Surprise > 5 % and gap >= 3 % (no revision test, no hold test) | 8,688 | 46.8% | +1.39% | +0.08% (−0.26% to +0.41%) | 0.33 | +0.20% (−0.36% to +0.73%) |
| Surprise > 5 %, gap >= 3 %, gap held (no revision test) | 6,045 | 46.1% | +1.27% | +0.17% (−0.19% to +0.50%) | 0.17 | +0.11% (−0.41% to +0.58%) |
| Surprise <= 0 (misses) | 15,177 | 43.0% | +0.76% | −0.22% (−0.63% to +0.22%) | 0.84 | +0.49% (−0.23% to +1.17%) |
| Difference in edge: beats above 5 % minus misses | 41,859 |  |  | +0.30% (−0.06% to +0.65%) | 0.056 |  |

| Split | Bucket | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Sessions since the reaction day | 0-1 sessions after the reaction day | 65 | 30.8% | −2.15% | −2.76% (−4.80% to −0.93%) | > 0.99 |
|  | 2-4 sessions after | 876 | 48.1% | +1.61% | +0.63% (−0.12% to +1.31%) | 0.042 |
|  | 5-9 sessions after | 789 | 45.8% | +1.15% | +0.13% (−0.38% to +0.60%) | 0.30 |
| EPS surprise | 5%..10% | 127 | 54.3% | +2.93% | +2.54% (+0.95% to +4.15%) | 0.002 |
|  | 10%..25% | 545 | 47.0% | +1.45% | +0.59% (−0.17% to +1.32%) | 0.062 |
|  | 25%..50% | 460 | 44.6% | +0.84% | −0.13% (−1.15% to +0.79%) | 0.60 |
|  | > 50% | 598 | 45.5% | +1.05% | −0.18% (−0.80% to +0.44%) | 0.72 |
| Difference in excess | Beats of 5% to 10% minus beats above 50% | 725 |  |  | +2.72% (+0.96% to +4.59%) | 0.002 |
|  | Beats of 5% to 25% minus beats above 25% | 1,730 |  |  | +1.11% (+0.10% to +2.26%) | 0.013 |
| Report-day gap | 3%..6% | 834 | 45.8% | +1.19% | +0.39% (−0.28% to +1.08%) | 0.13 |
|  | 6%..10% | 569 | 46.4% | +1.25% | +0.13% (−0.57% to +0.91%) | 0.38 |
|  | >= 10% | 327 | 47.7% | +1.45% | +0.24% (−0.96% to +1.49%) | 0.34 |

| Exclusion rule | Share of gate passers it flags: alone / with other rules too | Trades from the stock-days only this rule flags (traded on their own) | Edge of those trades | Edge of the kept trades | Kept minus those trades (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| Exhausted reaction: more than 20% above the pre-report close | 28% / 28% | 823 | +0.60% | +0.28% | −0.32% (−1.30% to +0.56%) | 0.76 |

| Scorecard item | Points | Share of trades that get it | Edge with the point | Edge without | Difference (95% range) | Share of resamples in which the point did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| Revenue beat | 1 | 89% | +0.26% | +0.41% | −0.15% (−1.18% to +0.81%) | 0.64 |
| Report-day volume at least twice the average | 1 | 70% | +0.12% | +0.65% | −0.53% (−1.66% to +0.50%) | 0.85 |
| Second EPS beat in a row | 1 | 78% | +0.29% | +0.21% | +0.08% (−1.07% to +1.33%) | 0.45 |
| Operating margin up year on year | 1 | 70% | +0.35% | +0.12% | +0.23% (−0.71% to +1.14%) | 0.33 |
| Zacks Rank 1 | 1 | 28% | +0.17% | +0.32% | −0.15% (−1.01% to +0.69%) | 0.65 |

* **The revision gate removes most candidates without a measurable gain.** Surprise, gap and held gap alone give
  6,045 trades with an average of +1.27% and an advantage of +0.17%; adding the revision gate leaves
  1,730 trades at +1.26% and +0.28%. The gate also delays the entry until the next consensus snapshot.
* **Whether a stock beat or missed made no measurable difference, and among the picks the smaller beats did better.**
  Stocks that missed made −0.22% relative to any stock, stocks that beat by more than 5% +0.08% (difference
  +0.30%, range −0.06% to +0.65%). Among the picks, beats of 5% to 10% were +2.54% (+0.95% to +4.15%) ahead of any stock
  (127 trades) and beats of more than 50% −0.18%: the opposite of the prompt's ranking, which rewards larger
  surprises (difference +2.72%, range +0.96% to +4.59%; exploratory).
* The "exhausted reaction" exclusion removes trades that did no worse than the ones kept (+0.60% against
  +0.28%).
* No scorecard item separates better trades from worse ones; each extra point changed the advantage by
  −0.08% (−0.42% to +0.21%).
* **Simply held, the picks did beat the average stock** (exploratory): +2.1% (+0.6% to +3.6%) after six months,
  and +1.7% (−2.0% to +5.4%) against the S&P 500. As with the breakout picks the advantage is broad: the
  picks' best 1% (+172%) were about as large as the best 1% of random stocks bought on the same days (+165%),
  and without each set's best 1% the picks were +0.3% against the average stock and the random stocks −1.8%.

**How many names it finds.** This is the narrowest screen: a median of 3 passers per session and none on
21% of earnings-season sessions. After the fundamental hard gates nothing is left on 69% to 74% of
sessions. The stocks that passed everything (96 to 124 trades in six years, about fifteen to twenty a year) did
better: +2.52% to +3.76% per trade, an advantage over any stock of +1.75% (+0.27% to +3.16%) to
+2.91% (+1.42% to +4.38%). This is the one screen where the stocks that passed every rebuilt gate did measurably better
than any stock (S03's full passers were also ahead, without a confirmed difference). It is also one cell among many
that were looked at, on few trades, so it is worth watching and too thin to rely on.

**Problems in the prompt text**

1. **"Guidance raised" is not defined, and its stand-in measures the beat again.** The prompt does not say which
   guidance, compared with what, or by how much. For companies that do not guide it substitutes a 3% rise in the
   FY1 consensus since the report; with no guidance history, this back-test had to use that substitute for every
   stock. It removed most candidates (6,045 trades without it, 1,730 with it) and did not select better ones.
2. **"Report day" is tied to the release time only by a gloss.** The gap, the low, the volume and the day count are
   all measured on the "report day"; only the stop rule glosses it as the gap day. For a company that reports after
   the close the reaction comes on the next session, and the prompt should say that this is the session meant. (The
   back-test uses the first session after the release.)
3. **The stop and the gap-floor exit sit close to the entry.** The prompt places the stop below the report-day low
   where that is within 8%, and exits on a close below that low or below the pre-report close. The floor, the higher
   of the two, was less than 8% below the price for 68% of signals (median 6.1%), so for most picks the
   prompt's stop sits at or just below that floor, not at the −8% default used for the plain bracket here, and the
   close below the floor usually comes before either. Traded with the floor exit, 31% of trades ended on it and the
   result was lower (see above).
4. **The EV/EBITDA cap could not be tested as the prompt specifies it.** The prompt replaces the below-history
   valuation gate with a cap at the 75th percentile of the stock's own five-year range, recalculated with the
   post-report trailing EBITDA, so that a stock may re-rate after a beat. In this back-test a quarter's statement
   counts as known only 45 days after the quarter ends (later after a fiscal year end), so for 77% of the signals the multiple was computed with
   the previous quarter's EBITDA (the median signal came 41 days after the quarter end). That makes a stock that has
   just beaten look more expensive than the prompt intends. Measured that way, the trades that passed the cap
   trailed those that failed it by 1.28 points (range 0.35 to 2.24) against any stock. Whether the cap as
   written does the same is not known.
5. **The ranking rewards the size of the surprise, but bigger beats did not drift further.** Beats of more than
   50% did worse than beats of 5% to 10% relative to any stock (−0.18% against +2.54%; difference
   +2.72%, range +0.96% to +4.59%; the smaller group has 127 trades).
6. **The season window and the growth gate leave cases open.** The "weeks 2 to 7" window misses many reports:
   841 trades fell outside it against 1,730 inside. The three-year EPS growth gate cannot be computed when
   earnings were zero or negative at either end, which was the case for 19% of the technical passers; the
   prompt does not say whether they pass (this back-test fails them).
7. **The Soft Pass matters more here than anywhere.** Nothing passes the rebuilt gates on 69% to
   74% of season sessions, and the fallback then writes a full report on a stock that failed a gate, although in this
   screen the stocks that passed every gate were the better ones (see above).

**Verdict.** The earnings-drift prompt made money on average (+1.26% per trade, with a range of −0.38% to +2.83% that
includes zero), with better results in uptrend regimes, and held without a bracket its picks kept drifting ahead of the
average stock for months (exploratory). The advantage over any stock with the bracket is small and unconfirmed. Its
gap-floor exit did not help and probably hurt, and its revision gate is not earning the candidates it costs. Its downtrend results were weaker, but they come mostly from 2022 and cannot be told apart from zero.

## 5. The control: what the oversold prompt actually delivers

The oversold prompt was run through the same machinery so that the new prompts can be compared with something you
already trust.

| How the pick is traded | Signals | Trades | Target first | Stop first | Sold by the prompt's exit rule | Sessions held (mean) | Mean per trade (95% range) | Compared with | Picks minus that (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | :-- | --: |
| Simple version: bought at the next open, +12% / −8% bracket | 35,492 | 16,973 | 43.3% | 56.2% |  | 11 | +0.39% (−2.11% to +4.58%) | any stock bought at the same open, same bracket | +0.10% (−0.22% to +0.70%) |
| As written: bought only after five sessions without a new 20-session closing low | 35,492 | 10,228 | 46.1% | 52.5% |  | 18 | +1.22% (−1.25% to +4.10%) | any stock bought on the same entry day | −0.32% (−1.15% to +0.46%) |

* **Your observation holds.** In 8 of the 9 panic episodes since 2018 the picks made money on average. In the two
  most recent ones, which are the ones you are most likely to have traded, 62% and 67% of trades reached +12%
  before −8%.
* **So did everything else.** A random liquid stock bought at the same opens reached its target in 58.8% and
  59.5% of trades in those two episodes. Over all 9 episodes, the picks' advantage is +0.10% (−0.22% to +0.70%) per
  trade.
* **One episode can undo the rest.** February to June 2020 produced 7,388 trades, 44% of the total, of which
  only 27% reached the target: the screen kept buying as the market kept falling. That is why the average trade
  over all episodes is only +0.39% (−2.11% to +4.58%).
* **Waiting for stabilisation, as the prompt requires, made no measurable difference to the average trade.** The
  same signals bought at the next open or after five sessions without a new low differed by
  −0.02% (−1.83% to +1.83%) per trade on the 10,227 trades the waiting rule takes (−0.19% on the simple version's
  trades, section 6.1). It did not help the picks against other stocks: on the signals the waiting rule eventually
  buys, the next-open entry was +0.43% (+0.05% to +0.84%) ahead of any stock bought that day (p 0.017, not enough
  for a panic screen, section 2), and the entry after the wait −0.32% (−1.15% to +0.46%). That set leaves out the signals whose
  stock never stabilised, which is known only afterwards; bought at the next open, all signals were +0.10% ahead (table
  above). While the screen waited, the market recovered without it.
* **On all sessions, not only panic ones,** the picks made +0.42% per trade with an advantage of
  −0.04% (−0.27% to +0.24%). Per trade the panic sessions look no better than the rest, because the 2020 episode weighs so
  heavily. Counting each signal day once, the average pick made +1.66% on panic days, +0.61% in the quiet
  downtrend, +1.11% in the nervous uptrend, and lost 0.62% in the calm uptrend (0.69% per trade). The S00
  prompt itself has no regime table; the calm uptrend is where it would have needed one.

![The oversold picks, panic episode by panic episode](results/figures/fig5_s00_episodes.png)

| Panic episode | R1 sessions | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Sessions held (mean) |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| 2018-10-24 to 2018-10-24 | 1 | 612 | 53% | 50% | +2.3% | +2.1% | 19 |
| 2018-12-18 to 2019-01-03 | 9 | 1,219 | 78% | 75% | +7.8% | +7.1% | 18 |
| 2020-02-27 to 2020-06-26 | 62 | 7,388 | 27% | 28% | −3.3% | −3.0% | 3 |
| 2022-01-21 to 2022-03-17 | 28 | 1,176 | 50% | 46% | +1.9% | +1.3% | 20 |
| 2022-04-22 to 2022-07-18 | 53 | 1,768 | 46% | 42% | +1.2% | +0.4% | 19 |
| 2022-08-26 to 2022-11-09 | 47 | 1,650 | 49% | 50% | +1.7% | +2.2% | 18 |
| 2023-03-13 to 2023-03-17 | 3 | 676 | 46% | 46% | +1.4% | +1.6% | 29 |
| 2025-03-10 to 2025-04-28 | 18 | 1,984 | 62% | 59% | +4.4% | +4.0% | 11 |
| 2026-03-20 to 2026-04-07 | 9 | 500 | 67% | 59% | +5.8% | +4.2% | 23 |

| Sessions | Count | Trades | Target hit | Mean per trade (95% range) | Any stock, same day: hit / mean | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| Its own regime (R1 panic) | 230 | 16,973 | 43.3% | +0.39% (−2.11% to +4.58%) | 42.3% / +0.29% | +0.10% (−0.22% to +0.70%) | 0.29 |
| All sessions outside its own regime | 1,822 | 25,411 | 42.1% | +0.42% (−0.83% to +1.66%) | 41.9% / +0.53% | −0.12% (−0.41% to +0.18%) | 0.79 |
| R2 | 205 | 5,274 | 43.3% | +0.66% (−1.85% to +4.75%) | 42.3% / +0.61% | +0.05% (−0.52% to +0.99%) | 0.45 |
| R3 | 821 | 15,868 | 44.6% | +0.94% (−0.69% to +2.46%) | 43.8% / +0.95% | 0.00% (−0.41% to +0.42%) | 0.50 |
| R4 | 796 | 10,047 | 36.7% | −0.69% (−1.85% to +0.42%) | 38.2% / −0.25% | −0.44% (−0.96% to +0.06%) | 0.96 |
| All sessions | 2,052 | 39,631 | 42.7% | +0.42% (−1.09% to +2.04%) | 42.1% / +0.46% | −0.04% (−0.27% to +0.24%) | 0.61 |

The same exploratory look at S00's own rules. The "falling knife" exclusion (RSI below 15) removes trades that did
worse than the ones kept (−0.53% against +0.10% relative to any stock; difference
+0.63% (+0.24% to +3.29%), appendix D). Their raw loss of 3.48% per trade is mostly the 2020 crash, when any stock bought
on the same days lost 2.95%, so the range rests on very few independent months: one episode rather than an
established effect. The exclusion of stocks more than 25% below their 50-day average, which
the prompt suspends when the S&P 500 itself closes more than 10% below its own 50-day average (its "systemic-panic
switch"), removes trades that did no worse than the ones kept on the days it applies (+0.78% against
+0.10% relative to any stock; the difference is not distinguishable from zero). On the days the switch let such
stocks in (23% of the panic-regime signals) they were the weakest picks: −0.57% per trade and
−0.15% against any stock, against +0.23% for the other picks on the same days (appendix B; too few
independent months for a range). Its scorecard does not rank the picks either (+0.15%, range −0.09% to +0.42% per
point).

**What this means for the comparison.** The honest benchmark for the new prompts is not "an advantage over the
market" but "what S00 does": make money when its regime is favourable, with no confirmed stock-picking advantage.
By that benchmark S01, S02 and S04 are in the same class as the prompt you trust: they made money when their regime
was favourable, and so did a random liquid stock bought on the same days. Neither they nor S00 has shown that the
particular stock picked matters. S03 falls short even of that, because of its regime and bracket.

## 6. What the prompts' rules add, across all five

Everything in this section is exploratory (section 2).

### 6.1 The prescribed entries and exits

Each row applies one of a prompt's own rules, or a reading of a detail the prompts leave open (the stop taken on a
closing basis, and for S03 an exit on any close below the pivot), to the trades of the simple version, so the
comparison is between the same signals traded two ways.

| Screen | Rule | Share of the trades it applies to | Mean per trade: with the rule vs without | Difference per trade (95% range) | Share of resamples in which the rule did not help |
| :-- | :-- | --: | --: | --: | --: |
| S00 oversold (control) | Stop on a closing basis (sold at the next open) | 100% | +0.57% vs +0.39% | +0.18% (−0.33% to +1.04%) | 0.26 |
| S00 oversold (control) | Wait for 5 sessions without a new 20-session closing low, then buy the next open | 98% | +0.42% vs +0.61% | −0.19% (−1.89% to +0.59%) | 0.66 |
| S01 early recovery | Stop on a closing basis (sold at the next open) | 100% | +2.31% vs +2.05% | +0.26% (−0.30% to +0.78%) | 0.18 |
| S01 early recovery | Exit on a close below the confirmed higher low | 100% | +1.95% vs +2.05% | −0.10% (−0.22% to +0.04%) | 0.93 |
| S01 early recovery | Day-limit entry at max(20-day MA, higher low) | 51% | +1.97% vs +1.18% | +0.79% (+0.61% to +1.16%) | < 0.001 |
| S01 early recovery | Limit entry and higher-low exit together | 51% | +1.80% vs +1.18% | +0.62% (+0.39% to +0.98%) | 0.001 |
| S02 pullback | Stop on a closing basis (sold at the next open) | 100% | +1.79% vs +1.58% | +0.20% (−0.18% to +0.49%) | 0.13 |
| S02 pullback | Exit on a close below the 200-day MA / the named 100-day MA | 100% | +1.00% vs +1.58% | −0.59% (−1.06% to −0.06%) | 0.98 |
| S02 pullback | Entry only on a turn-signal day: trades it keeps versus trades it rejects (edge over the universe) | 18% | +0.84% vs +1.75% | −0.42% (−1.21% to +0.38%) | 0.85 |
| S03 breakout | Stop on a closing basis (sold at the next open) | 100% | +0.03% vs −0.09% | +0.13% (−0.29% to +0.49%) | 0.27 |
| S03 breakout | Exit on a close below the pivot on above-average volume | 100% | −0.10% vs −0.09% | 0.00% (−0.86% to +1.11%) | 0.50 |
| S03 breakout | Exit on any close below the pivot | 100% | −0.04% vs −0.09% | +0.05% (−0.92% to +1.26%) | 0.45 |
| S03 breakout | Entry only inside the 5 % buy zone: trades it keeps versus trades it rejects (edge over the universe) | 75% | −0.08% vs −0.12% | +0.03% (−0.76% to +0.72%) | 0.47 |
| S04 earnings drift | Stop on a closing basis (sold at the next open) | 100% | +1.54% vs +1.26% | +0.28% (−0.06% to +0.62%) | 0.060 |
| S04 earnings drift | Exit on a close below the gap floor | 100% | +0.89% vs +1.26% | −0.37% (−0.72% to 0.00%) | 0.97 |
| S04 earnings drift | Entry not before the second session after the reaction day (the same signals traded with and without the wait) | 4% | +1.27% vs +1.26% | 0.00% (−0.04% to +0.04%) | 0.41 |

For the entry filters (rows that say "trades it keeps versus trades it rejects") the difference is measured on the
edge over the same-day universe, because kept and rejected trades are opened on different days; it therefore need
not equal the gap between the two means shown. The S04 row trades the same signals with and without its wait. The
second table splits each "as written" result into what the entry selects and what the exit rule adds or removes.

| Screen (own regime) | How the pick is traded | Trades | Mean per trade | Selection: the same entries under the plain bracket, minus the same-day universe (95% range) | Effect of the prompt's exit rule on those entries (95% range) | Share of resamples in which the exit rule did not help |
| :-- | :-- | --: | --: | --: | --: | --: |
| S01 early recovery | Next open, with the prompt's exit on a close below the higher low | 5,311 | +1.97% | +0.30% (−0.67% to +1.08%) | −0.09% (−0.20% to +0.04%) | 0.92 |
| S01 early recovery | As written: limit entry and higher-low exit | 3,726 | +1.97% | +0.65% (−0.23% to +1.51%) | −0.26% (−0.67% to +0.06%) | 0.94 |
| S02 pullback | Next open, with the prompt's exit on a close below the 200-day or 100-day average | 4,726 | +0.89% | +0.14% (−0.38% to +0.74%) | −0.48% (−0.94% to +0.02%) | 0.97 |
| S02 pullback | As written: turn-signal entry and moving-average exit | 2,543 | +0.50% | −0.30% (−0.91% to +0.43%) | −0.31% (−0.86% to +0.20%) | 0.88 |
| S03 breakout | Next open, with the prompt's exit on a close below the breakout level on above-average volume | 12,130 | −0.11% | +0.25% (−0.19% to +0.67%) | +0.07% (−0.87% to +1.32%) | 0.44 |
| S03 breakout | As written: buy-zone entry and failed-breakout exit | 9,529 | −0.07% | +0.25% (−0.17% to +0.65%) | +0.13% (−0.92% to +1.44%) | 0.40 |
| S03 breakout | Buy-zone entry, exit on any close below the breakout level | 9,699 | −0.07% | +0.22% (−0.20% to +0.63%) | +0.17% (−1.03% to +1.64%) | 0.39 |
| S04 earnings drift | Next open, with the prompt's exit on a close below the gap floor | 1,730 | +0.89% | +0.27% (−0.24% to +0.75%) | −0.37% (−0.72% to 0.00%) | 0.97 |
| S04 earnings drift | As written: consolidation entry and gap-floor exit | 1,653 | +0.88% | +0.32% (−0.20% to +0.81%) | −0.38% (−0.74% to 0.00%) | 0.98 |

* S02's moving-average exit lowered the average trade by about half a point on either set of entries:
  −0.59% (−1.06% to −0.06%) on the simple version's trades (first table) and
  −0.48% (−0.94% to +0.02%) on its own (second table), a borderline result. S04's gap-floor exit lowered
  it by 0.37 points, with a range that reaches zero. S01's higher-low exit rarely triggers and changes nothing. S03's failed-breakout exit triggers in most trades and replaces stop-outs with earlier, smaller
  gains and losses, which leaves the average where it was.
* None of the entry refinements (S00's stabilisation wait, S02's turn signal, S03's buy zone, S04's consolidation
  wait) improves the result. S01's limit order gets a better price on the trades that fill and misses the stronger
  half.
* Taking the stop on a closing basis instead of intraday was slightly better in all five screens
  (+0.13% to +0.28% per trade), never by a margin distinguishable from zero. The prompts do not say which is
  meant.

### 6.2 Other exit rules

Each exit rule below was run as a strategy of its own: every signal of the screen in its own regime, bought at the
next open, with at most one position per stock at a time under that rule. A longer exit therefore takes fewer
trades. Each rule was also applied to five stocks drawn at random and bought at the same open, and to five drawn
from the stocks whose volatility was similar to the pick's that day (the same fifth of the universe by 60-session
volatility). This describes what happened in the sample. It is exploration, not an optimised rule: with twelve exit
rules and five screens, a few ranges exclude zero by chance alone. Five comparison stocks per trade also make this
comparison noisier than the one against the whole universe in section 6.6, so the two do not match exactly (S04 held
six months, the same 1,518 positions: +1.8% here, +2.1% there).

| Exit rule, one position per stock: mean per trade of the picks / of random stocks bought the same day | S00 oversold (control) | S01 early recovery | S02 pullback | S03 breakout | S04 earnings drift |
| :-- | --: | --: | --: | --: | --: |
| +12% / −8% | +0.4% / +0.3% | +2.0% / +1.8% | +1.6% / +1.3% | −0.2% / −0.3% | +1.3% / +1.0% |
| +15% / −10% | +0.7% / +0.7% | +2.7% / +2.3% | +2.1% / +1.8% | −0.1% / −0.3% | +2.0% / +1.7% |
| +18% / −12% | +1.2% / +1.2% | +3.2% / +2.9% | +2.6% / +2.2% | −0.1% / −0.5% | +2.5% / +2.3% |
| +24% / −16% | +2.5% / +2.6% | +4.2% / +4.1% | +3.4% / +2.7% | +0.1% / −0.7% | +3.8% / +3.5% |
| +30% / −20% | +4.1% / +4.2% | +4.9% / +5.1% | +4.1% / +3.3% | 0.0% / −0.9% | +5.0% / +4.4% |
| stop 2 × ATR, target 3 × ATR | +2.3% / +1.7% | +2.5% / +2.9% | +1.1% / +0.9% | −0.2% / −0.5% | +1.2% / +1.0% |
| stop 3 × ATR, target 4.5 × ATR | +3.9% / +3.5% | +4.0% / +4.5% | +2.3% / +1.6% | 0.0% / −0.5% | +2.6% / +2.3% |
| stop −8% only (no target) | +5.3% / +4.4% | +3.2% / +4.0% | +3.6% / +3.2% | +0.1% / −0.5% | +5.0% / +3.8% |
| target +12% only (no stop) | +5.9% / +5.7% | +5.0% / +5.0% | +4.3% / +3.2% | +1.2% / +0.3% | +3.9% / +3.4% |
| hold 21 sessions | +1.5% / +1.3% | +3.3% / +3.7% | +1.7% / +1.1% | −0.4% / −0.9% | +1.8% / +1.6% |
| hold 63 sessions | +7.7% / +7.5% | +5.4% / +6.8% | +3.6% / +3.3% | +0.3% / −1.1% | +5.5% / +4.7% |
| hold 126 sessions | +12.6% / +12.4% | +7.7% / +10.1% | +8.0% / +7.3% | +2.4% / +0.7% | +10.1% / +8.3% |

| Exit rule, one position per stock: picks minus random same-day stocks of similar volatility (95% range) | S00 oversold (control) | S01 early recovery | S02 pullback | S03 breakout | S04 earnings drift |
| :-- | --: | --: | --: | --: | --: |
| +12% / −8% | +0.1% (−0.2% to +0.6%) | +0.2% (−0.5% to +0.7%) | +0.4% (−0.1% to +1.0%) | +0.2% (−0.2% to +0.6%) | +0.2% (−0.4% to +0.8%) |
| +15% / −10% | +0.1% (−0.2% to +0.6%) | +0.1% (−0.9% to +1.0%) | +0.4% (−0.1% to +1.0%) | +0.4% (−0.1% to +0.9%) | +0.2% (−0.6% to +0.8%) |
| +18% / −12% | +0.1% (−0.3% to +0.7%) | 0.0% (−1.1% to +0.9%) | +0.5% (−0.2% to +1.1%) | +0.5% (0.0% to +1.1%) | +0.3% (−0.5% to +1.0%) |
| +24% / −16% | 0.0% (−0.6% to +1.0%) | −0.2% (−1.7% to +1.0%) | +0.7% (−0.1% to +1.6%) | +1.2% (+0.2% to +2.1%) | +0.5% (−0.7% to +1.6%) |
| +30% / −20% | +0.1% (−0.9% to +1.5%) | −0.3% (−1.8% to +0.9%) | +0.8% (−0.2% to +1.7%) | +1.4% (+0.2% to +2.6%) | +0.4% (−0.6% to +1.4%) |
| stop 2 × ATR, target 3 × ATR | +0.5% (+0.1% to +0.8%) | 0.0% (−0.6% to +0.4%) | +0.5% (0.0% to +1.0%) | +0.3% (0.0% to +0.5%) | +0.2% (−0.3% to +0.5%) |
| stop 3 × ATR, target 4.5 × ATR | +0.4% (−0.1% to +1.0%) | 0.0% (−0.8% to +0.6%) | +0.9% (+0.2% to +1.6%) | +0.5% (+0.1% to +0.9%) | +0.4% (−0.6% to +1.3%) |
| stop −8% only (no target) | +0.6% (−0.2% to +1.1%) | −0.5% (−1.6% to +0.1%) | +0.8% (−0.1% to +1.8%) | +0.8% (+0.1% to +1.6%) | +1.7% (+0.1% to +3.5%) |
| target +12% only (no stop) | +0.2% (−0.4% to +0.8%) | 0.0% (−1.0% to +0.7%) | +1.0% (+0.4% to +1.7%) | +1.0% (+0.3% to +1.7%) | +0.7% (0.0% to +1.3%) |
| hold 21 sessions | +0.3% (−0.1% to +0.7%) | 0.0% (−0.6% to +0.3%) | +0.8% (+0.2% to +1.4%) | +0.4% (0.0% to +0.9%) | +0.6% (+0.1% to +1.1%) |
| hold 63 sessions | +0.5% (−0.6% to +1.3%) | −0.6% (−2.6% to +0.5%) | +0.2% (−1.4% to +1.5%) | +1.4% (+0.6% to +2.4%) | +1.1% (+0.1% to +2.2%) |
| hold 126 sessions | +0.4% (−0.6% to +1.6%) | −1.3% (−2.7% to −0.2%) | +1.2% (−0.8% to +2.9%) | +1.9% (+0.5% to +3.6%) | +2.4% (+0.7% to +4.2%) |

* **The stop ends most trades, for picks and for random stocks alike.** With a +12% target and no stop,
  61% to 76% of the picks reached +12% within six months, against 38% to 50% with the −8% stop
  in place. The price of having no stop: 22% to 32% of those trades were at some point down 20% or more.
* **Wider brackets raise the average trade for picks and random stocks alike.** At +30% / −20% the oversold picks
  averaged +4.1% and random stocks +4.2%. The gain comes from being invested 4.9 times longer in a
  market that rose, not from the exit rule.
* **No bracket rescues the breakout screen in the calm uptrend.** Its average trade stays between
  −0.2% and +0.1% for every bracket tried, and held for six months it was
  +2.4%, range −3.1% to +7.6%, a range that includes zero. What does show is an advantage over other
  stocks that grows with the time held: +1.45% (+0.60% to +2.46%) after 63 sessions and
  +1.69% (+0.53% to +3.15%) after 126, and about the same against stocks of similar volatility. The
  breakout picks were better than the average stock bought on those days; the average stock bought on those days
  did poorly (−1.1% over 63 sessions).
* **Earnings-drift picks gain from more time.** Held for six months they averaged
  +10.1%, range +2.9% to +16.9%, which is +1.8% (+0.3% to +3.4%) more than random stocks. With
  the −8% stop and no target they averaged +5.0%, range +0.2% to +9.7%; the advantage over random stocks under that
  rule, +1.2% (−0.6% to +3.1%), is not confirmed.
* **The pullback picks were ahead of random stocks under every exit rule tried**, by 0.2 to 1.1 percentage
  points. The range excludes zero for the wider volatility-scaled bracket, for the 21-session hold and for the target
  without a stop (+1.08%, range +0.31% to +1.96%), where 24% of the trades were at some point down 20% or more.
  These trades come from the same signals under twelve exits, so the rows are one piece of evidence, not twelve,
  and a range that ends within a few tenths of a point of zero can flip with another random draw of comparison
  stocks. The lead over random stocks is that of uptrend stocks in general: against other stocks in an uptrend the
  picks were level (section 4.2).
* **No exit rule put the early-recovery picks measurably ahead.** Under the fixed brackets they were within
  0.4 points of random stocks (every range includes zero). The longer they were held, the further they fell behind
  random stocks bought on the same panic days: −2.3% (−5.9% to +0.5%) after six months, and
  −1.3% (−2.7% to −0.2%) against stocks of similar volatility.
* **A bracket scaled to each stock's own volatility helped the oversold screen.** With the stop at twice the 14-day
  average true range (kept between 4% and 30%) and the target at one and a half times the stop, the oversold picks
  averaged
  +2.3%, range +0.2% to +5.7% per trade over 14 sessions, against +0.4% over 11 sessions with the fixed
  bracket. Most of that gain is not specific to the picks: random stocks under the same rule averaged +1.7%.
  The picks' advantage under this rule is +0.61% (+0.10% to +0.94%), or +0.46% (+0.15% to +0.85%) against stocks of similar
  volatility. For the four new screens this bracket changed the average trade by less than half a percentage point. It is one
  in-sample observation among many and would need to be tested forward before it is relied on.

Holding the entries fixed instead (the simple version's trades, with each exit rule applied to those same trades)
is not used here, because it stacks several positions in one stock under the longer exits: a stock that is stopped
out is often bought again a few days later, and 48% of the oversold screen's trades are such re-entries. Held fixed,
the same entries show +5.1% instead of +2.3% for the volatility-scaled bracket and +20.0% instead of
+7.7% for a 63-session hold. That table is kept as `results/tables/exit_study_fixed.csv`.

The full table for each screen is in appendix E.

### 6.3 Scorecards and ranking

Every prompt adds a 0 to 6 point technical scorecard and uses it, with the fundamental score, to rank the final
picks. If the scorecards worked, trades with more points would have done better.

| Screen (own regime) | Scores seen | Change in edge per extra point (95% range) | Share of resamples with no rise | Edge at the lowest score | Edge at the highest score |
| :-- | --: | --: | --: | --: | --: |
| S00 oversold (control) | 0 to 4 | +0.15% (−0.09% to +0.42%) | 0.098 | −0.20% (n = 4,452) | +1.13% (n = 98) |
| S01 early recovery | 0 to 5 | +0.07% (−0.20% to +0.33%) | 0.24 | −1.80% (n = 127) | −2.80% (n = 42) |
| S02 pullback | 1 to 6 | −0.13% (−0.51% to +0.26%) | 0.73 | +0.63% (n = 74) | +0.05% (n = 206) |
| S03 breakout | 0 to 6 | +0.10% (−0.22% to +0.39%) | 0.24 | −8.78% (n = 9) | +0.17% (n = 648) |
| S04 earnings drift | 0 to 5 | −0.08% (−0.42% to +0.21%) | 0.71 | −4.12% (n = 14) | −0.10% (n = 250) |

In none of the five did a higher score go with a measurably better result: the change per point ranged from
−0.13% to +0.15% and every range includes zero. Of the 24 individual items, 2 had a one-sided p
below 0.05 in their favour and 2 against, and only 2 (both against) have a 95% range that excludes zero: about
what chance alone produces. Several items are awarded to nearly every pick and cannot rank anything.

Each prompt then ranks the passers with a weighted composite and writes its report on the first-ranked stock. An
approximation of that composite was rebuilt from the inputs that exist in the data (the technical scorecard, five
quality items, EV/EBITDA against its own history, Zacks Rank and estimate revisions, days to the next earnings date,
momentum, and for S04 the size and age of the surprise); the analyst-target component, 10% to 20% of the weight, is
missing. Buying only the first-ranked passer of each session did not measurably beat buying one passer at random
(for S00 and S03 it was ahead on the point estimate, within the noise), and for S01 and S02 the first-ranked stock did
worse than the day's average passer:

| Screen (own regime) | Sessions with a passer | Passers per such session (mean) | Mean per trade: prompt's ranking / technical score / at random | Top 1 by the prompt's ranking weights: edge over the universe | Same picks minus the average passer of the day | Top 1 by technical score: edge over the universe | Same picks minus the average passer of the day | 1 passer picked at random: edge over the universe |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | 201 | 177 | +2.26% / +2.36% / +1.97% | +0.65% (−1.53% to +2.12%) | +0.34% (−2.05% to +1.95%); p 0.35 | +1.12% (−0.28% to +2.22%) | +1.03% (−0.60% to +2.42%); p 0.093 | +0.57% (± 0.40 between draws) |
| S01 early recovery | 221 | 83 | +0.86% / +2.07% / +1.79% | −0.36% (−2.61% to +1.06%) | −0.82% (−1.65% to −0.03%); p 0.98 | +0.76% (−0.96% to +1.87%) | +0.35% (−0.43% to +1.20%); p 0.17 | +0.37% (± 0.65 between draws) |
| S02 pullback | 1,528 | 11 | +0.30% / +0.43% / +1.03% | −0.35% (−1.21% to +0.47%) | −0.85% (−1.48% to −0.27%); p > 0.99 | −0.36% (−1.03% to +0.35%) | −0.79% (−1.35% to −0.21%); p > 0.99 | +0.34% (± 0.17 between draws) |
| S03 breakout | 796 | 75 | +0.71% / −0.76% / +0.10% | +0.74% (−0.34% to +1.92%) | +0.27% (−1.03% to +1.65%); p 0.34 | −0.67% (−1.50% to +0.18%) | −1.03% (−2.03% to −0.08%); p 0.98 | +0.25% (± 0.37 between draws) |
| S04 earnings drift | 581 | 11 | +0.23% / +0.52% / +1.06% | −0.39% (−1.36% to +0.52%) | −0.52% (−1.26% to +0.26%); p 0.90 | −0.09% (−1.34% to +1.10%) | −0.02% (−0.79% to +0.80%); p 0.52 | +0.23% (± 0.41 between draws) |

The first three by the same ranking:

| Screen (own regime) | Sessions with a passer | Passers per such session (mean) | Mean per trade: prompt's ranking / technical score / at random | Top 3 by the prompt's ranking weights: edge over the universe | Same picks minus the average passer of the day | Top 3 by technical score: edge over the universe | Same picks minus the average passer of the day | 3 passers picked at random: edge over the universe |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | 201 | 177 | +1.38% / +1.16% / +1.85% | +0.30% (−0.56% to +1.18%) | +0.17% (−0.96% to +1.38%); p 0.34 | +0.09% (−1.11% to +0.81%) | −0.03% (−1.45% to +0.90%); p 0.48 | +0.55% (± 0.32 between draws) |
| S01 early recovery | 221 | 83 | +1.94% / +1.90% / +1.74% | +0.95% (−1.32% to +2.32%) | +0.36% (−0.32% to +0.93%); p 0.11 | +0.60% (−0.67% to +1.71%) | +0.12% (−0.44% to +1.07%); p 0.31 | +0.37% (± 0.36 between draws) |
| S02 pullback | 1,528 | 11 | +0.95% / +0.80% / +1.14% | +0.22% (−0.40% to +0.90%) | −0.17% (−0.44% to +0.10%); p 0.89 | +0.03% (−0.55% to +0.65%) | −0.43% (−0.72% to −0.12%); p 0.99 | +0.35% (± 0.13 between draws) |
| S03 breakout | 796 | 75 | +0.46% / −0.13% / +0.10% | +0.53% (−0.17% to +1.40%) | +0.24% (−0.57% to +1.19%); p 0.28 | +0.06% (−0.77% to +0.90%) | −0.26% (−1.00% to +0.48%); p 0.75 | +0.25% (± 0.23 between draws) |
| S04 earnings drift | 581 | 11 | +0.52% / +0.60% / +1.13% | −0.20% (−1.11% to +0.65%) | −0.40% (−1.04% to +0.24%); p 0.90 | −0.10% (−0.95% to +0.72%) | −0.22% (−0.69% to +0.27%); p 0.82 | +0.29% (± 0.24 between draws) |

These rows rest on 133 to 1,585 trades each. They say that the rebuilt part of the ranking does not find the best
of the passers; they cannot say what the missing analyst-target component or the model's own judgment would add.

The closest emulation of the stock a complete prompt writes up is the first-ranked name among the passers that also
clear the rebuilt fundamental gates (a value that cannot be rebuilt counts as a pass). Only sessions with at least
one such name count, so these rows hold 81 to 218 trades each:

| Screen (own regime) | Sessions with a passer | Passers per such session (mean) | Mean per trade: prompt's ranking / technical score / at random | Top 1 by the prompt's ranking weights: edge over the universe | Same picks minus the average passer of the day | Top 1 by technical score: edge over the universe | Same picks minus the average passer of the day | 1 passer picked at random: edge over the universe |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | 172 | 14 | +2.21% / +1.65% / +1.66% | +0.98% (−1.81% to +3.26%) | +0.64% (−0.69% to +2.36%); p 0.14 | +0.46% (−2.04% to +2.18%) | +0.10% (−0.94% to +1.56%); p 0.42 | +0.48% (± 0.51 between draws) |
| S01 early recovery | 180 | 6 | −0.42% / +1.55% / +1.91% | −1.38% (−2.90% to +0.95%) | −2.42% (−3.99% to −0.03%); p 0.98 | +0.72% (−1.18% to +2.57%) | −0.46% (−2.36% to +1.94%); p 0.72 | +0.82% (± 0.57 between draws) |
| S02 pullback | 570 | 2 | −0.64% / −0.68% / −0.12% | −1.95% (−3.15% to −0.83%) | −0.64% (−1.42% to +0.15%); p 0.95 | −1.90% (−3.20% to −0.76%) | −0.65% (−1.45% to +0.12%); p 0.95 | −1.48% (± 0.26 between draws) |
| S03 breakout | 708 | 3 | −0.03% / +0.32% / +0.43% | −0.22% (−1.38% to +1.10%) | −0.22% (−1.09% to +0.76%); p 0.69 | +0.06% (−1.11% to +1.25%) | +0.21% (−0.67% to +1.07%); p 0.32 | +0.39% (± 0.26 between draws) |
| S04 earnings drift | 229 | 2 | +2.19% / +2.60% / +2.31% | +1.46% (−0.27% to +3.32%) | −0.80% (−1.56% to +0.01%); p 0.97 | +1.84% (−0.09% to +3.89%) | −0.51% (−1.20% to +0.22%); p 0.91 | +1.70% (± 0.38 between draws) |

In S02 most of the shortfall comes from the gates themselves: a full passer picked at random trailed any stock by
1.5 points (section 6.4). In S01 it comes from the ranking: a full passer picked at random was ahead of any
stock, the first-ranked one behind. S04's first-ranked full passer made +2.19% per trade over 81 trades, but a
full passer picked at random did at least as well (+2.31%).

### 6.4 The funnel and the "Soft Pass" fallback

| Screen (own regime) | Sessions | Stocks in the universe | Pass the technical hard gates (median per session) | After the technical exclusions | After the fundamental hard gates that can be rebuilt (unknown = pass / fail) | Sessions with no technical passer | Sessions with nothing left after the fundamental gates (pass / fail) | Sessions with fewer than 3 left (pass / fail) |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | 230 | 1,919 | 73 | 54 | 3 / 2 | 13% | 25% / 28% | 47% / 53% |
| S01 early recovery | 230 | 1,919 | 92 | 36 | 3 / 2 | 4% | 22% / 27% | 47% / 54% |
| S02 pullback | 1,617 | 1,927 | 89 | 8 | 0 / 0 | 6% | 65% / 71% | 95% / 97% |
| S03 breakout | 796 | 1,937 | 89 | 68 | 3 / 2 | 0% | 11% / 19% | 49% / 68% |
| S04 earnings drift | 738 | 1,985 | 4 | 3 | 0 / 0 | 21% | 69% / 74% | 93% / 95% |

![Share of sessions on which no stock passes the technical module and the fundamental hard gates](results/figures/fig7_empty_screen.png)

The technical modules alone find plenty of candidates (except S04, which depends on the earnings calendar). The
fundamental hard gates then remove 93% to 97% of them (93% to 96% if a value that cannot be
rebuilt counts as a pass). The analyst-target and broker-rating gates, which could not be rebuilt, would remove more.
Two consequences:

* For S02 and S04 the complete prompt has nothing to show on most days. The prompts say that an empty table is
  information, and in the next sentence tell the model to list the three nearest misses and write the full report,
  with entry, target and stop, on the nearest one (a "Soft Pass"). In practice the model will be writing flagged
  Soft Pass reports most of the time, so the hard gates decide the label, not whether a report with an entry and a
  stop is written.
* Whether the names that do pass everything are better is not consistent:

| Screen (own regime) | Stocks traded | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| S00 oversold (control) | technical module only | 16,973 | 43.3% | +0.39% | +0.10% (−0.22% to +0.70%) | 0.29 |
|  | technical + modelled Tier 1 (unknown = fail) | 1,009 | 42.4% | +0.02% | +0.17% |  |
|  | technical + modelled Tier 1 (unknown = pass) | 1,252 | 43.2% | +0.23% | +0.33% (−0.49% to +1.26%) | 0.17 |
| S01 early recovery | technical module only | 5,225 | 49.9% | +2.05% | +0.29% (−0.69% to +1.08%) | 0.24 |
|  | technical + modelled Tier 1 (unknown = fail) | 276 | 41.3% | +0.11% | −0.83% (−2.54% to +1.63%) | 0.76 |
|  | technical + modelled Tier 1 (unknown = pass) | 340 | 43.2% | +0.53% | −0.38% (−1.80% to +1.27%) | 0.67 |
| S02 pullback | technical module only | 3,865 | 47.5% | +1.58% | +0.33% (−0.15% to +0.88%) | 0.098 |
|  | technical + modelled Tier 1 (unknown = fail) | 139 | 41.0% | −0.15% | −1.56% (−2.99% to −0.34%) | 0.99 |
|  | technical + modelled Tier 1 (unknown = pass) | 197 | 41.6% | +0.04% | −1.51% (−2.72% to −0.46%) | > 0.99 |
| S03 breakout | technical module only | 9,932 | 37.1% | −0.09% | +0.32% (−0.10% to +0.73%) | 0.070 |
|  | technical + modelled Tier 1 (unknown = fail) | 291 | 41.6% | +1.08% | +0.89% (−0.48% to +1.91%) | 0.094 |
|  | technical + modelled Tier 1 (unknown = pass) | 426 | 41.5% | +0.96% | +0.72% (−0.42% to +1.63%) | 0.097 |
| S04 earnings drift | technical module only | 1,730 | 46.4% | +1.26% | +0.28% (−0.24% to +0.75%) | 0.15 |
|  | technical + modelled Tier 1 (unknown = fail) | 96 | 58.3% | +3.76% | +2.91% (+1.42% to +4.38%) | < 0.001 |
|  | technical + modelled Tier 1 (unknown = pass) | 124 | 52.4% | +2.52% | +1.75% (+0.27% to +3.16%) | 0.008 |

  The full passers' edge over any stock has a range above zero in S04 and below zero in S02. In S03 and S00 they did
  somewhat better than the technical module alone and in S01 somewhat worse, none of these three confirmed. The rows
  rest on 96 to 1,252 trades each.

### 6.5 The fundamental rules one at a time

For each trade of the technical module the fundamental rules were evaluated from the financial statements and
estimates known at the time, and the trades that pass a rule were compared with those that fail it (tables per
screen in appendix C).

* Of the 31 hard-gate and screen combinations, the passers were ahead with a one-sided p below 0.05 in
  5 and behind in 2; about 2 of each would be expected by chance. No hard gate points the same way in all
  five screens.
* The scored (Tier 2) items do slightly better: 9 of 48 ahead, 1 behind. Two of them point the same way in
  every screen: a positive three-year price return (+0.32% to +1.24%) and an FY1 consensus revised up
  over the last 13 weeks (+0.14% to +0.46%). Both are momentum measures.
* So the fundamental data carries a little information, mostly of the momentum kind, and none of it justifies a hard
  gate that empties the list.

### 6.6 Holding the picks without a bracket

If the bracket is dropped and each pick is simply held, the picture changes for two of the screens.

![Return of the picks minus all stocks bought the same day, by holding period](results/figures/fig6_drift.png)

| Screen | Held | Positions | Picks | Share up | Any stock, same day | Picks minus any stock (95% range) | p | Picks minus stocks of the same volatility (95% range) | Picks minus index (95% range) | Best 1% of the set, edge: picks / random stocks bought the same days | Other 99%, edge: picks / random stocks |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | 1 month | 9,593 | +1.6% | 59% | +1.3% | +0.3% (0.0% to +0.7%) | 0.041 | +0.3% (−0.2% to +0.7%) | −0.4% (−3.7% to +1.9%) | +48% / +49% | −0.2% / −0.5% |
|  | 3 months | 8,157 | +7.8% | 65% | +7.6% | +0.2% (−1.0% to +1.2%) | 0.33 | +0.2% (−0.8% to +1.0%) | −0.2% (−3.4% to +2.1%) | +92% / +109% | −0.7% / −1.1% |
|  | 6 months | 7,258 | +12.7% | 65% | +12.5% | +0.2% (−1.3% to +1.7%) | 0.34 | +0.4% (−0.7% to +1.6%) | −2.2% (−6.8% to +1.3%) | +167% / +192% | −1.5% / −2.0% |
| S01 early recovery | 1 month | 4,807 | +3.4% | 64% | +3.9% | −0.4% (−1.6% to +0.3%) | 0.89 | 0.0% (−0.8% to +0.4%) | −0.5% (−1.8% to +0.7%) | +50% / +57% | −0.9% / −0.6% |
|  | 3 months | 4,394 | +5.5% | 61% | +6.9% | −1.4% (−4.2% to +0.3%) | 0.94 | −0.6% (−2.5% to +0.5%) | −0.6% (−3.4% to +2.4%) | +78% / +120% | −2.2% / −1.3% |
|  | 6 months | 3,775 | +7.8% | 60% | +10.4% | −2.6% (−6.7% to +0.3%) | 0.96 | −1.2% (−2.6% to −0.1%) | −3.7% (−7.1% to −1.2%) | +118% / +203% | −3.8% / −2.0% |
| S02 pullback | 1 month | 3,964 | +1.8% | 56% | +1.2% | +0.6% (+0.1% to +1.1%) | 0.015 | +0.6% (+0.1% to +1.2%) | +0.4% (−0.7% to +1.5%) | +45% / +52% | +0.1% / −0.5% |
|  | 3 months | 3,401 | +3.7% | 55% | +3.3% | +0.4% (−0.8% to +1.6%) | 0.26 | +0.5% (−0.5% to +1.6%) | −0.3% (−2.1% to +1.7%) | +77% / +101% | −0.4% / −1.0% |
|  | 6 months | 3,217 | +8.1% | 60% | +7.1% | +1.0% (−1.6% to +3.0%) | 0.20 | +1.2% (−0.6% to +2.8%) | −0.8% (−2.9% to +1.4%) | +126% / +151% | −0.3% / −1.6% |
| S03 breakout | 1 month | 10,330 | −0.3% | 50% | −0.8% | +0.5% (+0.1% to +1.1%) | 0.008 | +0.5% (+0.1% to +0.9%) | −0.5% (−1.2% to +0.4%) | +55% / +52% | 0.0% / −0.5% |
|  | 3 months | 8,215 | +0.4% | 50% | −0.9% | +1.4% (+0.5% to +2.4%) | < 0.001 | +1.4% (+0.6% to +2.4%) | −1.4% (−3.3% to +0.8%) | +108% / +100% | +0.3% / −1.0% |
|  | 6 months | 6,927 | +2.5% | 51% | +0.7% | +1.8% (+0.6% to +3.3%) | < 0.001 | +1.8% (+0.7% to +3.2%) | −2.2% (−5.1% to +1.5%) | +157% / +154% | +0.2% / −1.6% |
| S04 earnings drift | 1 month | 1,664 | +1.9% | 58% | +1.4% | +0.6% (0.0% to +1.1%) | 0.028 | +0.4% (−0.1% to +0.9%) | +0.4% (−0.8% to +1.6%) | +46% / +56% | +0.1% / −0.6% |
|  | 3 months | 1,645 | +5.6% | 58% | +4.4% | +1.1% (+0.1% to +2.2%) | 0.015 | +1.0% (−0.1% to +2.1%) | +1.2% (−0.7% to +3.1%) | +100% / +104% | +0.1% / −1.0% |
|  | 6 months | 1,518 | +10.2% | 60% | +8.1% | +2.1% (+0.6% to +3.6%) | 0.003 | +1.7% (+0.2% to +3.4%) | +1.7% (−2.0% to +5.4%) | +172% / +165% | +0.3% / −1.8% |

Positions here are one per stock for the whole holding period; at three and six months there are fewer of them than
bracket trades. Returns in this table, like the "Held 126 sessions" column in section 3, are before the 0.10%
round-trip cost; the exit study in section 6.2 and appendix E deducts it, which is why the same 1,518 S04 positions
show +10.1% there and +10.2% here. Against the index, which bears no cost, the net figures are 0.1 point lower
than shown. The last two columns compare like with like. A few very large winners lift any set of stocks, so
the best 1% of the picks and the other 99% are each set against the same statistic for random stocks bought on the
same days (200 random draws): the average edge over any stock of the best 1%, and of the other 99%.

* **Breakout and earnings-drift picks keep drifting ahead** of the average stock for at least six months. This is
  the well-documented momentum and post-earnings drift, and it shows up here even in liquid large caps. It is not
  carried by a few outliers: random stocks bought on the same days have best 1% just as large, and without them they
  trail the average stock by 1.6 and 1.8 points, while the picks without theirs are +0.2% and
  +0.3% against it. The like-for-like advantage stays at about 1.8 and 2.1 points.
* **The bracket gives most of that up, through its stop as well as its target.** In the exit study (section 6.2),
  held six months the breakout picks were +1.69% (+0.53% to +3.15%) ahead of random stocks bought the same
  day; with a +12% target and no stop +0.87%, with a −8% stop and no target +0.59%, and with the
  prompt's +15% / −10% bracket +0.24%. For the earnings-drift picks the same four figures are +1.80%,
  +0.58%, +1.24% and +0.23%. Neither exit alone keeps the whole advantage, and the ranges of
  these rows overlap.
* **Pullback picks were ahead of the average stock after a month** (+0.6%, range +0.1% to +1.1%; exploratory). The estimate stays positive and is larger after six months (+1.0%, range −1.6% to +3.0%), but the
  ranges widen and include zero, so the data do not say whether a bracket or a longer hold suits this screen better.
* **Oversold picks are slightly ahead at every horizon** (+0.2% to +0.3%), not by a margin the data confirm, **and
  early-recovery picks fall behind** (−0.4% to −2.6%), also not confirmed against any stock.
* None of the five beat the S&P 500 over the same holding periods by a margin the data can confirm. A market-cap
  weighted index did better than the average stock in these years, and that works against any equal-weighted
  selection.

## 7. How robust is this?

**Weighting.** A few busy days can dominate a per-trade average, so the selection edge was recomputed giving each
signal day, each signal month, and each trade with a cap of 100 per month the same weight.

| Screen (own regime) | Equal weight on | Picks: target hit / mean | Any stock, same day: target hit / mean | Selection edge (95% range) |
| :-- | :-- | --: | --: | --: |
| S00 oversold (control) | each trade | 43.3% / +0.39% | 42.3% / +0.29% | +0.10% (−0.22% to +0.70%) |
|  | each signal day | 47.9% / +1.66% | 47.1% / +1.49% | +0.17% (−0.70% to +0.86%) |
|  | each signal month | 52.0% / +2.51% | 51.7% / +2.45% | +0.07% |
|  | each trade, at most 100 per month |  |  | +0.36% (−0.36% to +0.90%) |
| S01 early recovery | each trade | 49.9% / +2.05% | 48.0% / +1.76% | +0.29% (−0.69% to +1.08%) |
|  | each signal day | 47.0% / +1.47% | 46.3% / +1.34% | +0.13% (−0.93% to +1.14%) |
|  | each signal month | 43.5% / +0.79% | 44.2% / +0.90% | −0.11% |
|  | each trade, at most 100 per month |  |  | +0.23% (−0.86% to +1.12%) |
| S02 pullback | each trade | 47.5% / +1.58% | 45.2% / +1.25% | +0.33% (−0.15% to +0.88%) |
|  | each signal day | 44.1% / +0.95% | 42.4% / +0.69% | +0.26% (−0.26% to +0.86%) |
|  | each signal month | 47.2% / +1.56% | 44.1% / +1.03% | +0.53% |
|  | each trade, at most 100 per month |  |  | +0.42% (−0.03% to +0.91%) |
| S03 breakout | each trade | 37.1% / −0.09% | 35.6% / −0.41% | +0.32% (−0.10% to +0.73%) |
|  | each signal day | 38.9% / +0.26% | 36.6% / −0.14% | +0.40% (−0.05% to +0.90%) |
|  | each signal month | 35.9% / −0.39% | 34.6% / −0.66% | +0.27% |
|  | each trade, at most 100 per month |  |  | +0.22% (−0.13% to +0.56%) |
| S04 earnings drift | each trade | 46.4% / +1.26% | 43.8% / +0.98% | +0.28% (−0.24% to +0.75%) |
|  | each signal day | 46.4% / +1.20% | 42.9% / +0.77% | +0.42% (−0.73% to +1.50%) |
|  | each signal month | 46.8% / +1.38% | 41.8% / +0.55% | +0.83% |
|  | each trade, at most 100 per month |  |  | +0.28% (−0.24% to +0.75%) |

No weighting turns any screen's advantage into a confirmed one. One estimate turns negative: S01's when each signal
month counts once (−0.11%).

**Concentration.**

| Screen (own regime) | Trades | Stocks | Signal days | Signal months | Effective months | Share of trades in the 3 busiest months | Busiest year | Trades opened within 5 sessions of the same stock's previous exit |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | 16,973 | 2,469 | 188 | 24 | 6.0 | 53% | 2020: 44% of trades, 16% of signal days | 48% |
| S01 early recovery | 5,225 | 2,040 | 207 | 23 | 9.7 | 46% | 2022: 63% of trades, 58% of signal days | 7% |
| S02 pullback | 3,865 | 1,825 | 1,081 | 86 | 52.4 | 12% | 2021: 23% of trades, 19% of signal days | 7% |
| S03 breakout | 9,932 | 2,676 | 789 | 55 | 41.1 | 14% | 2024: 27% of trades, 25% of signal days | 16% |
| S04 earnings drift | 1,730 | 991 | 230 | 51 | 28.7 | 17% | 2021: 18% of trades, 18% of signal days | 5% |

**Year by year.** The picks beat the same-day universe in 4 of 7 years for S01, 5 of 9 for S02,
7 of 9 for S03, 5 of 7 for S04 and 5 of 7 for S00 (tables in appendix B).

**The last 18 months.** A separate look at the most recent period, which is closest to what you will have seen
live:

| Screen | Sessions | Count | Trades | Target hit | Mean per trade | Any stock, same day: hit / mean | Selection edge (95% range) | Held 3 months, no bracket: picks vs any stock |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: |
| S00 oversold (control) | its own regime | 27 | 2,484 | 63.2% | +4.70% | 58.9% / +4.02% | +0.68% (no range: 2 independent months) | +17.5% (80% up) vs +17.4% |
|  | all sessions | 374 | 7,710 | 46.7% | +1.34% | 46.2% / +1.41% | −0.07% (−0.95% to +0.43%) | +5.6% (58% up) vs +6.7% |
| S01 early recovery | its own regime | 27 | 1,369 | 64.9% | +5.32% | 60.3% / +4.50% | +0.82% (no range: 2 independent months) | +13.0% (77% up) vs +14.7% |
|  | all sessions | 374 | 6,032 | 42.0% | +0.43% | 43.3% / +0.86% | −0.43% (−1.28% to +0.11%) | +2.9% (55% up) vs +4.3% |
| S02 pullback | its own regime | 319 | 848 | 46.7% | +1.52% | 43.6% / +0.88% | +0.63% (−0.60% to +1.54%) | +3.2% (49% up) vs +1.8% |
|  | all sessions | 374 | 893 | 47.4% | +1.61% | 44.0% / +0.95% | +0.66% (−0.62% to +1.66%) | +4.1% (51% up) vs +2.4% |
| S03 breakout | its own regime | 192 | 3,452 | 39.4% | +0.36% | 35.9% / −0.40% | +0.76% (−0.29% to +1.50%) | +3.4% (53% up) vs +1.1% |
|  | all sessions | 374 | 4,529 | 40.6% | +0.72% | 38.8% / +0.37% | +0.36% (−0.53% to +1.00%) | +4.3% (55% up) vs +2.6% |
| S04 earnings drift | its own regime | 174 | 435 | 49.2% | +1.70% | 45.1% / +1.27% | +0.43% (−1.18% to +1.43%) | +5.9% (55% up) vs +5.4% |
|  | all sessions | 374 | 576 | 47.7% | +1.45% | 42.5% / +0.73% | +0.72% (−0.16% to +1.44%) | +5.6% (55% up) vs +4.9% |

For S00 and S01 the last 18 months contain two panic episodes (March to April 2025 and March to April 2026). They
behave like about two independent months, so no range is given, and these two rows say little either way.

**Is each prompt better in its own regime than elsewhere?**

| Screen | Measure | In its own regime | On all other sessions | Own minus other (95% range) | Share of resamples in which its own regime was not better |
| :-- | :-- | --: | --: | --: | --: |
| S00 oversold (control) | Mean return per trade | +0.39% (n = 16,973) | +0.42% (n = 25,411) | −0.02% (−2.64% to +4.14%) | 0.43 |
| S00 oversold (control) | Excess over the same-day universe | +0.10% (n = 16,973) | −0.12% (n = 25,411) | +0.22% (−0.23% to +0.91%) | 0.17 |
| S00 oversold (control) | Target-hit rate | 43.3% (n = 16,973) | 42.1% (n = 25,411) | +1.2 (−10.8 to +20.5) | 0.36 |
| S00 oversold (control) | Target-hit rate minus the universe's | +1.1 (n = 16,973) | +0.2 (n = 25,411) | +0.8 (−1.3 to +4.2) | 0.22 |
| S01 early recovery | Mean return per trade | +2.05% (n = 5,225) | +0.43% (n = 24,078) | +1.61% (−1.29% to +4.71%) | 0.12 |
| S01 early recovery | Excess over the same-day universe | +0.29% (n = 5,225) | −0.23% (n = 24,078) | +0.52% (−0.34% to +1.27%) | 0.099 |
| S01 early recovery | Target-hit rate | 49.9% (n = 5,225) | 41.9% (n = 24,078) | +8.0 (−5.8 to +22.3) | 0.11 |
| S01 early recovery | Target-hit rate minus the universe's | +1.9 (n = 5,225) | −0.4 (n = 24,078) | +2.3 (−1.8 to +5.7) | 0.11 |
| S02 pullback | Mean return per trade | +1.58% (n = 3,865) | +0.74% (n = 837) | +0.85% (−1.75% to +2.71%) | 0.25 |
| S02 pullback | Excess over the same-day universe | +0.33% (n = 3,865) | +0.19% (n = 837) | +0.15% (−1.10% to +1.00%) | 0.40 |
| S02 pullback | Target-hit rate | 47.5% (n = 3,865) | 44.0% (n = 837) | +3.5 (−9.0 to +12.5) | 0.29 |
| S02 pullback | Target-hit rate minus the universe's | +2.3 (n = 3,865) | +1.7 (n = 837) | +0.6 (−5.8 to +4.8) | 0.43 |
| S03 breakout | Mean return per trade | −0.09% (n = 9,932) | +1.30% (n = 11,432) | −1.39% (−3.31% to +0.30%) | 0.94 |
| S03 breakout | Excess over the same-day universe | +0.32% (n = 9,932) | −0.47% (n = 11,432) | +0.79% (−0.14% to +1.57%) | 0.051 |
| S03 breakout | Target-hit rate | 37.1% (n = 9,932) | 41.6% (n = 11,432) | −4.5 (−11.7 to +2.2) | 0.90 |
| S03 breakout | Target-hit rate minus the universe's | +1.6 (n = 9,932) | −2.0 (n = 11,432) | +3.5 (+0.3 to +6.3) | 0.013 |
| S04 earnings drift | Mean return per trade | +1.26% (n = 1,730) | +0.56% (n = 841) | +0.70% (−0.19% to +1.55%) | 0.067 |
| S04 earnings drift | Excess over the same-day universe | +0.28% (n = 1,730) | +0.11% (n = 841) | +0.17% (−0.76% to +0.96%) | 0.35 |
| S04 earnings drift | Target-hit rate | 46.4% (n = 1,730) | 42.7% (n = 841) | +3.7 (−0.7 to +7.8) | 0.050 |
| S04 earnings drift | Target-hit rate minus the universe's | +2.5 (n = 1,730) | +1.3 (n = 841) | +1.2 (−3.2 to +5.1) | 0.29 |

In absolute terms S01 and S02 did better in their own regimes than outside them and S04 better in earnings season,
none by a confirmed margin. S03 is the exception: its advantage over any stock is in its own regime, and its absolute
results are better outside it taken together (though not in the quiet downtrend, section 4.3).

**The four new prompts taken together** (their signals resampled jointly):

| Measure | Weighting of the four screens | Trades | Estimate | 95% range | p |
| :-- | :-- | --: | --: | --: | --: |
| Selection edge per trade | equal weight per scenario | 20,752 | +0.30% | −0.06% to +0.64% | 0.054 |
| Selection edge per trade | pooled per trade | 20,752 | +0.31% | −0.06% to +0.65% | 0.049 |
| Target-hit rate minus the universe's (points) | equal weight per scenario | 20,752 | +2.1 | +0.3 to +3.6 | 0.009 |
| Target-hit rate minus the universe's (points) | pooled per trade | 20,752 | +1.9 | +0.2 to +3.4 | 0.013 |
| Stop-out rate minus the universe's (points) | equal weight per scenario | 20,752 | −0.8 | −2.4 to +0.9 |  |
| Stop-out rate minus the universe's (points) | pooled per trade | 20,752 | −0.9 | −2.4 to +0.7 |  |
| Share ended by the time limit or delisting, minus the universe's (points) | equal weight per scenario | 20,752 | −1.3 | −1.7 to −0.8 |  |
| Share ended by the time limit or delisting, minus the universe's (points) | pooled per trade | 20,752 | −1.0 | −1.4 to −0.6 |  |

**Dividends.** Signals and trades use prices with dividends reinvested. With plain prices the trades change a little.
The edges of S02 to S04 rise by about 0.1 point, probably because their picks pay less dividend than the average
stock, so the price-only run flatters them (S03 reaches p = 0.029, 0.12 after adjusting for the four
planned tests of the new prompts). The conclusions do not change:

| Screen (own regime) | Trades: dividends reinvested / price only | Target hit | Mean per trade | Selection edge | p |
| :-- | --: | --: | --: | --: | --: |
| S00 oversold (control) | 16,973 / 17,304 | 43.3% / 42.8% | +0.39% / +0.31% | +0.10% / +0.10% | 0.29 / 0.28 |
| S01 early recovery | 5,225 / 5,317 | 49.9% / 48.8% | +2.05% / +1.82% | +0.29% / +0.27% | 0.24 / 0.26 |
| S02 pullback | 3,865 / 3,758 | 47.5% / 46.6% | +1.58% / +1.44% | +0.33% / +0.41% | 0.098 / 0.052 |
| S03 breakout | 9,932 / 9,469 | 37.1% / 36.5% | −0.09% / −0.34% | +0.32% / +0.42% | 0.070 / 0.029 |
| S04 earnings drift | 1,730 / 1,732 | 46.4% / 45.8% | +1.26% / +1.14% | +0.28% / +0.40% | 0.15 / 0.068 |

Special and liquidating distributions are included only where the vendor's dividend table records them. At least one
is missing: a large cash distribution in January 2026 shows up as a loss of 85% in one S03 trade (the worst trade of
all five screens) and in the baseline trades open in that stock on that day. It is one trade of 9,932: had it simply
been stopped out at −10%, S03's overall average would be less than 0.01 point higher, the S03 own-regime row of the
last-18-months table above about 0.02 point higher, and its signal year (2025) in appendix B about
0.04 point higher.

**Other checks**, all in appendix A: counting every signal day instead of one position per stock; a five-session
cooling-off after a stop; signals from October 2019 only, the period for which stocks that were later delisted are
fully represented; costs of 0.30% instead of 0.10%; resolving same-day stop-and-target bars in favour of the
target; a baseline of stocks with the same volatility; the other reading of the regime table. None changes a
conclusion about the selection edge. The largest effects: S02's edge falls to +0.03% when every signal day is
counted, and to +0.06% against a baseline of uptrend stocks (section 4.2). Measured against stocks of the same
volatility, S03's edge rises to +0.47% (−0.01% to +0.93%) (p 0.028), the nearest any check comes to
confirming an advantage, but it is one check among many and its range still includes zero. The control's average
trade turns slightly negative for signals from October 2019 (−0.28%) and under the other reading of the regime
table (−0.36%).

**The years before the main window.** The years 2014 to February 2018 give a check outside the main window, though
only for stocks still listed around 2020, which flatters picks and universe alike; S04 cannot be run before 2020.
There the selection edges were −0.27% (S00), −0.26% (S01), +0.08% (S02) and +0.26% (S03), none
confirmed: the ranges of S02 and S03 include zero, and S00 and S01 rest on too few independent months for a range
(appendix A). Held six months, the breakout picks were +0.5% (−0.9% to +2.0%) ahead of any stock there,
against +1.8% in the main window, so the drift behind recommendation 5 in section 1 was weaker there and not
confirmed.

**Engine checks.** The simulator, the indicators and each screen were re-implemented independently and compared
trade by trade; the differences found were fixed before the final run (details in `METHODOLOGY.md`, section 9).

## 8. What this back-test cannot tell you

* **It tests rules, not the model.** The prompts are instructions to a language model that reads live data, forms a
  view and writes a recommendation. This back-test replays only the parts that can be written as code. The model's
  reading of news, its "existential risk" exclusion, its choice among candidates and its own arithmetic errors are
  outside it.
* **Parts of the prompts could not be rebuilt.** Analyst price-target upside and the broker-rating gate have no
  free historical source. Company guidance, 13F and insider buying, and "three or more analysts raised estimates"
  are not available historically; the scorecard points that depend on them are zero for every stock. London-listed
  stocks are not covered.
* **Several rules had to be interpreted.** "The pullback" and "a base" are not defined in the prompts. "Higher low"
  is defined only through a "pullback low" and a "capitulation low" that are not. The oversold prompt asks for a
  stabilisation confirmation before entry but gives only examples, and "above-average volume" names no averaging
  window. The readings used are listed in `METHODOLOGY.md`, section 5; where a different reading was plausible it was
  run as well.
* **Fundamental data is approximate.** Statement items are taken as known 45 to 90 days after the period end, the
  PEG and EV/EBITDA gates use proxies built from available fields, and financial companies are identified by a
  heuristic. S04's EV/EBITDA cap, which the prompt computes with the post-report EBITDA, therefore used the previous
  quarter's figure for most signals. Results that depend on the fundamental gates carry this extra uncertainty.
* **Eight years is a short history.** It contains about six separate panic events (9 episodes as counted here)
  and one long calm bull market. A different decade could rank the regimes differently.
* **Execution is idealised.** Every signal is filled at the next open; there is no slippage beyond the 0.10%
  cost, no position sizing and no portfolio limit. When 68 stocks pass on one day, nobody buys them all.
* **Survivorship.** Stocks that were later delisted are fully represented from October 2019. Before that some are
  missing, which may flatter both the universe and the picks. Restricting S00 to S03 to signals from October 2019
  (S04 starts in 2020 anyway) leaves every selection edge between +0.05% and +0.35% and unconfirmed,
  though the control's average trade turns slightly negative (−0.28%; appendix A).

## 9. Recommended changes

None of these changes has been tested forward. Each carries a label for what it rests on: **[text]** follows from
reading the prompt and needs no data; **[measured]** is a count or a like-for-like comparison from the back-test
whose direction is clear; **[exploratory]** is something this sample points to without confirming it. Within each
group they are ordered by how much they are likely to matter.

### 9.1 All the prompts

1. **Make the regime step a complete rule, and stop trading where the results say so.**
   * **[text]** Close the two gaps in the table (section 3). A wording that does so and matches what was tested:
     R1 = index below its 200-day average and VIX above 25; R2 = below and VIX 25 or lower; R3 = above and either
     VIX 18 or higher or a flat 200-day average; R4 = above, VIX below 18 and the average not flat.
   * **[text]** Say how long a reading must hold before the regime changes. Read from a single close, the label
     changed 206 times in 2,052 sessions and 16 of the 27 panic stretches lasted one or two
     sessions, so the same prompt run on consecutive days can switch itself on and off. A rule such as "a new
     regime counts after three consecutive closes" would fix this; it was not tested here.
   * **[text, exploratory]** The prompts tell the model to run the screen even when it is off-regime and only to
     note the mismatch. For S01 that should become "no trade": in the uptrend regimes its picks lost 0.19% per trade and
     trailed any stock by 0.39 points (range 0.06 to 0.68).
   * **[exploratory]** Four of the five screens had their worst or second-worst regime in the calm uptrend (R4).
     The exception is S04, whose picks lost money in the two downtrend regimes instead. Sections 9.5 and 9.6 take
     this up for S04 and S00.
2. **Decide whether the hard gates are gates.** **[measured, text; exploratory for S01 and S04]** With the fundamental hard gates
   that can be rebuilt, nothing passes on 65% of sessions for S02, 69% for S04 and 11% to 25% for the others;
   the gates that could not be rebuilt would raise these shares. The prompts already call an empty table
   information and keep the closest misses as a watchlist, but they then write the full Stage 2 report, with an
   entry, a target and a stop, on the closest match, flagged as a "Soft Pass". The hard gates therefore decide the
   label of the report, not whether a trade is proposed. There are two consistent ways out, and the data points to
   a different one for different prompts (section 6.4):
   * (a) keep the gates, the empty-table rule and the watchlist, but drop the Stage 2 report on the closest match
     (no entry, target or stop). This suits S04, where the stocks that passed every rebuilt gate did better than the
     technical module alone
     (+1.75% against +0.28% relative to any stock, on 124 trades);
   * (b) keep as hard gates only the ones meant to exclude distress (free cash flow, leverage) and turn the growth
     and valuation gates into scored items, so that the table is rarely empty. This costs nothing in S01, where the
     stocks that passed everything did no better (−0.38%, range −1.80% to +1.27%, against +0.29%), though keeping
     the distress gates was not tested as a set. For S02 go further and drop the hard gates: the stocks that passed
     everything did worse (−1.51%, range −2.72% to −0.46%, against +0.33%), and not even the leverage gate helped:
     its passers did no better than any stock (+0.01%), and the stocks it removed did 0.78 points better (range
     0.07 to 1.46, which only just clears zero; appendix C). Section 6.5 finds about as many results
     like this as chance gives, so read it as "did not help", not as harm. The S02 results in this report are those of
     the technical module with no fundamental gate.
     S00 and S03 lie in between: their full passers did somewhat better, without a confirmed difference.

   No single hard gate went with better results in all five screens (section 6.5), and only in S04 did the stocks
   that passed every rebuilt gate do measurably better, on few trades; so the gates are better argued for as risk
   control than as a source of return.
3. **Do not let the scorecards or the weighted ranking choose the stock.** **[exploratory]** No scorecard total and
   almost no single item went with better results. The first-ranked passer of the rebuilt weighted ranking was not
   measurably better than a random one, and in S01, S02 and S04 it trailed the day's average passer, clearly so only
   in S02 (section 6.3). Present the passers unranked and buy all of them or a random choice. A ranking rebuilt
   around the two inputs that pointed the same way in every screen (an FY1 consensus revised up, a positive
   three-year price return; section 6.5) would need testing before use. Drop items that nearly every pick receives.
4. **Say how the stop is executed.** **[text]** The prompts do not say whether −8% is an intraday level or a closing
   one, nor what happens when a stock opens below it. On a closing basis the result was slightly better in all five
   screens (+0.13% to +0.28% per trade), never by a confirmed margin. Either is defensible; it has to be stated.
5. **Give the model the candidate list instead of asking it to find one.** **[text]** Every technical module needs
   daily price history for each of about 2,000 stocks. The prompts name no source for prices, and a model working
   from web searches cannot pull and process that history, so it will screen whatever names it happens to find,
   and two runs will not agree. The
   modules in `screenbt/scenarios/` compute each pass list from daily bars; a script of that kind, fed with current
   prices, can hand the model the day's candidates and leave it the fundamental and qualitative work it is suited
   to.
6. **Keep a log.** **[text]** For every live run, record the date, the regime, the pick, the entry, and what an equal-weighted
   basket of large caps did from the same open. That is the only way to measure the part this back-test cannot see:
   what the model itself adds or subtracts.
7. **Say what a gate that cannot be evaluated means.** **[text, measured]** Apart from the leverage gate (a
   net-cash company passes) and the EV/EBITDA gate (marked "not evaluable", and passing only when one of its
   options is met), the prompts do not say whether a hard gate passes or fails when its input cannot be found,
   and the choice matters: for S02 it moves the share of
   sessions with nothing left from 65% to 71%, and for S04 the number of trades that pass everything from
   124 to 96. Financial companies need their own substitutes for the free-cash-flow and EV/EBITDA gates.
8. **Say whether a stock that has just been sold may be picked again.** **[text, measured]** None of the prompts
   does, and a daily run will otherwise re-buy a name days after it was stopped out without saying so. In the
   oversold screen 48% of trades were opened within five sessions of the same stock's previous exit, in the
   breakout screen 16%. Pausing five sessions after a stop removed 36% of the oversold screen's trades and
   changed its edge from +0.10% to +0.17%, not a measurable difference; the rule matters for clarity more than for return.
9. **Clean up the text the five prompts share.** **[text]** Several shared clauses disagree with each other or
   cannot do anything:
   * three upside numbers: the screening floor on the consensus target (15% in S00 and S01, 12% in S02, 10% in
     S03 and S04), the trade target (+12%, +15% in S03) and the Stage 2 base case (at least +15% in all five).
     S03 and S04 admit stocks whose consensus upside is below their own trade target. One number per prompt is
     enough;
   * the Stage 2 pair "worst case down at most 8% (10% in S03), base case up at least 15%" passes only when the
     downside value is at least 80% of the base value, and how the model writes the downside scenario decides
     that. Tie the downside scenario to stated inputs, or let the stop, not the valuation model, limit the loss;
   * the six-month horizon is nominal: under the bracket fewer than 5% of trades reach it. The average
     trade lasts 11 to 38 sessions and the median one 4 to 26; more than half of the oversold
     trades end within five sessions. Say so, so that the report is not written as a six-month thesis;
   * the exclusion for withdrawn full-year guidance applies in every regime, including the panic regime in which
     many companies withdraw guidance at once; say whether it is meant for company-specific withdrawals;
   * a stock that looks cheap but fails the distress gates is to be excluded "unless exceptional justification",
     which lets a failed hard gate be argued back in;
   * leftover editing notes ("Recommended fix: …", "(Removed …)") in S02 to S04, which a model may read as
     instructions; a liquidity flag (traded value below $10 million) that the universe filter makes impossible; a
     broker-rating substitute that asks for "Strong Buy or better"; and in S02 two valuation options that are the
     same test.

### 9.2 S01 Early-Stage Recovery

1. **Prefer panic sessions; leaving out the quiet downtrend is a precaution.** **[exploratory]** Per trade the picks made
   +2.05% in R1 and +1.36% in R2, ahead of any stock in both (0.29 and 0.19 points), neither difference
   confirmed. Per session they made +1.47% in R1 (range −0.66% to +4.37%) and −0.10% in R2 (range
   −2.03% to +2.45%);
   counted once per signal month the order reverses (+0.79% in R1, +1.48% in R2). No count confirms either
   regime or a difference between them, so leaving out R2 is a precaution, not a measured gain. In the weeks after a
   panic the picks made +1.56% per trade while the index was still below its 200-day average and lost
   2.84% once it was back above, where the prompt's own table already marks the screen off-regime; per
   session the two were about level (−0.86% and −0.91%, both ranges including zero). One passer picked at
   random each session was tried only on panic sessions, where it made +1.8% (section 6.3), more than the per-session
   figure, because it draws from all of the day's passers, including stocks that buying every passer already held
   and did not buy again.
2. **Buy at the next open; make the limit order optional and say what happens when it does not fill.**
   **[measured]** The limit would have filled on 51% of the trades, and the ones it missed were the stronger half
   (+2.96% against +1.18% when both are bought at the open). **[text]** The entry rule gives no order validity and no
   rule for a stock that never comes back.
3. **Say how the pullback low and the capitulation low are found, and take weight off "higher low".**
   **[text, exploratory]** The scorecard's 2-point item is defined only as the most recent pullback low lying above
   the capitulation low, and under the reading used here (a swing low above the 30-session low) it made no difference (+0.01%, range −0.56% to +0.64%). "20-day
   average rising" went with worse results (−0.99%, range −2.07% to −0.19%) and should not earn a point.
4. **Keep the chase guard; the other two exclusions can go.** **[exploratory]** The trades the chase guard removes
   did worse than the ones kept (−1.00% against +0.29% relative to any stock; the difference is not
   confirmed). The relapse guard made no difference, and the stock-days that only the carry-over rule removes gave
   3 trades in eight years, too few to judge.
5. **Treat it as a bracket trade, not a holding.** **[exploratory]** On the bracket's own 5,225 entries the edge over
   any stock was +0.29% per trade; the same entries held six months (a stock bought again counted again) ended
   2.3 points behind any stock (range −7.1 to +0.3) and 3.2 points behind the index (with one
   position per stock, section 6.6: 2.6 and 3.7 points). The bracket trades also trailed the index
   over their own holding days, by 0.8 points per trade.

### 9.3 S02 Pullback in an Uptrend

1. **Trade it simply: next open, +12% / −8%, nothing else.** **[exploratory]** This is the version whose average
   trade had a range above zero, with the same amount in every trade (per session it reaches zero; section 4.2). Any
   stock bought on the same days had one too, so expect the regime's result, not more.
2. **Remove the moving-average exit.** **[exploratory]** It ended 54% of trades early and lowered the average by
   0.59 points (range 0.06 to 1.06). **[text]** The prompt puts the stop below the 100-day average (or a prior
   breakout level) and also exits on a close below that level or below the 200-day average. For a stock 3% to 10%
   below its 50-day average that level is usually close by, or already above the price, so this exit, not the
   +12% / −8% bracket, decides most trades.
3. **Do not wait for the turn signal.** **[exploratory]** Trades on turn-signal days did no better
   (−0.42%, range −1.21% to +0.38%) and waiting discards 61% of the signals.
4. **Define "the pullback", then narrow or drop the distribution guard.** **[text, measured]** As read here it
   flags 87% of the candidates, and the trades it removes did about as well as the ones kept. A definition that
   can be computed, and tested in section 4.2: the sessions since the highest high of the last 50.
5. **Keep the trend-break and depth guards.** **[exploratory]** Both removed weaker trades
   (−1.09% and −0.74% relative to any stock).
6. **Drop the fundamental hard gates for this prompt.** **[measured]** They empty the screen on about two sessions in
   three, and the 139 to 197 trades that passed everything did worse than the rest, not better; not
   even the leverage gate helped (section 9.1, item 2).
7. **Expect more from the nervous uptrend than from the calm one.** **[exploratory]** +2.24% per trade in R3 against
   +0.39% in R4, the same split as for any stock, though for any stock most of that gap came before 2023.
8. **Fix two definitions.** **[text]** Write the relative-strength test as the stock's close over its close six
   months earlier, divided by the same ratio for the index (the reading used here); read as a ratio of the two
   returns, as the wording allows, it gives the opposite answer whenever the index fell over six months, which was
   so on 9% of this prompt's sessions. And set the stop at 8% below entry instead of below the 100-day
   average, which the price was already below on 46% of the signal days.

### 9.4 S03 Momentum Breakout

1. **Do not rely on it as a bracket trade in the calm uptrend.** **[measured]** That is what the prompt prescribes,
   and over eight years it broke even: negative in every year from 2018 to 2022, positive from 2023 on. No bracket
   that was tried changed this (section 6.2).
2. **If you keep it, test a version that lets winners run.** **[exploratory]** Held for six months the picks beat
   the average stock by 1.8 points (range 0.6 to 3.3). In absolute terms they made +2.4% per six-month
   position (range −3.1% to +7.6%) and trailed the S&P 500 over the same months by 2.2 points (range
   −5.1 to +1.5): the average stock they beat did poorly on these calm-uptrend days. In the years 2014 to
   February 2018 (survivors only) the held advantage was +0.5% (−0.9% to +2.0%), not confirmed (section 7). That advantage is broad, not a few outliers (section 6.6),
   and the +15% / −10% bracket gives most of it up through its stop as well as its target: in the exit study, which
   sets each rule against random stocks under the same rule, the picks' advantage shrinks from +1.69% held to
   +0.24% per trade with the bracket. The price of holding is drawdown: 43% of those positions were down 20% or more at some
   point. This needs a forward test at small size before it is trusted.
3. **Prefer plain new 52-week highs; drop the base breakouts below the 52-week high.** **[exploratory]** The small
   advantage sat in new highs made within days of the previous one (+0.60%; continuation highs as a whole
   +0.43%); base breakouts below the 52-week high showed
   −0.40%.
4. **Define the base, the breakout day and the retest.** **[text]** The prompt equates the pivot with the base
   high, but it does not say how a base is delimited, what the pivot is for a plain new 52-week high, or which of
   several breakouts inside the ten-session window counts. The "late-stage base" exclusion cannot be applied until a
   base count and the start of the trend are defined. The screen admits stocks up to 10% above the pivot, while the
   entry rule buys only within 5% of it or on a low-volume retest that it does not define: define the retest, or
   write the Stage 2 report only on names that can be bought on the day.
5. **Reconsider the two exclusions.** **[exploratory]** Stocks with RSI above 80 and stocks more than 10% above the
   pivot did no worse than the ones kept (+0.82% and +0.42% against +0.32%).
6. **Do not rank by the FY1 revision until it has been tested.** **[exploratory]** It was the one scorecard item
   with a hint of value (+0.42%, range −0.04% to +0.99%), which is not enough to rank on; until a forward test
   supports it, buy every passer or a random choice (section 9.1, item 3).

### 9.5 S04 Earnings-Surprise Drift

1. **Remove the gap-floor exit.** **[exploratory]** It ended 31% of trades and lowered the average by 0.37
   points (range 0.00 to 0.72).
2. **Turn the estimate-revision gate into a scored item.** **[measured]** Without it the screen finds 6,045
   trades instead of 1,730 with the same average (+1.27% against +1.26%), and the entry no longer waits for the next
   consensus snapshot.
3. **Consider leaving out the downtrend regimes.** **[exploratory]** The picks made
   +1.84% and +1.10% per trade in R3 and R4 and lost 0.89% and 0.52% in R1 and R2. The downtrend
   sample is small (519 trades, most of them in 2022): the panic-session range includes zero, and the
   quiet-downtrend result rests on too few independent months for a range. So this is a precaution, not a measured
   gain.
4. **Reconsider the "exhausted reaction" exclusion.** **[exploratory]** The trades it removes did no worse
   (+0.60% against +0.28%).
5. **Test a longer holding period, or no target.** **[exploratory]** The picks' advantage over random stocks grew
   with the time held: 0.3 points after 21 sessions, 0.8 after 63 and 1.8 after 126 (range 0.3 to 3.4; 2.1 against the whole universe, section 6.6).
   A +12% target sells the stocks that drift furthest. With the −8% stop and no target the average trade was
   +5.0% (range +0.2% to +9.7%); its advantage over random stocks under the same rule (1.2 points)
   is not confirmed.
6. **Keep the fundamental gates here, and accept "no trade".** **[exploratory]** This is the one screen where the
   stocks that passed every rebuilt gate beat any stock bought the same day with a range above zero
   (96 to 124 trades, so a thin result). It argues for dropping the Stage 2 report on a Soft Pass in this
   prompt, not for loosening the gates.
7. **Re-test the EV/EBITDA cap with post-report EBITDA before keeping or dropping it.** **[exploratory]** As tested
   here, with the previous quarter's EBITDA for 77% of the signals, stocks above the 75th percentile of their
   own five-year range did better: the trades that passed the cap trailed those that failed it by 1.28 points
   (range 0.35 to 2.24). The prompt's cap uses the post-report figure, which the statement data here does not
   supply in time.
8. **Do not reward the size of the surprise.** **[exploratory]** Beats of more than 50% did worse than beats of 5%
   to 10% (−0.18% against +2.54% relative to any stock).
9. **Define the event.** **[text]** Say what "guidance raised" means (which guidance, against what, by how much),
   that the "report day" on which the gap, the volume and the day count are measured is the first session after
   the release (only the stop rule glosses it as the gap day), and whether a stock with zero or negative
   earnings passes the three-year growth gate (19% of the technical passers).

### 9.6 The oversold prompt

You did not ask for changes to this one. Three observations from the control run, in case they are useful:

1. **Give it the regime step.** **[exploratory]** It has none. In the calm uptrend its picks lost 0.69% per
   trade; in the other regimes they made money on average. Its own note that calm markets may leave few or no
   large caps below RSI 30 does not hold at the technical gate: in the calm uptrend a median of
   30 stocks passed it each session; only after the rebuilt fundamental gates did the median fall to 1.
2. **The fixed −8% stop is tight for a deeply oversold stock in a panic.** **[exploratory]** In the 2020 episode
   only 27% of trades reached the target. A bracket scaled to each stock's own volatility (stop at twice the 14-day
   average true range, kept between 4% and 30%, target at one and a half times the stop) averaged +2.3% per trade in this sample against +0.4%
   for the fixed bracket. Most of that difference is shared by random stocks under the same rule (+1.7%); the
   picks' own advantage under it is 0.6 points (range 0.1 to 0.9). It is one of twelve exit rules tried on
   each screen and it is in-sample: worth a forward test, not yet a rule.
3. **Two of its rules do no visible work on average.** **[exploratory]** On the days it applies, the exclusion of
   stocks more than 25% below their 50-day average removes trades that did no worse (and on the panic days when the
   index itself is more than 10%
   below its 50-day average, the stocks let back in only by that exception did somewhat worse than the other picks,
   −0.15% against +0.23% relative to any stock, without a confirmed difference), and waiting for stabilisation before entry made no difference
   to the average trade (−0.02%, range −1.83% to +1.83%); after the wait the picks were no longer ahead of other
   stocks bought on the later entry day (section 5).

### 9.7 Where this leaves the four prompts

| Prompt | Use it now? | In what form |
| :-- | :-- | :-- |
| S01 Early-Stage Recovery | Only at small size, as a second way to buy the regime the oversold prompt buys, preferably on panic sessions (in the quiet downtrend it made +1.36% per trade but −0.10% per session; leaving it out is a precaution); its average trade (+2.05%, range −1.16% to +5.28%) cannot be told from zero | Next open, +12% / −8%; no trades off-regime; growth and valuation gates as scored items; buy every passer or a random choice among them, not the first-ranked |
| S02 Pullback in an Uptrend | Yes, with the most support of the four; expect little in calm uptrends (R4) | Next open, +12% / −8%; the technical module without the fundamental hard gates, as tested; without the moving-average exit and the turn-signal wait; buy every passer or a random choice among them, not the first-ranked |
| S03 Momentum Breakout | Not yet, neither as written nor in the simple form | Needs a redesign of the exit and a forward test at small size |
| S04 Earnings-Surprise Drift | Only at small size, as a forward test, preferably in uptrend regimes; its average trade (+1.26%, range −0.38% to +2.83%) cannot be told from zero, nor can that of any stock bought in the same weeks, and the gated form recommended here did better, but on only 96 to 124 trades | Next open, +12% / −8% or wider; without the gap-floor exit; keep the fundamental gates and accept "no trade"; buy every passer or a random choice among them, not the first-ranked |

"Use" here means "expect results in line with the regime, as with the oversold prompt", not "expect to beat the
market or an index fund". Of the technical modules, only S02's average trade has a range above zero, and only with
the same amount in every trade; S01's and S04's do not. S04's gated form had one too (+2.52%, range +0.60% to +4.38%), on only
124 trades. In this sample the bracket trades of every technical module made less than holding the S&P 500
over the same days, by 0.2 to 0.9 points per trade. S04's gated form is the exception: 1.1 points ahead
(range −0.8 to +2.9), or 2.1 (range +0.3 to +4.0) if a gate that cannot be evaluated counts as
failed, on 124 and 96 trades; exploratory.

The S01 form in the table was not tested as a whole: its results are those of the technical module with no
fundamental gate, and keeping the distress gates (free cash flow, leverage) as hard gates, as section 9.1 suggests
for risk control, was not tested as a set. The S02 form is the one tested, with no fundamental gate; in S02 not even
the leverage gate helped (section 9.1, item 2).

These answers describe buying every stock that passes. The prompts write their report on the first-ranked stock. As
far as their ranking could be rebuilt (without the analyst targets), that stock trailed the day's average passer in
S01, S02 and S04, by 0.82, 0.85 and 0.52 points; only S02's range is clearly below zero (exploratory,
section 6.3). With S04's fundamental gates kept, the first-ranked full passer still beat any stock
(+1.46%, range −0.27% to +3.32%) but trailed the average full passer
(−0.80%, range −1.56% to +0.01%). A passer drawn at random kept the passers' edge over any
stock, but with one stock a session every session counts once, so its average trade is lower than the per-trade
averages of section 1: about +1.0% in S02 (against +1.58%) and +1.8% in S01 on panic sessions. In S04, with the
fundamental gates kept as recommended, a random full passer made +2.3% per trade, but on only about
97 trades: 31% of season sessions had a full passer, and on most of them it was a stock
already held, so a new trade came on only 13% of season sessions (+1.1% among the technical
passers without the gates). Expect about these figures from one pick a session (for S04, the gated one), but not as
a confirmed gain: per session
S02 made +0.95% (−0.02% to +1.97%), clearly positive only in the nervous uptrend
(+1.95%, range +0.68% to +3.09%; calm uptrend +0.12%, range −0.84% to +0.89%, about what any stock
made there).

Expect losing stretches. S02's picks lost 4.4% per trade in 2022 (109 trades, 19% reaching the target) and
0.6% in 2023. S04's lost 2.3% in 2022 and 1.1% in its 2026 signals. S01's lost 3.1% and 1.0% per
trade in the first two panic episodes of 2022 (appendix B). No portfolio drawdown was computed, because the test
buys every passer without position sizing.

## Appendix A. Sensitivity checks by screen

### S00 Deep-Oversold (control)

| What is changed | Variant | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Base | Base case | 16,973 | 43.3% | +0.39% | +0.10% (−0.22% to +0.70%) | 0.29 |
| Trade counting | Every signal day (no one-position-per-stock rule) | 35,481 | 47.2% | +1.20% | +0.22% (−0.10% to +0.74%) | 0.089 |
|  | No new position in a stock for 5 sessions after a stop | 10,927 | 46.5% | +1.15% | +0.17% (−0.23% to +0.63%) | 0.19 |
|  | First signal of each stock in each regime episode | 9,112 | 47.4% | +1.31% | +0.34% (−0.19% to +0.77%) | 0.080 |
| Regime reading | Regime: a flat 200-day slope overrides R1 / R2 (alternative reading of the R3 row) | 13,984 | 39.9% | −0.36% | −0.01% |  |
|  | Regime = an R1 session among the last 30 sessions | 18,661 | 43.0% | +0.36% | +0.14% (−0.18% to +0.67%) | 0.21 |
|  | Regime = R1 among the last 30 sessions but not today | 3,435 | 38.5% | −0.44% | +0.27% (−0.49% to +0.89%) | 0.23 |
|  | After a panic, split: index still below its 200-day MA (R2) | 2,207 | 41.2% | +0.16% | +0.14% (−0.93% to +0.93%) | 0.37 |
|  | After a panic, split: index back above its 200-day MA (R3 or R4) | 1,228 | 33.6% | −1.52% | +0.50% (−0.23% to +1.28%) | 0.11 |
|  | After a panic, split: back above, and below it again within the next 30 sessions (known only afterwards) | 708 | 19.6% | −4.49% | +0.48% |  |
|  | After a panic, split: back above, and still above it for the next 30 sessions (known only afterwards) | 520 | 52.5% | +2.52% | +0.54% |  |
| Window | Signals from 2019-10 only (names delisted later are fully represented) | 15,142 | 40.1% | −0.28% | +0.05% |  |
|  | Extended window 2014-01..2018-02 (survivors only) | 2,903 | 55.3% | +3.09% | −0.27% |  |
|  | Leave one year out: lowest (without 2022) | 12,379 | 41.5% | −0.06% | +0.01% |  |
|  | Leave one year out: highest (without 2020) | 9,585 | 56.1% | +3.22% | +0.42% |  |
| Simulator | Stop and target inside one bar counted as target, baseline too (0.78% of trades) | 16,973 |  | +0.55% | +0.16% (−0.12% to +0.71%) | 0.15 |
|  | Distressed delistings at -100 % (0 trades) | 16,973 | 43.3% | +0.39% | +0.10% (−0.22% to +0.70%) | 0.29 |
|  | Costs 30 bps round trip instead of 10 (baseline too) | 16,973 | 43.3% | +0.19% | +0.10% (−0.22% to +0.70%) | 0.29 |
|  | Single outcomes capped at +/-30% (baseline too) | 16,973 | 43.3% | +0.39% | +0.10% (−0.22% to +0.69%) | 0.29 |
| Universe / baseline | Lenient universe (unknown market cap admitted) | 17,084 | 43.3% | +0.38% | +0.09% (−0.23% to +0.70%) | 0.30 |
|  | Baseline = stocks of the same volatility quintile on the day | 16,973 | 43.3% | +0.39% | +0.10% (−0.16% to +0.56%) | 0.23 |

### S01 Early-Stage Recovery

| What is changed | Variant | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Base | Base case | 5,225 | 49.9% | +2.05% | +0.29% (−0.69% to +1.08%) | 0.24 |
| Trade counting | Every signal day (no one-position-per-stock rule) | 18,421 | 51.8% | +2.52% | +0.45% (−0.78% to +1.60%) | 0.24 |
|  | No new position in a stock for 5 sessions after a stop | 5,091 | 49.8% | +2.05% | +0.30% (−0.66% to +1.06%) | 0.24 |
|  | First signal of each stock in each regime episode | 4,470 | 49.9% | +2.07% | +0.40% (−0.59% to +1.17%) | 0.19 |
| Regime reading | Regime: a flat 200-day slope overrides R1 / R2 (alternative reading of the R3 row) | 4,053 | 53.8% | +2.86% | +0.31% (−1.04% to +1.01%) | 0.27 |
|  | Regime = an R1 session among the last 30 sessions | 10,714 | 43.0% | +0.65% | −0.14% (−0.77% to +0.45%) | 0.66 |
|  | Regime = R1 among the last 30 sessions but not today | 8,290 | 40.2% | +0.12% | −0.17% (−0.83% to +0.44%) | 0.70 |
|  | After a panic, split: index still below its 200-day MA (R2) | 5,575 | 47.1% | +1.56% | +0.25% (−0.43% to +1.02%) | 0.21 |
|  | After a panic, split: index back above its 200-day MA (R3 or R4) | 2,715 | 25.9% | −2.84% | −1.05% (−1.59% to −0.44%) | > 0.99 |
|  | After a panic, split: back above, and below it again within the next 30 sessions (known only afterwards) | 1,364 | 13.8% | −5.47% | −1.20% |  |
|  | After a panic, split: back above, and still above it for the next 30 sessions (known only afterwards) | 1,351 | 38.2% | −0.20% | −0.90% |  |
| Window | Signals from 2019-10 only (names delisted later are fully represented) | 5,074 | 49.4% | +1.94% | +0.35% (−0.63% to +1.19%) | 0.20 |
|  | Extended window 2014-01..2018-02 (survivors only) | 661 | 67.6% | +5.60% | −0.26% |  |
|  | Leave one year out: lowest (without 2025) | 4,286 | 46.0% | +1.18% | +0.14% |  |
|  | Leave one year out: highest (without 2022) | 1,944 | 63.1% | +4.92% | +0.76% |  |
| Simulator | Stop and target inside one bar counted as target, baseline too (0.00% of trades) | 5,225 |  | +2.05% | +0.29% (−0.70% to +1.06%) | 0.25 |
|  | Distressed delistings at -100 % (0 trades) | 5,225 | 49.9% | +2.05% | +0.29% (−0.69% to +1.08%) | 0.24 |
|  | Costs 30 bps round trip instead of 10 (baseline too) | 5,225 | 49.9% | +1.85% | +0.29% (−0.69% to +1.08%) | 0.24 |
|  | Single outcomes capped at +/-30% (baseline too) | 5,225 | 49.9% | +2.04% | +0.30% (−0.69% to +1.08%) | 0.24 |
| Universe / baseline | Lenient universe (unknown market cap admitted) | 5,240 | 49.9% | +2.04% | +0.29% (−0.72% to +1.09%) | 0.25 |
|  | Baseline = stocks of the same volatility quintile on the day | 5,225 | 49.9% | +2.05% | +0.16% (−0.57% to +0.67%) | 0.28 |

| Sessions | Arm | Baseline | Trades | Target hit | Mean per trade | Baseline mean | Picks minus baseline (95% range) | p |
| :-- | :-- | :-- | --: | --: | --: | --: | --: | --: |
| Its own regime | limit entry, bracket exit | Placebo: the same order in every stock above its 20-day MA | 3,614 | 50.7% | +2.23% | +1.57% | +0.66% (−0.21% to +1.54%) | 0.059 |
| Its own regime | limit entry, bracket exit | Placebo without the screen's own signals | 3,614 | 50.7% | +2.23% | +1.28% | +0.95% (−0.34% to +2.31%) | 0.065 |
| Its own regime | limit entry, bracket exit | Universe bought at the open of the fill day (not like for like) | 3,614 | 50.7% | +2.23% | +1.44% | +0.79% (−0.15% to +1.70%) | 0.045 |
| Secondary regime (R2) | limit entry, bracket exit | Placebo: the same order in every stock above its 20-day MA | 4,465 | 42.7% | +0.64% | +0.44% | +0.19% (−0.23% to +0.69%) | 0.19 |
| Secondary regime (R2) | limit entry, bracket exit | Placebo without the screen's own signals | 4,465 | 42.7% | +0.64% | +0.45% | +0.19% (−0.59% to +1.08%) | 0.30 |
| Secondary regime (R2) | limit entry, bracket exit | Universe bought at the open of the fill day (not like for like) | 4,465 | 42.7% | +0.64% | +0.23% | +0.41% (−0.07% to +0.93%) | 0.048 |
| Its own regime | limit entry and higher-low exit | Placebo: the same order in every stock above its 20-day MA | 3,726 | 45.6% | +1.97% | +1.37% | +0.59% (−0.28% to +1.53%) | 0.080 |
| Its own regime | limit entry and higher-low exit | Placebo without the screen's own signals | 3,726 | 45.6% | +1.97% | +1.13% | +0.84% (−0.40% to +2.22%) | 0.084 |
| Its own regime | limit entry and higher-low exit | Universe bought at the open of the fill day (not like for like) | 3,726 | 45.6% | +1.97% | +1.45% | +0.52% (−0.20% to +1.20%) | 0.064 |
| Secondary regime (R2) | limit entry and higher-low exit | Placebo: the same order in every stock above its 20-day MA | 4,656 | 36.4% | +0.56% | +0.43% | +0.13% (−0.22% to +0.55%) | 0.23 |
| Secondary regime (R2) | limit entry and higher-low exit | Placebo without the screen's own signals | 4,656 | 36.4% | +0.56% | +0.39% | +0.17% (−0.41% to +0.85%) | 0.27 |
| Secondary regime (R2) | limit entry and higher-low exit | Universe bought at the open of the fill day (not like for like) | 4,656 | 36.4% | +0.56% | +0.19% | +0.36% (−0.14% to +0.82%) | 0.063 |

### S02 Pullback in an Uptrend

| What is changed | Variant | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Base | Base case | 3,865 | 47.5% | +1.58% | +0.33% (−0.15% to +0.88%) | 0.098 |
| Trade counting | Every signal day (no one-position-per-stock rule) | 17,321 | 45.4% | +1.13% | +0.03% (−0.48% to +0.66%) | 0.46 |
|  | No new position in a stock for 5 sessions after a stop | 3,773 | 47.9% | +1.68% | +0.40% (−0.08% to +0.95%) | 0.054 |
| Regime reading | Without the sessions the regime table leaves unassigned (index above its 200-day MA, VIX > 25, slope not flat) | 3,381 | 45.6% | +1.22% | +0.21% (−0.24% to +0.75%) | 0.19 |
|  | Without every session above the 200-day MA with VIX > 25 | 3,359 | 45.3% | +1.17% | +0.18% (−0.27% to +0.72%) | 0.23 |
|  | Regime: a flat 200-day slope overrides R1 / R2 (alternative reading of the R3 row) | 4,089 | 46.5% | +1.39% | +0.25% (−0.26% to +0.79%) | 0.17 |
| Window | Signals from 2019-10 only (names delisted later are fully represented) | 3,362 | 47.7% | +1.58% | +0.21% (−0.32% to +0.78%) | 0.23 |
|  | Extended window 2014-01..2018-02 (survivors only) | 1,218 | 47.5% | +2.00% | +0.08% (−0.58% to +0.79%) | 0.40 |
|  | Leave one year out: lowest (without 2020) | 3,383 | 46.9% | +1.49% | +0.21% |  |
|  | Leave one year out: highest (without 2024) | 3,132 | 46.9% | +1.50% | +0.56% |  |
| Simulator | Stop and target inside one bar counted as target, baseline too (0.00% of trades) | 3,865 |  | +1.58% | +0.33% (−0.16% to +0.87%) | 0.10 |
|  | Distressed delistings at -100 % (0 trades) | 3,865 | 47.5% | +1.58% | +0.33% (−0.15% to +0.88%) | 0.098 |
|  | Costs 30 bps round trip instead of 10 (baseline too) | 3,865 | 47.5% | +1.38% | +0.33% (−0.15% to +0.88%) | 0.098 |
|  | Single outcomes capped at +/-30% (baseline too) | 3,865 | 47.5% | +1.56% | +0.31% (−0.17% to +0.86%) | 0.11 |
| Universe / baseline | Lenient universe (unknown market cap admitted) | 3,872 | 47.5% | +1.60% | +0.35% (−0.14% to +0.91%) | 0.090 |
|  | Baseline = stocks of the same volatility quintile on the day | 3,865 | 47.5% | +1.58% | +0.32% (−0.15% to +0.83%) | 0.096 |
|  | Baseline = universe stocks in an intact uptrend (close above the 200-day MA, 50-day above the 200-day) | 3,865 | 47.5% | +1.58% | +0.06% (−0.39% to +0.55%) | 0.40 |

| How the pick is traded | Baseline | Trades | Mean per trade | Baseline mean | Picks minus baseline (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Simple version: bought at the next open, +12% / −8% bracket | Whole universe, plain bracket | 3,865 | +1.58% | +1.25% | +0.33% (−0.15% to +0.88%) | 0.098 |
| Simple version: bought at the next open, +12% / −8% bracket | Uptrend stocks, plain bracket | 3,865 | +1.58% | +1.52% | +0.06% (−0.39% to +0.55%) | 0.40 |
| The prompt's entry (only on a turn-signal day), bracket only | Whole universe, plain bracket | 2,145 | +1.01% | +1.15% | −0.14% (−0.76% to +0.61%) | 0.66 |
| The prompt's entry (only on a turn-signal day), bracket only | Uptrend stocks, plain bracket | 2,145 | +1.01% | +1.37% | −0.37% (−0.92% to +0.29%) | 0.87 |
| Next open, with the prompt's exit on a close below the 200-day or 100-day average | Uptrend stocks, same moving-average exit | 4,726 | +0.89% | +0.92% | −0.02% (−0.35% to +0.34%) | 0.56 |
| Next open, with the prompt's exit on a close below the 200-day or 100-day average | Whole universe, plain bracket (mixes selection and exit) | 4,726 | +0.89% | +1.23% | −0.34% (−0.85% to +0.29%) | 0.87 |
| As written: turn-signal entry and moving-average exit | Uptrend stocks, same moving-average exit | 2,543 | +0.50% | +0.76% | −0.26% (−0.59% to +0.13%) | 0.91 |
| As written: turn-signal entry and moving-average exit | Whole universe, plain bracket (mixes selection and exit) | 2,543 | +0.50% | +1.11% | −0.61% (−1.13% to +0.02%) | 0.97 |

### S03 Momentum Breakout

| What is changed | Variant | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Base | Base case | 9,932 | 37.1% | −0.09% | +0.32% (−0.10% to +0.73%) | 0.070 |
| Trade counting | Every signal day (no one-position-per-stock rule) | 60,071 | 35.8% | −0.30% | +0.23% (−0.38% to +0.80%) | 0.23 |
|  | No new position in a stock for 5 sessions after a stop | 9,789 | 37.0% | −0.11% | +0.30% (−0.11% to +0.70%) | 0.079 |
|  | First signal of each stock in each regime episode | 8,180 | 37.3% | +0.10% | +0.32% (−0.12% to +0.73%) | 0.070 |
| Window | Signals from 2019-10 only (names delisted later are fully represented) | 8,889 | 37.6% | +0.03% | +0.33% (−0.14% to +0.79%) | 0.088 |
|  | Extended window 2014-01..2018-02 (survivors only) | 5,411 | 39.8% | +2.15% | +0.26% (−0.40% to +0.94%) | 0.22 |
|  | Leave one year out: lowest (without 2026) | 9,032 | 36.6% | −0.24% | +0.19% |  |
|  | Leave one year out: highest (without 2021) | 8,514 | 38.1% | +0.12% | +0.41% |  |
| Simulator | Stop and target inside one bar counted as target, baseline too (0.03% of trades) | 9,932 |  | −0.09% | +0.32% (−0.09% to +0.73%) | 0.066 |
|  | Distressed delistings at -100 % (0 trades) | 9,932 | 37.1% | −0.09% | +0.32% (−0.10% to +0.73%) | 0.070 |
|  | Costs 30 bps round trip instead of 10 (baseline too) | 9,932 | 37.1% | −0.29% | +0.32% (−0.10% to +0.73%) | 0.070 |
|  | Single outcomes capped at +/-30% (baseline too) | 9,932 | 37.1% | −0.09% | +0.32% (−0.10% to +0.74%) | 0.070 |
| Universe / baseline | Lenient universe (unknown market cap admitted) | 9,962 | 37.1% | −0.10% | +0.31% (−0.10% to +0.73%) | 0.075 |
|  | Baseline = stocks of the same volatility quintile on the day | 9,932 | 37.1% | −0.09% | +0.47% (−0.01% to +0.93%) | 0.028 |

| Reading of the undefined rule | Signals | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: |
| 8-week base = swing-high base (default) | 60,105 | 9,932 | 37.1% | −0.09% | +0.32% (−0.10% to +0.73%) | 0.070 |
| 8-week base = close above the high of the prior 40 sessions | 98,017 | 15,778 | 37.0% | −0.17% | +0.07% (−0.31% to +0.50%) | 0.38 |
| 52-week-high breakouts only | 54,845 | 9,001 | 37.3% | −0.04% | +0.40% (−0.10% to +0.86%) | 0.059 |

### S04 Earnings-Surprise Drift

| What is changed | Variant | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: |
| Base | Base case | 1,730 | 46.4% | +1.26% | +0.28% (−0.24% to +0.75%) | 0.15 |
| Trade counting | Every signal day (no one-position-per-stock rule) | 6,576 | 45.5% | +1.09% | +0.14% (−0.34% to +0.57%) | 0.27 |
|  | No new position in a stock for 5 sessions after a stop | 1,682 | 46.4% | +1.26% | +0.32% (−0.17% to +0.79%) | 0.10 |
| Regime reading | Without the sessions the regime table leaves unassigned (index above its 200-day MA, VIX > 25, slope not flat) | 1,702 | 45.5% | +1.09% | +0.20% (−0.28% to +0.67%) | 0.21 |
|  | Without every session above the 200-day MA with VIX > 25 | 1,697 | 45.6% | +1.09% | +0.21% (−0.28% to +0.68%) | 0.20 |
| Window | Signals from 2019-10 only (names delisted later are fully represented) | 1,730 | 46.4% | +1.26% | +0.28% (−0.24% to +0.75%) | 0.15 |
|  | Leave one year out: lowest (without 2025) | 1,435 | 44.4% | +0.87% | +0.14% |  |
|  | Leave one year out: highest (without 2022) | 1,488 | 49.3% | +1.85% | +0.45% |  |
| Simulator | Stop and target inside one bar counted as target, baseline too (0.00% of trades) | 1,730 |  | +1.26% | +0.27% (−0.24% to +0.74%) | 0.15 |
|  | Distressed delistings at -100 % (0 trades) | 1,730 | 46.4% | +1.26% | +0.28% (−0.24% to +0.75%) | 0.15 |
|  | Costs 30 bps round trip instead of 10 (baseline too) | 1,730 | 46.4% | +1.06% | +0.28% (−0.24% to +0.75%) | 0.15 |
|  | Single outcomes capped at +/-30% (baseline too) | 1,730 | 46.4% | +1.27% | +0.29% (−0.23% to +0.76%) | 0.14 |
| Universe / baseline | Lenient universe (unknown market cap admitted) | 1,730 | 46.4% | +1.26% | +0.28% (−0.24% to +0.75%) | 0.15 |
|  | Baseline = stocks of the same volatility quintile on the day | 1,730 | 46.4% | +1.26% | +0.30% (−0.25% to +0.80%) | 0.15 |

| Reading of the undefined rule | Signals | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | --: | --: | --: | --: | --: | --: |
| Revision test on the latest snapshot visible on the signal day (default, point in time) | 6,577 | 1,730 | 46.4% | +1.26% | +0.28% (−0.24% to +0.75%) | 0.15 |
| Revision visible nine sessions after the reaction day and treated as known on it (hindsight: upper bound) | 16,474 | 3,409 | 48.0% | +1.60% | +0.42% (+0.10% to +0.76%) | 0.005 |

The second row of the last table treats the revision visible nine sessions after the reaction day as known on the
reaction day. It uses up to nine sessions of information that was not available and is an upper bound, not a
tradable rule.

## Appendix B. Year by year

### S00 Deep-Oversold (control)

| Year of the signal | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Selection edge |
| :-- | --: | --: | --: | --: | --: | --: |
| 2018 | 1,826 | 69.6% | 66.5% | +5.92% | +5.41% | +0.51% |
| 2019 | 5 | 100.0% | 90.6% | +13.05% | +10.50% | +2.56% |
| 2020 | 7,388 | 26.8% | 28.0% | −3.28% | −2.96% | −0.32% |
| 2022 | 4,594 | 48.3% | 46.0% | +1.60% | +1.26% | +0.34% |
| 2023 | 676 | 45.9% | 46.4% | +1.41% | +1.62% | −0.21% |
| 2025 | 1,984 | 62.2% | 58.8% | +4.42% | +3.97% | +0.45% |
| 2026 | 500 | 67.2% | 59.5% | +5.80% | +4.21% | +1.59% |

| Sessions | How the signal is traded | Trades | Target hit | Mean per trade (95% range) | Its baseline: target hit / mean | Minus its baseline (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Its own regime | Arm B: entry after the stabilisation wait | 10,228 | 46.1% | +1.22% (−1.25% to +4.10%) | 47.3% / +1.54% | −0.32% (−1.15% to +0.46%) | 0.77 |
| Its own regime | The same signals bought at the next open instead | 10,227 | 47.1% | +1.24% (−2.26% to +4.35%) | 44.5% / +0.80% | +0.43% (+0.05% to +0.84%) | 0.017 |
| Its own regime | Waiting minus next open, same signals (return per trade) | 10,227 |  | −0.02% (−1.83% to +1.83%) |  |  | 0.54 |
| All sessions | Arm B: entry after the stabilisation wait | 27,781 | 43.4% | +0.69% (−0.41% to +1.80%) | 43.9% / +0.94% | −0.24% (−0.58% to +0.09%) | 0.92 |
| All sessions | The same signals bought at the next open instead | 27,778 | 44.6% | +0.88% (−0.49% to +2.09%) | 43.4% / +0.77% | +0.10% (−0.16% to +0.37%) | 0.21 |
| All sessions | Waiting minus next open, same signals (return per trade) | 27,778 |  | −0.18% (−0.92% to +0.57%) |  |  | 0.71 |

| Split | Bucket | Share of signals | Trades | Target hit | Mean per trade | Selection edge (95% range) | p |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Systemic-panic switch | Kept only because of the switch (more than 25 % below the 50-day MA on a panic day) | 23% | 5,837 | 38.9% | −0.57% | −0.15% |  |
|  | Other picks on the same panic days | 20% | 4,265 | 56.9% | +3.04% | +0.23% |  |
|  | Picks on R1 days without the switch | 57% | 8,775 | 44.4% | +0.67% | +0.31% (−0.30% to +0.91%) | 0.14 |

### S01 Early-Stage Recovery

| Year of the signal | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Selection edge |
| :-- | --: | --: | --: | --: | --: | --: |
| 2018 | 79 | 48.1% | 61.4% | +1.71% | +4.43% | −2.72% |
| 2019 | 72 | 86.1% | 90.6% | +9.73% | +10.50% | −0.77% |
| 2020 | 393 | 56.5% | 49.2% | +3.49% | +1.83% | +1.66% |
| 2022 | 3,281 | 42.1% | 41.5% | +0.34% | +0.33% | +0.01% |
| 2023 | 31 | 48.4% | 53.5% | +2.57% | +3.08% | −0.51% |
| 2025 | 939 | 67.7% | 62.5% | +6.02% | +5.04% | +0.98% |
| 2026 | 430 | 58.8% | 55.5% | +3.80% | +3.33% | +0.47% |

| Panic episode | R1 sessions | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Sessions held (mean) |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| 2018-10-24 to 2018-10-24 | 1 | 27 | 15% | 50% | −4.6% | +2.1% | 24 |
| 2018-12-18 to 2019-01-03 | 9 | 124 | 77% | 81% | +7.7% | +8.5% | 26 |
| 2020-02-27 to 2020-06-26 | 62 | 393 | 56% | 49% | +3.5% | +1.8% | 14 |
| 2022-01-21 to 2022-03-17 | 28 | 813 | 26% | 32% | −3.1% | −1.6% | 20 |
| 2022-04-22 to 2022-07-18 | 53 | 1,254 | 35% | 36% | −1.0% | −0.8% | 20 |
| 2022-08-26 to 2022-11-09 | 47 | 1,214 | 60% | 54% | +4.0% | +2.8% | 19 |
| 2023-03-13 to 2023-03-17 | 3 | 31 | 48% | 53% | +2.6% | +3.1% | 40 |
| 2025-03-10 to 2025-04-28 | 18 | 939 | 68% | 62% | +6.0% | +5.0% | 29 |
| 2026-03-20 to 2026-04-07 | 9 | 430 | 59% | 56% | +3.8% | +3.3% | 23 |

### S02 Pullback in an Uptrend

| Year of the signal | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Selection edge |
| :-- | --: | --: | --: | --: | --: | --: |
| 2018 | 309 | 42.4% | 36.9% | +0.92% | −0.36% | +1.28% |
| 2019 | 281 | 54.4% | 49.9% | +3.13% | +2.41% | +0.72% |
| 2020 | 482 | 51.2% | 45.0% | +2.26% | +1.12% | +1.14% |
| 2021 | 894 | 48.5% | 47.5% | +1.78% | +1.82% | −0.04% |
| 2022 | 109 | 19.3% | 19.1% | −4.42% | −4.31% | −0.12% |
| 2023 | 375 | 37.1% | 38.3% | −0.59% | −0.19% | −0.40% |
| 2024 | 733 | 49.7% | 51.9% | +1.92% | +2.57% | −0.65% |
| 2025 | 444 | 51.8% | 46.6% | +2.49% | +1.51% | +0.98% |
| 2026 | 238 | 48.3% | 41.1% | +1.94% | +0.41% | +1.53% |

### S03 Momentum Breakout

| Year of the signal | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Selection edge |
| :-- | --: | --: | --: | --: | --: | --: |
| 2018 | 1,028 | 33.5% | 30.3% | −1.15% | −1.37% | +0.23% |
| 2019 | 588 | 34.2% | 38.6% | −1.60% | −0.52% | −1.08% |
| 2020 | 427 | 11.5% | 9.6% | −7.59% | −8.07% | +0.48% |
| 2021 | 1,418 | 31.0% | 32.0% | −1.34% | −1.08% | −0.26% |
| 2022 | 66 | 13.6% | 12.0% | −6.28% | −6.80% | +0.53% |
| 2023 | 1,124 | 39.3% | 37.9% | +0.80% | +0.36% | +0.44% |
| 2024 | 2,664 | 40.6% | 39.4% | +0.97% | +0.62% | +0.35% |
| 2025 | 1,717 | 42.9% | 40.0% | +1.20% | +0.71% | +0.49% |
| 2026 | 900 | 42.8% | 36.7% | +1.34% | −0.23% | +1.57% |

### S04 Earnings-Surprise Drift

| Year of the signal | Trades | Target hit | Any stock, same day | Mean per trade | Any stock, same day (mean) | Selection edge |
| :-- | --: | --: | --: | --: | --: | --: |
| 2020 | 283 | 52.7% | 50.0% | +2.67% | +2.18% | +0.49% |
| 2021 | 320 | 40.6% | 37.4% | +0.02% | −0.28% | +0.30% |
| 2022 | 242 | 28.1% | 31.6% | −2.35% | −1.53% | −0.81% |
| 2023 | 281 | 50.9% | 47.3% | +2.10% | +1.68% | +0.42% |
| 2024 | 240 | 51.2% | 48.2% | +2.24% | +1.87% | +0.37% |
| 2025 | 295 | 55.9% | 49.6% | +3.18% | +2.22% | +0.95% |
| 2026 | 69 | 34.8% | 37.0% | −1.11% | −0.42% | −0.69% |

## Appendix C. Fundamental rules, trade by trade

Each table compares the trades of the technical module (own regime) that pass a fundamental rule with those that
fail it. "As modelled" matters: see `METHODOLOGY.md`, section 7, for how each rule was rebuilt.

### S00 Deep-Oversold (control)

| Fundamental rule (as modelled) | Trades where it can be evaluated | Pass rate | Trades passing / failing | Edge of passers | Edge of failers | Pass minus fail (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| T1 positive FCF | 100% | 86% | 14,521 / 2,409 | +0.08% | +0.24% | −0.16% (−1.02% to +1.19%) | 0.58 |
| T1 Altman Z > 3 (financials exempt) | 100% | 52% | 8,742 / 8,195 | +0.17% | +0.02% | +0.14% (−0.71% to +1.12%) | 0.36 |
| T1 leverage / coverage | 99% | 49% | 8,297 / 8,570 | +0.64% | −0.42% | +1.06% (−0.01% to +1.68%) | 0.026 |
| T1 3-yr EPS CAGR > 10 % | 93% | 43% | 6,853 / 8,922 | +0.10% | +0.07% | +0.03% (−0.33% to +0.60%) | 0.37 |
| T1 PEG proxy in (0, 1.5] | 97% | 52% | 8,581 / 7,861 | +0.18% | −0.01% | +0.19% (−0.09% to +0.75%) | 0.12 |
| T1 EV/EBITDA option A, B or C | 84% | 74% | 10,630 / 3,664 | +0.04% | −0.03% | +0.07% (−0.50% to +1.09%) | 0.38 |
| T2 D/E < 1 and current ratio > 1.2 | 99% | 40% | 6,703 / 10,168 | +0.37% | −0.08% | +0.45% (−0.50% to +0.97%) | 0.25 |
| T2 last quarter EPS beat | 95% | 67% | 10,850 / 5,314 | +0.18% | −0.15% | +0.33% (−0.25% to +1.12%) | 0.095 |
| T2 margins above 3-yr average | 96% | 69% | 11,194 / 5,094 | +0.12% | +0.09% | +0.03% (−0.47% to +0.67%) | 0.50 |
| T2 next earnings within 5 weeks | 81% | 20% | 2,748 / 10,971 | +0.36% | −0.07% | +0.42% (−0.86% to +1.53%) | 0.27 |
| T2 P/E (TTM) 12-25 | 84% | 34% | 4,859 / 9,356 | +0.19% | +0.02% | +0.17% (−0.54% to +0.58%) | 0.24 |
| T2 Zacks Rank 1 or 2 | 97% | 18% | 3,007 / 13,504 | +0.08% | +0.09% | −0.01% (−0.50% to +0.77%) | 0.52 |
| T2 VGM score A or B | 97% | 48% | 7,991 / 8,520 | +0.13% | +0.05% | +0.08% (−0.35% to +0.91%) | 0.42 |
| T2 FY1 consensus revised up (13 weeks) | 96% | 40% | 6,490 / 9,880 | +0.34% | −0.08% | +0.42% (−0.02% to +1.09%) | 0.029 |
| T2 3-yr weekly Sharpe > 0.7 | 94% | 12% | 1,906 / 13,999 | +0.39% | +0.03% | +0.35% (−0.74% to +1.75%) | 0.21 |
| T2 3-yr price return > 0 | 94% | 50% | 7,984 / 7,943 | +0.46% | −0.30% | +0.76% (+0.10% to +1.44%) | 0.018 |
| (financial company: exempt from the Altman gate, no substitute solvency score) | 100% | 21% | 3,627 / 13,346 | −0.55% | +0.28% | −0.83% (−1.98% to +1.02%) | 0.87 |
| T1 ALL modelled gates (unknown = fail) | 100% | 6% | 964 / 16,009 | +0.22% | +0.09% | +0.13% (−1.07% to +0.68%) | 0.31 |
| T1 ALL modelled gates (unknown = pass) | 100% | 7% | 1,205 / 15,768 | +0.37% | +0.08% | +0.29% (−0.80% to +0.90%) | 0.18 |
| T2 at least half of the modelled scored items | 100% | 33% | 5,555 / 11,418 | +0.50% | −0.10% | +0.60% (−0.28% to +1.38%) | 0.060 |

### S01 Early-Stage Recovery

| Fundamental rule (as modelled) | Trades where it can be evaluated | Pass rate | Trades passing / failing | Edge of passers | Edge of failers | Pass minus fail (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| T1 positive FCF | 100% | 85% | 4,464 / 759 | +0.42% | −0.43% | +0.85% (−0.03% to +1.67%) | 0.029 |
| T1 Altman Z > 3 (financials exempt) | 100% | 58% | 3,027 / 2,182 | +0.44% | +0.07% | +0.37% (−0.59% to +1.65%) | 0.20 |
| T1 leverage / coverage | 99% | 57% | 2,960 / 2,232 | +0.36% | +0.23% | +0.13% (−0.83% to +1.54%) | 0.36 |
| T1 3-yr EPS CAGR > 10 % | 93% | 42% | 2,022 / 2,832 | +0.34% | +0.44% | −0.10% (−0.65% to +0.44%) | 0.65 |
| T1 PEG proxy in (0, 1.5] | 97% | 43% | 2,159 / 2,891 | +0.53% | +0.10% | +0.43% (−0.20% to +1.57%) | 0.12 |
| T1 EV/EBITDA option A, B or C | 83% | 66% | 2,857 / 1,479 | +0.62% | +0.56% | +0.06% (−1.17% to +0.71%) | 0.47 |
| T2 D/E < 1 and current ratio > 1.2 | 99% | 44% | 2,268 / 2,924 | +0.08% | +0.48% | −0.40% (−1.39% to +1.03%) | 0.77 |
| T2 last quarter EPS beat | 95% | 68% | 3,381 / 1,578 | +0.49% | −0.13% | +0.62% (−0.10% to +1.51%) | 0.044 |
| T2 margins above 3-yr average | 97% | 71% | 3,572 / 1,476 | +0.23% | +0.62% | −0.38% (−1.36% to +0.23%) | 0.87 |
| T2 next earnings within 5 weeks | 91% | 52% | 2,463 / 2,298 | +0.62% | +0.09% | +0.53% (−0.79% to +1.72%) | 0.19 |
| T2 P/E (TTM) 12-25 | 84% | 36% | 1,594 / 2,808 | +1.11% | +0.18% | +0.93% (+0.43% to +1.43%) | 0.004 |
| T2 Zacks Rank 1 or 2 | 97% | 14% | 700 / 4,374 | +0.77% | +0.21% | +0.56% (+0.32% to +1.01%) | 0.002 |
| T2 VGM score A or B | 97% | 44% | 2,244 / 2,830 | +0.30% | +0.28% | +0.03% (−0.54% to +0.41%) | 0.47 |
| T2 FY1 consensus revised up (13 weeks) | 96% | 40% | 2,014 / 3,018 | +0.38% | +0.24% | +0.14% (−0.51% to +0.70%) | 0.23 |
| T2 3-yr weekly Sharpe > 0.7 | 94% | 17% | 852 / 4,060 | −0.26% | +0.52% | −0.78% (−1.80% to +0.63%) | 0.83 |
| T2 3-yr price return > 0 | 94% | 67% | 3,276 / 1,642 | +0.48% | +0.17% | +0.32% (−0.79% to +2.04%) | 0.26 |
| (financial company: exempt from the Altman gate, no substitute solvency score) | 100% | 20% | 1,041 / 4,184 | +0.87% | +0.15% | +0.72% (−0.84% to +2.89%) | 0.16 |
| T1 ALL modelled gates (unknown = fail) | 100% | 5% | 260 / 4,965 | −1.01% | +0.36% | −1.37% (−2.49% to +0.66%) | 0.92 |
| T1 ALL modelled gates (unknown = pass) | 100% | 6% | 321 / 4,904 | −0.42% | +0.34% | −0.76% (−1.58% to +0.42%) | 0.92 |
| T2 at least half of the modelled scored items | 100% | 44% | 2,322 / 2,903 | +0.60% | +0.05% | +0.55% (−0.09% to +1.29%) | 0.044 |

### S02 Pullback in an Uptrend

| Fundamental rule (as modelled) | Trades where it can be evaluated | Pass rate | Trades passing / failing | Edge of passers | Edge of failers | Pass minus fail (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| T1 positive FCF | 100% | 82% | 3,149 / 708 | +0.36% | +0.24% | +0.12% (−1.26% to +1.23%) | 0.42 |
| T1 Altman Z > 3 (financials exempt) | 100% | 62% | 2,388 / 1,466 | +0.20% | +0.53% | −0.33% (−1.26% to +0.54%) | 0.77 |
| T1 leverage / coverage | 100% | 59% | 2,270 / 1,585 | +0.01% | +0.79% | −0.78% (−1.46% to −0.07%) | 0.98 |
| T1 3-yr EPS CAGR > 10 % | 92% | 40% | 1,415 / 2,136 | +0.58% | +0.25% | +0.32% (−0.56% to +1.14%) | 0.24 |
| T1 PEG proxy in (0, 1.75] | 97% | 47% | 1,756 / 1,984 | +0.23% | +0.44% | −0.21% (−0.98% to +0.51%) | 0.73 |
| T1 EV/EBITDA <= 5-yr median (or C), not above P90 | 77% | 41% | 1,214 / 1,776 | +0.28% | +0.78% | −0.50% (−1.28% to +0.21%) | 0.92 |
| T2 D/E < 1 and current ratio > 1.2 | 100% | 50% | 1,925 / 1,931 | +0.16% | +0.50% | −0.34% (−1.13% to +0.36%) | 0.82 |
| T2 last quarter EPS beat | 95% | 79% | 2,889 / 787 | +0.47% | −0.19% | +0.67% (−0.28% to +1.49%) | 0.074 |
| T2 margins above 3-yr average | 96% | 70% | 2,587 / 1,127 | +0.17% | +0.69% | −0.51% (−1.45% to +0.29%) | 0.89 |
| T2 next earnings within 5 weeks | 79% | 48% | 1,461 / 1,593 | 0.00% | +0.27% | −0.27% (−1.19% to +0.77%) | 0.72 |
| T2 P/E (TTM) 12-25 | 75% | 35% | 1,020 / 1,888 | +0.18% | +0.70% | −0.52% (−1.32% to +0.20%) | 0.92 |
| T2 Zacks Rank 1 or 2 | 97% | 32% | 1,215 / 2,536 | +0.23% | +0.41% | −0.18% (−0.94% to +0.49%) | 0.70 |
| T2 VGM score A or B | 97% | 48% | 1,798 / 1,953 | +0.36% | +0.34% | +0.02% (−0.74% to +0.64%) | 0.46 |
| T2 FY1 consensus revised up (13 weeks) | 96% | 70% | 2,584 / 1,109 | +0.46% | +0.18% | +0.28% (−0.59% to +1.10%) | 0.26 |
| T2 3-yr weekly Sharpe > 0.7 | 94% | 32% | 1,181 / 2,453 | +0.54% | +0.26% | +0.28% (−0.76% to +1.29%) | 0.30 |
| T2 3-yr price return > 0 | 94% | 80% | 2,938 / 714 | +0.57% | −0.64% | +1.21% (+0.11% to +2.20%) | 0.016 |
| (financial company: exempt from the Altman gate, no substitute solvency score) | 100% | 14% | 549 / 3,316 | +1.15% | +0.19% | +0.96% (−1.08% to +3.07%) | 0.19 |
| T1 ALL modelled gates (unknown = fail) | 100% | 3% | 128 / 3,737 | −1.44% | +0.39% | −1.83% (−3.48% to −0.45%) | 0.99 |
| T1 ALL modelled gates (unknown = pass) | 100% | 5% | 185 / 3,680 | −1.36% | +0.42% | −1.78% (−3.31% to −0.47%) | 0.99 |
| T2 at least half of the modelled scored items | 100% | 62% | 2,392 / 1,473 | +0.40% | +0.22% | +0.17% (−0.67% to +0.89%) | 0.34 |

### S03 Momentum Breakout

| Fundamental rule (as modelled) | Trades where it can be evaluated | Pass rate | Trades passing / failing | Edge of passers | Edge of failers | Pass minus fail (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| T1 positive FCF | 100% | 78% | 7,735 / 2,178 | +0.19% | +0.75% | −0.56% (−1.85% to +0.72%) | 0.80 |
| T1 Altman Z > 3 (financials exempt) | 100% | 66% | 6,585 / 3,322 | +0.25% | +0.44% | −0.19% (−0.92% to +0.80%) | 0.68 |
| T1 leverage / coverage | 100% | 61% | 6,079 / 3,825 | +0.43% | +0.12% | +0.30% (−0.37% to +0.95%) | 0.17 |
| T1 3-yr EPS CAGR > 10 % | 90% | 39% | 3,449 / 5,495 | +0.20% | +0.33% | −0.13% (−0.77% to +0.64%) | 0.61 |
| T1 PEG proxy in (0, 2.0] | 96% | 44% | 4,167 / 5,364 | +0.24% | +0.34% | −0.10% (−1.10% to +0.79%) | 0.60 |
| T1 EV/EBITDA not above P90 (the exception for FY1 EBITDA growth above 25 % is not modelled) | 74% | 68% | 4,985 / 2,319 | +0.33% | +0.12% | +0.21% (−0.60% to +0.88%) | 0.31 |
| T1 FY1 EPS growth > 10 % | 96% | 41% | 3,873 / 5,689 | +0.56% | +0.11% | +0.45% (−0.06% to +0.99%) | 0.037 |
| T2 D/E < 1 and current ratio > 1.2 | 100% | 51% | 5,025 / 4,884 | +0.24% | +0.38% | −0.13% (−0.93% to +0.62%) | 0.61 |
| T2 last quarter EPS beat | 95% | 76% | 7,153 / 2,264 | +0.20% | +0.54% | −0.33% (−0.95% to +0.32%) | 0.84 |
| T2 margins above 3-yr average | 96% | 71% | 6,761 / 2,823 | +0.39% | 0.00% | +0.39% (−0.35% to +1.22%) | 0.17 |
| T2 next earnings within 5 weeks | 78% | 31% | 2,392 / 5,363 | +0.65% | +0.31% | +0.34% (−0.87% to +1.62%) | 0.33 |
| T2 P/E (TTM) 12-40 | 75% | 55% | 4,082 / 3,322 | +0.14% | +0.58% | −0.44% (−1.28% to +0.39%) | 0.85 |
| T2 Zacks Rank 1 or 2 | 96% | 30% | 2,833 / 6,750 | +0.40% | +0.28% | +0.12% (−0.36% to +0.64%) | 0.30 |
| T2 VGM score A or B | 96% | 42% | 3,998 / 5,585 | +0.57% | +0.13% | +0.44% (+0.01% to +0.87%) | 0.022 |
| T2 FY1 consensus revised up (13 weeks) | 95% | 64% | 6,051 / 3,391 | +0.48% | +0.02% | +0.46% (−0.02% to +1.07%) | 0.029 |
| T2 3-yr weekly Sharpe > 0.7 | 92% | 41% | 3,777 / 5,409 | +0.50% | +0.15% | +0.35% (−0.33% to +1.06%) | 0.15 |
| T2 3-yr price return > 0 | 93% | 84% | 7,793 / 1,430 | +0.47% | −0.77% | +1.24% (−0.19% to +2.62%) | 0.046 |
| (financial company: exempt from the Altman gate, no substitute solvency score) | 100% | 15% | 1,455 / 8,477 | +0.02% | +0.37% | −0.35% (−1.76% to +1.15%) | 0.68 |
| T1 ALL modelled gates (unknown = fail) | 100% | 2% | 216 / 9,716 | +1.18% | +0.30% | +0.88% (−0.46% to +2.08%) | 0.094 |
| T1 ALL modelled gates (unknown = pass) | 100% | 3% | 339 / 9,593 | +0.92% | +0.29% | +0.62% (−0.85% to +1.70%) | 0.17 |
| T2 at least half of the modelled scored items | 100% | 61% | 6,043 / 3,889 | +0.54% | −0.03% | +0.57% (−0.12% to +1.16%) | 0.051 |

### S04 Earnings-Surprise Drift

| Fundamental rule (as modelled) | Trades where it can be evaluated | Pass rate | Trades passing / failing | Edge of passers | Edge of failers | Pass minus fail (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: | --: |
| T1 positive FCF | 100% | 83% | 1,427 / 302 | +0.30% | +0.15% | +0.15% (−0.91% to +1.09%) | 0.39 |
| T1 Altman Z > 3 (financials exempt) | 100% | 62% | 1,081 / 649 | +0.57% | −0.21% | +0.78% (−0.31% to +1.85%) | 0.082 |
| T1 leverage / coverage | 100% | 64% | 1,109 / 615 | +0.45% | −0.06% | +0.51% (−0.57% to +1.73%) | 0.18 |
| T1 3-yr EPS CAGR > 10 % | 91% | 40% | 632 / 950 | +0.92% | −0.01% | +0.93% (+0.05% to +1.84%) | 0.019 |
| T1 PEG proxy in (0, 2.0] | 100% | 49% | 848 / 882 | +0.81% | −0.23% | +1.04% (−0.11% to +2.18%) | 0.040 |
| T1 EV/EBITDA not above P75 | 76% | 60% | 788 / 531 | +0.01% | +1.29% | −1.28% (−2.24% to −0.35%) | > 0.99 |
| T2 D/E < 1 and current ratio > 1.2 | 100% | 52% | 898 / 826 | +0.32% | +0.22% | +0.11% (−0.77% to +0.97%) | 0.38 |
| T2 last quarter EPS beat (not an S04 item: the prompt replaces it with free-cash-flow growth; not modelled) | 100% | 100% | 1,730 / 0 | +0.28% | n/a | n/a | n/a |
| T2 margins above 3-yr average | 97% | 70% | 1,168 / 505 | −0.04% | +1.09% | −1.13% (−2.42% to +0.08%) | 0.96 |
| T2 P/E (TTM) 12-25 | 76% | 29% | 385 / 929 | +0.30% | +0.49% | −0.19% (−1.25% to +0.95%) | 0.66 |
| T2 Zacks Rank 1 or 2 | 100% | 58% | 995 / 735 | +0.18% | +0.40% | −0.22% (−0.93% to +0.60%) | 0.72 |
| T2 VGM score A or B | 100% | 61% | 1,059 / 671 | +0.27% | +0.29% | −0.02% (−1.13% to +0.93%) | 0.51 |
| T2 FY1 consensus revised up (13 weeks) | 99% | 86% | 1,469 / 249 | +0.32% | −0.05% | +0.37% (−0.85% to +1.53%) | 0.26 |
| T2 3-yr weekly Sharpe > 0.7 | 93% | 34% | 548 / 1,067 | +0.20% | +0.42% | −0.23% (−1.24% to +0.64%) | 0.70 |
| T2 3-yr price return > 0 | 94% | 79% | 1,276 / 347 | +0.44% | −0.09% | +0.53% (−0.47% to +1.69%) | 0.16 |
| (financial company: exempt from the Altman gate, no substitute solvency score) | 100% | 10% | 177 / 1,553 | +1.33% | +0.16% | +1.18% (−0.21% to +2.53%) | 0.048 |
| T1 ALL modelled gates (unknown = fail) | 100% | 5% | 90 / 1,640 | +2.78% | +0.14% | +2.64% (+0.63% to +4.62%) | 0.004 |
| T1 ALL modelled gates (unknown = pass) | 100% | 7% | 117 / 1,613 | +1.66% | +0.18% | +1.49% (−0.37% to +3.38%) | 0.061 |
| T2 at least half of the modelled scored items | 100% | 73% | 1,265 / 465 | +0.29% | +0.24% | +0.05% (−1.06% to +1.01%) | 0.47 |

## Appendix D. Results by scorecard total

### S00 Deep-Oversold (control)

| Scorecard total | Share of trades | Trades | Target hit | Mean per trade | Selection edge |
| --: | --: | --: | --: | --: | --: |
| 0 | 26% | 4,452 | 39.0% | −0.56% | −0.20% |
| 1 | 45% | 7,559 | 47.2% | +1.28% | +0.25% |
| 2 | 23% | 3,973 | 41.9% | +0.05% | +0.07% |
| 3 | 5% | 891 | 39.2% | −0.60% | +0.33% |
| 4 | 1% | 98 | 33.7% | −1.62% | +1.13% |

| Scorecard item | Points | Share of trades that get it | Edge with the point | Edge without | Difference (95% range) | Share of resamples in which the point did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| RSI in a scored band | 2 | 89% | +0.14% | −0.22% | +0.36% (−0.74% to +1.52%) | 0.14 |
| Bullish RSI divergence | 1 | 32% | −0.03% | +0.16% | −0.20% (−0.60% to +0.80%) | 0.66 |
| Price stabilisation | 1 | 1% | −1.60% | +0.12% | −1.72% (−4.27% to −0.25%) | 0.98 |
| Capitulation volume exhausted | 1 | 13% | +0.02% | +0.11% | −0.09% (−0.56% to +1.36%) | 0.51 |

| Exclusion rule | Share of gate passers it flags: alone / with other rules too | Trades from the stock-days only this rule flags (traded on their own) | Edge of those trades | Edge of the kept trades | Kept minus those trades (95% range) | Share of resamples in which the rule did not help |
| :-- | --: | --: | --: | --: | --: | --: |
| RSI below 15 ("falling knife") | 2% / 2% | 691 | −0.53% | +0.10% | +0.63% (+0.24% to +3.29%) | 0.006 |
| More than 25% below the 50-day average | 13% / 14% | 2,837 | +0.78% | +0.10% | −0.68% (−1.83% to +1.38%) | 0.77 |

### S01 Early-Stage Recovery

| Scorecard total | Share of trades | Trades | Target hit | Mean per trade | Selection edge |
| --: | --: | --: | --: | --: | --: |
| 0 | 2% | 127 | 42.5% | +0.17% | −1.80% |
| 1 | 22% | 1,138 | 48.5% | +1.84% | −0.07% |
| 2 | 27% | 1,396 | 50.0% | +2.11% | +0.65% |
| 3 | 23% | 1,188 | 52.6% | +2.62% | +0.85% |
| 4 | 26% | 1,334 | 50.1% | +2.00% | +0.03% |
| 5 | 1% | 42 | 23.8% | −3.28% | −2.80% |

### S02 Pullback in an Uptrend

| Scorecard total | Share of trades | Trades | Target hit | Mean per trade | Selection edge |
| --: | --: | --: | --: | --: | --: |
| 1 | 2% | 74 | 52.7% | +2.62% | +0.63% |
| 2 | 11% | 413 | 50.4% | +2.13% | +1.02% |
| 3 | 17% | 640 | 43.9% | +1.04% | 0.00% |
| 4 | 22% | 835 | 47.4% | +1.55% | +0.47% |
| 5 | 44% | 1,697 | 48.3% | +1.72% | +0.24% |
| 6 | 5% | 206 | 44.2% | +0.77% | +0.05% |

### S03 Momentum Breakout

| Scorecard total | Share of trades | Trades | Target hit | Mean per trade | Selection edge |
| --: | --: | --: | --: | --: | --: |
| 0 | 0% | 9 | 0.0% | −10.18% | −8.78% |
| 1 | 1% | 139 | 30.2% | −2.36% | −1.87% |
| 2 | 8% | 771 | 35.5% | −0.42% | +0.17% |
| 3 | 23% | 2,314 | 37.5% | +0.11% | +0.61% |
| 4 | 36% | 3,591 | 35.8% | −0.37% | +0.13% |
| 5 | 25% | 2,460 | 39.4% | +0.34% | +0.56% |
| 6 | 7% | 648 | 38.3% | +0.12% | +0.17% |

### S04 Earnings-Surprise Drift

| Scorecard total | Share of trades | Trades | Target hit | Mean per trade | Selection edge |
| --: | --: | --: | --: | --: | --: |
| 0 | 1% | 14 | 21.4% | −3.05% | −4.12% |
| 1 | 4% | 72 | 52.8% | +2.70% | +1.41% |
| 2 | 16% | 276 | 48.9% | +1.86% | +0.65% |
| 3 | 31% | 536 | 45.1% | +1.09% | +0.03% |
| 4 | 34% | 582 | 47.4% | +1.33% | +0.45% |
| 5 | 14% | 250 | 43.2% | +0.63% | −0.10% |

## Appendix E. Exit rules by screen

Every exit rule is run with one position per stock, so the number of trades differs from rule to rule. "Random
same-day stocks" are five stocks drawn from the universe for each trade and bought at the same open with the same
exit rule. "Of similar volatility" restricts the draw to the fifth of the universe in which the pick's 60-session
volatility falls that day. A volatility-scaled bracket uses each stock's own average true range, for picks and for
random stocks.

### S00 Deep-Oversold (control)

| Exit rule, one position per stock | Trades | Mean per trade (95% range) | Winners | Target | Stop | Sessions held | Trades that were ever down 20% | Random same-day stocks, same exit | Picks minus random stocks (95% range) | Picks minus random stocks of similar volatility (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| +12% / −8% | 16,973 | +0.39% (−2.11% to +4.58%) | 44% | 43% | 56% | 11 | 0% | +0.31% | +0.08% (−0.25% to +0.68%) | +0.12% (−0.16% to +0.62%) |
| +15% / −10% | 15,128 | +0.74% (−2.46% to +6.04%) | 45% | 43% | 55% | 18 | 0% | +0.71% | +0.03% (−0.33% to +0.67%) | +0.12% (−0.19% to +0.65%) |
| +18% / −12% | 13,719 | +1.22% (−2.68% to +7.64%) | 46% | 43% | 53% | 25 | 0% | +1.18% | +0.05% (−0.43% to +0.82%) | +0.10% (−0.28% to +0.72%) |
| +24% / −16% | 11,781 | +2.45% (−2.40% to +10.33%) | 49% | 40% | 47% | 41 | 0% | +2.56% | −0.11% (−0.82% to +1.02%) | +0.03% (−0.55% to +1.01%) |
| +30% / −20% | 10,450 | +4.11% (−1.59% to +12.88%) | 53% | 36% | 40% | 56 | 0% | +4.19% | −0.08% (−1.16% to +1.61%) | +0.06% (−0.86% to +1.47%) |
| stop 2 × ATR, target 3 × ATR | 14,797 | +2.26% (+0.22% to +5.73%) | 48% | 47% | 52% | 14 | 1% | +1.65% | +0.61% (+0.10% to +0.94%) | +0.46% (+0.15% to +0.85%) |
| stop 3 × ATR, target 4.5 × ATR | 12,459 | +3.85% (+0.47% to +8.84%) | 49% | 46% | 50% | 31 | 6% | +3.45% | +0.40% (+0.06% to +0.79%) | +0.38% (−0.09% to +0.99%) |
| stop −8% only (no target) | 15,270 | +5.34% (+0.36% to +12.55%) | 28% | 0% | 71% | 47 | 0% | +4.42% | +0.92% (+0.06% to +1.40%) | +0.61% (−0.18% to +1.12%) |
| target +12% only (no stop) | 8,370 | +5.86% (+2.94% to +9.06%) | 80% | 76% | 0% | 54 | 29% | +5.68% | +0.17% (−0.58% to +0.93%) | +0.24% (−0.40% to +0.83%) |
| hold 21 sessions | 9,593 | +1.52% (−5.60% to +6.82%) | 59% | 0% | 0% | 21 | 19% | +1.26% | +0.26% (−0.16% to +0.59%) | +0.34% (−0.09% to +0.72%) |
| hold 63 sessions | 8,157 | +7.72% (+2.76% to +13.84%) | 65% | 0% | 0% | 63 | 30% | +7.51% | +0.21% (−0.97% to +1.10%) | +0.45% (−0.57% to +1.27%) |
| hold 126 sessions | 7,258 | +12.57% (+2.89% to +21.49%) | 65% | 0% | 0% | 125 | 40% | +12.39% | +0.18% (−1.22% to +1.65%) | +0.44% (−0.56% to +1.60%) |

### S01 Early-Stage Recovery

| Exit rule, one position per stock | Trades | Mean per trade (95% range) | Winners | Target | Stop | Sessions held | Trades that were ever down 20% | Random same-day stocks, same exit | Picks minus random stocks (95% range) | Picks minus random stocks of similar volatility (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| +12% / −8% | 5,225 | +2.05% (−1.16% to +5.28%) | 51% | 50% | 48% | 21 | 0% | +1.77% | +0.28% (−0.71% to +1.08%) | +0.17% (−0.50% to +0.72%) |
| +15% / −10% | 4,915 | +2.65% (−1.76% to +6.99%) | 52% | 48% | 46% | 32 | 0% | +2.30% | +0.35% (−1.00% to +1.54%) | +0.14% (−0.86% to +0.96%) |
| +18% / −12% | 4,709 | +3.19% (−2.06% to +8.30%) | 53% | 46% | 44% | 43 | 0% | +2.90% | +0.28% (−1.10% to +1.50%) | +0.01% (−1.13% to +0.85%) |
| +24% / −16% | 4,397 | +4.18% (−2.52% to +10.64%) | 55% | 39% | 38% | 64 | 0% | +4.07% | +0.11% (−1.73% to +1.89%) | −0.18% (−1.68% to +1.01%) |
| +30% / −20% | 4,191 | +4.88% (−2.62% to +12.00%) | 56% | 30% | 31% | 82 | 0% | +5.10% | −0.22% (−2.00% to +1.80%) | −0.35% (−1.84% to +0.88%) |
| stop 2 × ATR, target 3 × ATR | 5,302 | +2.49% (−0.96% to +7.22%) | 52% | 51% | 48% | 19 | 0% | +2.89% | −0.41% (−1.60% to +0.30%) | −0.04% (−0.64% to +0.38%) |
| stop 3 × ATR, target 4.5 × ATR | 4,787 | +4.03% (−1.50% to +10.41%) | 53% | 48% | 44% | 41 | 1% | +4.45% | −0.42% (−2.05% to +0.83%) | +0.02% (−0.82% to +0.60%) |
| stop −8% only (no target) | 5,017 | +3.24% (−2.56% to +11.18%) | 34% | 0% | 64% | 63 | 0% | +3.95% | −0.72% (−2.32% to +0.43%) | −0.45% (−1.65% to +0.09%) |
| target +12% only (no stop) | 4,097 | +5.01% (+0.39% to +8.77%) | 76% | 72% | 0% | 57 | 22% | +5.05% | −0.04% (−1.47% to +1.21%) | −0.01% (−1.03% to +0.73%) |
| hold 21 sessions | 4,807 | +3.34% (+0.17% to +6.19%) | 64% | 0% | 0% | 21 | 7% | +3.69% | −0.36% (−1.63% to +0.38%) | +0.03% (−0.65% to +0.35%) |
| hold 63 sessions | 4,394 | +5.43% (−3.10% to +13.16%) | 61% | 0% | 0% | 63 | 19% | +6.83% | −1.40% (−4.04% to +0.28%) | −0.65% (−2.60% to +0.55%) |
| hold 126 sessions | 3,775 | +7.74% (−0.48% to +16.73%) | 60% | 0% | 0% | 125 | 30% | +10.09% | −2.35% (−5.93% to +0.48%) | −1.30% (−2.73% to −0.19%) |

### S02 Pullback in an Uptrend

| Exit rule, one position per stock | Trades | Mean per trade (95% range) | Winners | Target | Stop | Sessions held | Trades that were ever down 20% | Random same-day stocks, same exit | Picks minus random stocks (95% range) | Picks minus random stocks of similar volatility (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| +12% / −8% | 3,865 | +1.58% (+0.32% to +2.82%) | 49% | 47% | 51% | 26 | 0% | +1.34% | +0.24% (−0.27% to +0.81%) | +0.42% (−0.09% to +0.98%) |
| +15% / −10% | 3,621 | +2.06% (+0.26% to +3.76%) | 50% | 46% | 49% | 37 | 0% | +1.79% | +0.27% (−0.29% to +0.91%) | +0.41% (−0.14% to +0.98%) |
| +18% / −12% | 3,487 | +2.56% (+0.06% to +4.86%) | 51% | 44% | 47% | 48 | 0% | +2.19% | +0.37% (−0.29% to +1.05%) | +0.47% (−0.20% to +1.14%) |
| +24% / −16% | 3,366 | +3.45% (−0.30% to +6.81%) | 53% | 36% | 40% | 68 | 0% | +2.70% | +0.75% (−0.11% to +1.66%) | +0.75% (−0.15% to +1.63%) |
| +30% / −20% | 3,315 | +4.06% (−0.32% to +8.08%) | 55% | 28% | 32% | 83 | 0% | +3.28% | +0.78% (−0.10% to +1.62%) | +0.80% (−0.18% to +1.71%) |
| stop 2 × ATR, target 3 × ATR | 4,105 | +1.15% (+0.08% to +2.27%) | 48% | 48% | 52% | 15 | 0% | +0.89% | +0.25% (−0.15% to +0.69%) | +0.49% (+0.03% to +1.02%) |
| stop 3 × ATR, target 4.5 × ATR | 3,598 | +2.31% (+0.51% to +4.19%) | 50% | 49% | 49% | 31 | 0% | +1.63% | +0.68% (+0.07% to +1.28%) | +0.88% (+0.20% to +1.56%) |
| stop −8% only (no target) | 3,486 | +3.57% (−0.14% to +7.36%) | 32% | 0% | 67% | 63 | 0% | +3.18% | +0.39% (−0.49% to +1.35%) | +0.83% (−0.14% to +1.80%) |
| target +12% only (no stop) | 3,607 | +4.29% (+2.42% to +5.88%) | 75% | 69% | 0% | 65 | 24% | +3.20% | +1.08% (+0.31% to +1.96%) | +1.04% (+0.35% to +1.72%) |
| hold 21 sessions | 3,964 | +1.67% (−0.52% to +3.54%) | 55% | 0% | 0% | 21 | 6% | +1.12% | +0.55% (+0.01% to +1.08%) | +0.76% (+0.17% to +1.38%) |
| hold 63 sessions | 3,401 | +3.57% (−0.27% to +7.05%) | 55% | 0% | 0% | 63 | 20% | +3.28% | +0.29% (−0.84% to +1.40%) | +0.19% (−1.42% to +1.47%) |
| hold 126 sessions | 3,217 | +7.98% (+3.04% to +12.72%) | 60% | 0% | 0% | 125 | 33% | +7.27% | +0.71% (−1.59% to +2.71%) | +1.18% (−0.75% to +2.90%) |

### S03 Momentum Breakout

| Exit rule, one position per stock | Trades | Mean per trade (95% range) | Winners | Target | Stop | Sessions held | Trades that were ever down 20% | Random same-day stocks, same exit | Picks minus random stocks (95% range) | Picks minus random stocks of similar volatility (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| +12% / −8% | 10,906 | −0.23% (−1.55% to +0.86%) | 40% | 38% | 59% | 27 | 0% | −0.28% | +0.05% (−0.22% to +0.35%) | +0.18% (−0.18% to +0.55%) |
| +15% / −10% | 9,932 | −0.09% (−2.05% to +1.47%) | 41% | 37% | 57% | 38 | 0% | −0.33% | +0.24% (−0.15% to +0.63%) | +0.42% (−0.08% to +0.87%) |
| +18% / −12% | 9,232 | −0.13% (−2.75% to +1.96%) | 42% | 34% | 55% | 48 | 0% | −0.46% | +0.33% (−0.14% to +0.79%) | +0.54% (−0.03% to +1.13%) |
| +24% / −16% | 8,380 | +0.07% (−3.85% to +3.24%) | 44% | 29% | 48% | 66 | 0% | −0.69% | +0.76% (0.00% to +1.50%) | +1.15% (+0.25% to +2.07%) |
| +30% / −20% | 7,897 | −0.02% (−5.10% to +4.16%) | 46% | 23% | 42% | 79 | 0% | −0.95% | +0.93% (−0.07% to +2.01%) | +1.36% (+0.19% to +2.60%) |
| stop 2 × ATR, target 3 × ATR | 12,336 | −0.16% (−0.98% to +0.47%) | 40% | 39% | 60% | 16 | 0% | −0.50% | +0.34% (+0.08% to +0.61%) | +0.27% (+0.02% to +0.54%) |
| stop 3 × ATR, target 4.5 × ATR | 10,461 | −0.01% (−1.61% to +1.27%) | 41% | 39% | 59% | 28 | 1% | −0.51% | +0.50% (+0.07% to +0.94%) | +0.51% (+0.11% to +0.91%) |
| stop −8% only (no target) | 8,111 | +0.08% (−3.10% to +3.12%) | 24% | 0% | 74% | 55 | 0% | −0.52% | +0.59% (−0.18% to +1.58%) | +0.79% (+0.11% to +1.55%) |
| target +12% only (no stop) | 10,034 | +1.19% (−1.82% to +3.49%) | 67% | 61% | 0% | 74 | 32% | +0.32% | +0.87% (+0.26% to +1.47%) | +1.03% (+0.29% to +1.67%) |
| hold 21 sessions | 10,330 | −0.36% (−2.20% to +1.02%) | 49% | 0% | 0% | 21 | 8% | −0.86% | +0.50% (+0.07% to +0.99%) | +0.38% (−0.03% to +0.86%) |
| hold 63 sessions | 8,215 | +0.31% (−3.89% to +3.79%) | 50% | 0% | 0% | 63 | 25% | −1.14% | +1.45% (+0.60% to +2.46%) | +1.45% (+0.61% to +2.37%) |
| hold 126 sessions | 6,927 | +2.44% (−3.08% to +7.58%) | 51% | 0% | 0% | 124 | 43% | +0.75% | +1.69% (+0.53% to +3.15%) | +1.90% (+0.52% to +3.60%) |

### S04 Earnings-Surprise Drift

| Exit rule, one position per stock | Trades | Mean per trade (95% range) | Winners | Target | Stop | Sessions held | Trades that were ever down 20% | Random same-day stocks, same exit | Picks minus random stocks (95% range) | Picks minus random stocks of similar volatility (95% range) |
| :-- | --: | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| +12% / −8% | 1,730 | +1.26% (−0.38% to +2.83%) | 47% | 46% | 53% | 26 | 0% | +1.03% | +0.23% (−0.38% to +0.84%) | +0.20% (−0.41% to +0.76%) |
| +15% / −10% | 1,685 | +1.95% (−0.14% to +3.93%) | 49% | 46% | 50% | 36 | 0% | +1.71% | +0.24% (−0.43% to +0.87%) | +0.18% (−0.59% to +0.81%) |
| +18% / −12% | 1,657 | +2.54% (+0.02% to +4.87%) | 50% | 45% | 47% | 47 | 0% | +2.33% | +0.22% (−0.52% to +0.87%) | +0.33% (−0.46% to +1.00%) |
| +24% / −16% | 1,619 | +3.79% (+0.03% to +7.31%) | 53% | 40% | 40% | 66 | 0% | +3.53% | +0.26% (−0.77% to +1.22%) | +0.52% (−0.69% to +1.55%) |
| +30% / −20% | 1,592 | +4.96% (+0.39% to +9.41%) | 55% | 33% | 33% | 82 | 0% | +4.45% | +0.51% (−0.47% to +1.43%) | +0.43% (−0.62% to +1.38%) |
| stop 2 × ATR, target 3 × ATR | 1,729 | +1.24% (−0.39% to +2.75%) | 46% | 46% | 54% | 20 | 0% | +1.00% | +0.24% (−0.36% to +0.82%) | +0.15% (−0.31% to +0.53%) |
| stop 3 × ATR, target 4.5 × ATR | 1,659 | +2.62% (+0.02% to +4.99%) | 50% | 48% | 50% | 38 | 1% | +2.34% | +0.28% (−0.64% to +1.15%) | +0.38% (−0.64% to +1.29%) |
| stop −8% only (no target) | 1,633 | +5.00% (+0.20% to +9.66%) | 31% | 0% | 69% | 62 | 0% | +3.77% | +1.24% (−0.56% to +3.14%) | +1.71% (+0.06% to +3.53%) |
| target +12% only (no stop) | 1,641 | +3.94% (+0.95% to +6.49%) | 76% | 71% | 0% | 66 | 25% | +3.36% | +0.58% (−0.09% to +1.17%) | +0.67% (−0.01% to +1.32%) |
| hold 21 sessions | 1,664 | +1.85% (0.00% to +3.51%) | 57% | 0% | 0% | 21 | 6% | +1.56% | +0.29% (−0.36% to +0.89%) | +0.57% (+0.05% to +1.06%) |
| hold 63 sessions | 1,645 | +5.49% (+2.22% to +8.62%) | 58% | 0% | 0% | 63 | 21% | +4.72% | +0.77% (−0.34% to +1.92%) | +1.14% (+0.06% to +2.22%) |
| hold 126 sessions | 1,518 | +10.06% (+2.87% to +16.95%) | 60% | 0% | 0% | 126 | 35% | +8.26% | +1.80% (+0.30% to +3.39%) | +2.44% (+0.68% to +4.22%) |
