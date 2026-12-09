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
for all five, between {{ spct(min(PT(k).excess for k in KEYS), 1) }} and {{ spct(max(PT(k).excess for k in KEYS), 1) }} per trade, which is too small to tell apart from zero with eight years of
data. And traded with their brackets, none of the five did better than simply holding the S&P 500 over the same days
(only S04 with its fundamental gates kept was ahead, and its average trade also had a range above zero, on {{ num(T1('S04', 'unknown = fail').n_trades) }} to
{{ num(T1('S04', 'unknown = pass').n_trades) }} trades, an exploratory result; section 9.7).{{ check(all(T1('S04', u).mean_lo > 0 and T1('S04', u).vs_mkt > 0 for u in ('unknown = pass', 'unknown = fail')), 'gated S04: mean range above zero and ahead of the index under both readings') }}
S01's {{ spct(H('S01')['mean']) }} per trade, the largest figure in the table, rests on a few panic bursts: counted once per signal month it is
{{ spct(H('S01').mo_mean) }}.
{{ check(all(PT(k).excess > 0 for k in KEYS), 'all five selection edges positive') }}{{ check(0 < H('S02').mean_lo < 0.005 and H('S02').day_mean_lo < 0 < H('S02').day_mean, 'S02 mean: range only just above zero per trade, reaches zero per session') }}{{ check(all(PT(k).ex_lo < 0 for k in KEYS), 'all five edge ranges include zero') }}{{ check(all(H(k).vs_mkt < 0 for k in KEYS), 'no screen ahead of the index per bracket trade') }}{{ check(H('S01')['mean'] == max(H(k)['mean'] for k in KEYS) and H('S01').mo_mean < H('S01')['mean'] / 2, 'S01 largest mean, much lower per signal month') }}

What was tested is the rule-based part of each prompt: the universe filter, the technical or earnings module (hard
gates, exclusions, scorecard), the fundamental hard gates that can be rebuilt from history, and the bracket exit. It was
run on about {{ num(round(FU('S02', 'technical module', 'ALL').universe_names, -2)) }} liquid US stocks a day from March 2018 to May 2026, each prompt in the market regime its own
regime table assigns it to. The language model's own judgment, analyst price targets, broker ratings and London-listed stocks
could not be tested.

**The table below buys every stock that passed a prompt's technical module on the day** (a median of
{{ dec(FU('S01', 'technical module')['median'], 0) }} a session for S01, {{ dec(FU('S02', 'technical module')['median'], 0) }} for S02, {{ dec(FU('S03', 'technical module')['median'], 0) }} for S03 and {{ dec(FU('S04', 'technical module')['median'], 0) }} for S04), before the fundamental gates and the
ranking. The prompts themselves keep only the stocks that pass every hard gate, rank them, and write their full
report, with entry, target and stop, on the first. Rebuilt as far as the data allow (without the analyst targets),
that one stock did worse than the table for S01 and S02. On the sessions on which anything passed every rebuilt gate
({{ pct(1 - FU('S01', 'unknown = pass').share_zero, 0) }} of S01's sessions, {{ pct(1 - FU('S02', 'unknown = pass').share_zero, 0) }} of S02's), it lost {{ pp(abs(TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'])) }}% and {{ pp(abs(TN('S02', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'])) }}% per trade and trailed
any stock bought the same day by {{ pp(abs(TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess)) }} points (range {{ rng(TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo, TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi, 2, pts) }}) and {{ pp(abs(TN('S02', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess)) }} points
(range {{ rng(TN('S02', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo, TN('S02', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi, 2, pts) }}). For S04 it did better ({{ spct(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean']) }} per trade, {{ pp(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess) }} points ahead of any
stock, range {{ rng(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo, TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi, 2, pts) }}, on {{ num(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades) }} trades); for S03 it broke even ({{ spct(TN('S03', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean']) }} per
trade), as the table does; for the oversold prompt it made {{ spct(TN('S00', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean']) }} per trade, {{ pp(TN('S00', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess) }} points ahead of any stock (not
confirmed). On the other sessions the prompts report on the closest miss instead (a "Soft Pass"), which could not be
tested. These checks are exploratory and rest on {{ num(min(TN(k, 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades for k in NEW)) }} to {{ num(max(TN(k, 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades for k in NEW)) }} trades (section 6.3).
{{ check(all(TN(k, 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'] < 0 and TN(k, 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess < H(k).excess for k in ('S01', 'S02')) and TN('S02', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi < 0 and TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo < 0 < TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi, 'full-gate first pick: S01 and S02 below the table, S02 range below zero') }}{{ check(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'] > H('S04')['mean'] and TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo < 0 and abs(TN('S03', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean']) < 0.002 and TN('S00', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo < 0 < TN('S00', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess, 'full-gate first pick: S04 better (unconfirmed), S03 about zero, S00 ahead (unconfirmed)') }}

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
| **S01 Early-Stage Recovery** | panic sessions (R1), {{ num(H('S01').n_trades) }} trades | {{ pct(H('S01').target) }} / {{ est(H('S01')['mean'], H('S01').mean_lo, H('S01').mean_hi) }} | {{ pct(H('S01').base_target) }} / {{ spct(H('S01').base) }} | {{ est(H('S01').excess, H('S01').ex_lo, H('S01').ex_hi) }} | {{ est(H('S01').vs_mkt, H('S01').vs_mkt_lo, H('S01').vs_mkt_hi) }} | Rose with the rebound from panic, as the oversold picks do, but its average trade cannot be told from zero. No selection advantage shown. Weaker in the quiet downtrend. In the weeks after a panic, when its list is longest, the picks lost {{ pp(abs(S('S01', 'split: index back above')['mean'])) }}% per trade once the index was back above its 200-day average, and trailed any stock; the prompt's own table calls those days off-regime but still lets it run. |
| **S02 Pullback in an Uptrend** | uptrend sessions (R3, R4), {{ num(H('S02').n_trades) }} trades | {{ pct(H('S02').target) }} / {{ est(H('S02')['mean'], H('S02').mean_lo, H('S02').mean_hi) }} | {{ pct(H('S02').base_target) }} / {{ spct(H('S02').base) }} | {{ est(H('S02').excess, H('S02').ex_lo, H('S02').ex_hi) }} | {{ est(H('S02').vs_mkt, H('S02').vs_mkt_lo, H('S02').vs_mkt_hi) }} | The steadiest of the five: the only one whose average trade has a range above zero, earned mostly in the nervous uptrend (R3: {{ spct(H('S02', 'A', 'R3')['mean']) }} per trade; calm uptrend, R4: {{ spct(H('S02', 'A', 'R4')['mean']) }}, not distinguishable from zero). Any stock bought on the same days made nearly as much. Stocks that were themselves in an uptrend (above their 200-day average, 50-day above the 200-day) made {{ spct(X2('A', 'uptrend stocks').base) }}, about as much as the picks: no advantage of the pullback pattern over a plain trend filter was shown. |
| **S03 Momentum Breakout** | calm-uptrend sessions (R4), {{ num(H('S03').n_trades) }} trades | {{ pct(H('S03').target) }} / {{ est(H('S03')['mean'], H('S03').mean_lo, H('S03').mean_hi) }} | {{ pct(H('S03').base_target) }} / {{ spct(H('S03').base) }} | {{ est(H('S03').excess, H('S03').ex_lo, H('S03').ex_hi) }} | {{ est(H('S03').vs_mkt, H('S03').vs_mkt_lo, H('S03').vs_mkt_hi) }} | Broke even with its +15% / −10% bracket. The calm uptrend it is assigned to is, with the quiet downtrend, the weakest regime for bracket trades. Held for six months, the picks beat the average stock (exploratory) but trailed the S&P 500 by {{ pp(abs(F('S03', 126).excess_vs_index), 1) }} points (range {{ rng(F('S03', 126).ix_lo, F('S03', 126).ix_hi, 1, pts) }}). |
| **S04 Earnings-Surprise Drift** | earnings-season weeks, any regime, {{ num(H('S04').n_trades) }} trades | {{ pct(H('S04').target) }} / {{ est(H('S04')['mean'], H('S04').mean_lo, H('S04').mean_hi) }} | {{ pct(H('S04').base_target) }} / {{ spct(H('S04').base) }} | {{ est(H('S04').excess, H('S04').ex_lo, H('S04').ex_hi) }} | {{ est(H('S04').vs_mkt, H('S04').vs_mkt_lo, H('S04').vs_mkt_hi) }} | Made money on average, but its range includes zero, and it lost money in the two downtrend regimes (mostly in 2022). Advantage over any stock not confirmed. Held for six months, the picks beat the average stock (exploratory) and were {{ pp(F('S04', 126).excess_vs_index, 1) }} points ahead of the S&P 500 (range {{ rng(F('S04', 126).ix_lo, F('S04', 126).ix_hi, 1, pts) }}). |
| *S00 Deep-Oversold (your trusted prompt, as control)* | panic sessions (R1), {{ num(H('S00').n_trades) }} trades | {{ pct(H('S00').target) }} / {{ est(H('S00')['mean'], H('S00').mean_lo, H('S00').mean_hi) }} | {{ pct(H('S00').base_target) }} / {{ spct(H('S00').base) }} | {{ est(H('S00').excess, H('S00').ex_lo, H('S00').ex_hi) }} | {{ est(H('S00').vs_mkt, H('S00').vs_mkt_lo, H('S00').vs_mkt_hi) }} | Made money in {{ episodes_up('S00')[0] }} of {{ episodes_up('S00')[1] }} panic episodes, which matches your experience; so did the average stock bought on those days. The exception was the largest: in the 2020 crash it kept buying as the market kept falling, placing {{ pct(EP('S00', '2020').n_trades / H('S00').n_trades, 0) }} of all its panic trades and losing {{ pp(abs(EP('S00', '2020')['mean']), 1) }}% per trade. |

"Target reached first" is the share of trades that hit the profit target (+12%, for S03 +15%) before the stop (−8%,
for S03 −10%). Compare each row with the "any liquid stock" column beside it, not with the other rows: most rows
differ in bracket or regime. That holds even for S00 and S01, which share the panic regime and the bracket. S01's
higher figures come from the days it traded, not from better picks: S00 placed {{ num(EP('S00', '2020').n_trades) }} of its trades in the
February to June 2020 crash, S01 only {{ num(EP('S01', '2020').n_trades) }}. Counted once per session the two are level ({{ pct(H('S00').day_target, 0) }} and
{{ pct(H('S01').day_target, 0) }} of trades reached the target; {{ spct(H('S00').day_mean) }} and {{ spct(H('S01').day_mean) }} per session), and outside that episode the oversold picks reached
the target more often ({{ pct((H('S00').target * H('S00').n_trades - EP('S00', '2020').target * EP('S00', '2020').n_trades) / (H('S00').n_trades - EP('S00', '2020').n_trades), 0) }} against {{ pct((H('S01').target * H('S01').n_trades - EP('S01', '2020').target * EP('S01', '2020').n_trades) / (H('S01').n_trades - EP('S01', '2020').n_trades), 0) }}). The S&P 500 column compares each trade with the index
(SPY, dividends included) from the same open to the same close. In these years the S&P 500, which weights large
companies more, beat the average liquid stock, so beating "any liquid stock" is not the same as beating an index fund.
{{ check(H('S02').mean_lo > 0 and all(H(k).mean_lo < 0 for k in ('S00', 'S01', 'S03', 'S04')), 'only S02 mean range above zero') }}{{ check(H('S01')['mean'] > 0 and H('S04')['mean'] > 0 and abs(H('S03')['mean']) < 0.005, 'S01 and S04 positive on average, S03 about zero') }}{{ check(H('S02').base_lo > 0, 'S02 same-day universe: mean range above zero') }}{{ check(episodes_base_up('S00') == episodes_up('S00'), 'S00: the average stock made money in as many episodes as the picks') }}{{ check(episodes_up('S00')[1] - episodes_up('S00')[0] == 1 and EP('S00', '2020')['mean'] < 0 and EP('S00', '2020').n_trades > H('S00').n_trades / 3, 'S00: the one losing episode is 2020, the largest') }}{{ check(H('S02', 'A', 'R3').mean_lo > 0 and H('S02', 'A', 'R4').mean_lo < 0 < H('S02', 'A', 'R4')['mean'] and abs(X2('A', 'uptrend stocks').excess) < 0.002, 'S02: R3 carries it, R4 unconfirmed, uptrend stocks level') }}{{ check(S('S01', 'split: index back above')['mean'] < 0 and S('S01', 'split: index back above').excess < 0, 'S01 after a panic, index back above: loss, behind any stock') }}{{ check(F('S03', 126).excess_vs_index < 0 < F('S03', 126).ix_hi and F('S04', 126).ix_lo < 0 < F('S04', 126).excess_vs_index, 'six-month hold vs index: S03 behind, S04 ahead, neither confirmed') }}{{ check(H('S04', 'A', 'R1')['mean'] < 0 and H('S04', 'A', 'R2')['mean'] < 0 and int(H('S04', 'A', 'R1').top_year) == 2022 and int(H('S04', 'A', 'R2').top_year) == 2022, 'S04 lost in the downtrend regimes, mostly 2022') }}{{ check(abs(H('S00').day_target - H('S01').day_target) < 0.02 and H('S01').target > H('S00').target + 0.03, 'S00 and S01 level per signal day') }}{{ check(B('ALL').mkt_fwd126 > B('ALL').fwd126, 'S&P 500 ahead of the average stock over the window') }}

**Prompt by prompt** (details in section 9.7). "Use" means: expect what the regime gives any liquid stock, as with
the oversold prompt, and not more.

* **S01:** only at small size, as a second way to buy the panic the oversold prompt buys, preferably on panic
  sessions; no trades once the index is back above its 200-day average. In the quiet downtrend its result depends on
  how the trades are weighted: {{ spct(H('S01', 'A', 'SECONDARY')['mean']) }} per trade, carried by the busiest sessions, but {{ spct(H('S01', 'A', 'SECONDARY').day_mean) }} per session and
  {{ spct(H('S01', 'A', 'SECONDARY').mo_mean) }} per signal month, none of them confirmed. Leaving that regime out is a precaution, not a measured
  difference.{{ check(H('S01', 'A', 'SECONDARY').mean_lo < 0 < H('S01', 'A', 'SECONDARY')['mean'] and H('S01', 'A', 'SECONDARY').day_mean_lo < 0 < H('S01', 'A', 'SECONDARY').day_mean_hi and abs(H('S01', 'A', 'SECONDARY').day_mean) < 0.003 and H('S01', 'A', 'SECONDARY').mo_mean > 0.01 and H('S01').day_mean > 0.01, 'S01 R2: positive per trade and per month, about zero per session, none confirmed') }}
* **S02:** yes, traded simply (next open, +12% / −8%, without its extra entry and exit rules or its fundamental hard
  gates, the form tested). It has the most support of the four and earned mostly in nervous uptrends (R3); in calm
  uptrends (R4) expect little: {{ est(H('S02', 'A', 'R4')['mean'], H('S02', 'A', 'R4').mean_lo, H('S02', 'A', 'R4').mean_hi) }} per trade, about what any stock made there.{{ check(H('S02', 'A', 'R4').mean_lo < 0 and abs(H('S02', 'A', 'R4')['mean'] - H('S02', 'A', 'R4').base) < 0.003, 'S02 R4: unconfirmed, close to any stock') }}
* **S03:** not yet, in either its written or its simple form; it needs a new exit and a forward test.
* **S04:** only at small size, as a forward test, with its fundamental gates kept, preferably in uptrend regimes and
  without the gap-floor exit.
* **For all four:** buy every passer, or a random choice among them, not the stock the prompt ranks first. One
  technical passer chosen at random each session made about {{ spct((TN('S02', 'random', 1)['mean'] + TN('S04', 'random', 1)['mean']) / 2, 1) }} per trade in S02 and S04 (section 6.3), less than
  the per-trade averages in the table, which count busy sessions more; with S04's fundamental gates kept, as
  recommended, one full passer chosen at random made {{ spct(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'], 1) }} per trade, but on only about {{ num(round(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades)) }} trades
  (section 9.7). Per session, none of the four new prompts' technical modules has an average trade with a range
  above zero, S02's included ({{ esti(H('S02').day_mean, H('S02').day_mean_lo, H('S02').day_mean_hi) }}).
{{ check(all(H(k).day_mean_lo < 0 for k in NEW) and H('S02').day_mean > 0, 'per session: no technical module has a mean range above zero') }}{{ check(all(abs(TN(k, 'random', 1)['mean'] - 0.0105) < 0.002 and TN(k, 'random', 1)['mean'] < H(k)['mean'] for k in ('S02', 'S04')), 'one random passer: about +1% per trade in S02 and S04, below the table') }}

![Share of trades that reached the target before the stop, picks against all stocks bought the same day](results/figures/fig1_hit_rates.png)

### Six things the back-test shows

1. **In this sample, the day a stock was bought mattered far more than which stock was bought, but the regime label
   captures only a small part of that.** A randomly chosen liquid stock bought with the +12% / −8% bracket reached its
   target in {{ pct(B('R1').target_12_8, 0) }} of trades when bought in a panic session (R1), {{ pct(B('R3').target_12_8, 0) }} in a nervous uptrend (R3), and only
   {{ pct(B('R2').target_12_8, 0) }} and {{ pct(B('R4').target_12_8, 0) }} in a quiet downtrend (R2) and a calm uptrend (R4). That spread of about {{ dec((max(B(g).target_12_8 for g in ('R1', 'R2', 'R3', 'R4')) - min(B(g).target_12_8 for g in ('R1', 'R2', 'R3', 'R4'))) * 100, 0) }} points is
   several times the {{ dec(min(PT(k).hit_edge for k in KEYS) * 100, 0) }} to {{ dec(max(PT(k).hit_edge for k in KEYS) * 100, 0) }} points by which any screen's picks beat the stocks around them, but it is
   uncertain: only the gap between the nervous and the calm uptrend ({{ pts(RD('R3', 'R4')['diff']) }} points, range {{ pts(RD('R3', 'R4').diff_lo) }} to
   {{ pts(RD('R3', 'R4').diff_hi) }}) has a range above zero, and it shrank from about {{ dec((RD('R3', 'R4').a_early - RD('R3', 'R4').b_early) * 100, 0) }} points in 2018 to 2022 to about
   {{ dec((RD('R3', 'R4').a_late - RD('R3', 'R4').b_late) * 100, 0) }} from 2023 on. Within every regime there were good and bad days to buy: the label explains only
   about {{ pct(RD('R1', 'R4').r2_sessions, 0) }} of the session-to-session variation in the target rate of any stock (section 3). In practice the regime
   step is worth keeping as a filter that keeps a screen out of conditions where it did badly, above all S01 in the
   uptrend regimes (section 9.1), not as a timing tool.{{ check(RD('R3', 'R4').diff_lo > 0 and all(RD(a, b).diff_lo < 0 for a, b in (('R1', 'R4'), ('R1', 'R2'), ('R1', 'R3'), ('R2', 'R4'), ('R2', 'R3'))), 'only R3 minus R4 excludes zero') }}{{ check(RD('R3', 'R4').a_early - RD('R3', 'R4').b_early > 0.1 and RD('R3', 'R4').a_late - RD('R3', 'R4').b_late < 0.05, 'R3-R4 gap shrank after 2022') }}{{ check(RD('R1', 'R4').r2_sessions < 0.1, 'regime explains under a tenth of session variation') }}
2. **Selection adds a small amount that the data cannot confirm.** Pooled over the four new prompts, the picks beat
   any stock bought the same day by {{ est(FAM('excess').estimate, FAM('excess').lo, FAM('excess').hi) }} per trade and reached their
   target {{ pp(FAM('hit_edge').estimate, 1) }} points more often ({{ pts(FAM('hit_edge').lo) }} to {{ pts(FAM('hit_edge').hi) }}). Measured against stocks of similar volatility instead,
   the four edges average {{ spct(sum(S(k, 'same volatility').excess for k in NEW) / 4) }} ({{ spct(sum(PT(k).excess for k in NEW) / 4) }} against any stock), so the lead does not come from simply moving more.
   The higher target rate has a range above zero, but it was not the test fixed in advance: treat it as a lead to
   check in live use, not as proof. **Traded with the bracket, none of the four beat simply holding the S&P 500 over
   the same days:** the index made {{ pp(abs(H('S02').vs_mkt)) }} (S02), {{ pp(abs(H('S04').vs_mkt)) }} (S04), {{ pp(abs(H('S01').vs_mkt)) }} (S01) and {{ pp(abs(H('S03').vs_mkt)) }} (S03) points more per
   trade. Only S03's shortfall has a range that excludes zero, and only just ({{ rng(H('S03').vs_mkt_lo, H('S03').vs_mkt_hi, 2, pts) }}).{{ check(all(PT(k).vs_mkt < 0 for k in NEW), 'no new screen ahead of the index') }}{{ check(FAM('hit_edge').lo > 0 and FAM('excess').lo < 0, 'family: hit edge range above zero, return edge not') }}{{ check(abs(sum(S(k, 'same volatility').excess for k in NEW) / 4 - sum(PT(k).excess for k in NEW) / 4) < 0.001, 'same-volatility baseline: about the same edge') }}{{ check(H('S03').vs_mkt_hi < 0 and H('S03').vs_mkt_hi > -0.001 and all(H(k).vs_mkt_hi > 0 for k in ('S01', 'S02', 'S04')) and H('S02').vs_mkt > H('S04').vs_mkt > H('S01').vs_mkt > H('S03').vs_mkt, 'vs index: only S03 range below zero, only just; order S02, S04, S01, S03') }}
3. **The oversold prompt is no different.** Its picks made money in most panic episodes, as you observed, and so did
   the stocks it did not pick: the picks' advantage is {{ est(PT('S00').excess, PT('S00').ex_lo, PT('S00').ex_hi) }} per trade. What you have seen working
   in panics is mostly "buy liquid stocks in a panic". But the oversold prompt has no regime table, and its
   RSI-below-30 gate is not confined to selloffs: it finds more names on a panic day (a median of
   {{ dec(FU('S00', 'technical module')['median'], 0) }}, against {{ dec(min(FU('S00', 'technical module', g)['median'] for g in ('R2', 'R3', 'R4')), 0) }} to {{ dec(max(FU('S00', 'technical module', g)['median'] for g in ('R2', 'R3', 'R4')), 0) }} in the other regimes), but panic days are rare, so {{ pct(1 - H('S00', 'A', 'R1').n_signals / H('S00', 'A', 'ALL').n_signals, 0) }} of its signals
   came on other days. On those days its picks did about what any stock did, and in the calm uptrend (R4) they lost
   {{ pp(abs(H('S00', 'A', 'R4')['mean'])) }}% per trade and trailed any stock (exploratory). If you run it every day, the change the data suggest
   is to give it the regime step and to skip calm uptrends (sections 5 and 9.6).{{ check(FU('S00', 'technical module')['median'] > max(FU('S00', 'technical module', g)['median'] for g in ('R2', 'R3', 'R4')) and 1 - H('S00', 'A', 'R1').n_signals / H('S00', 'A', 'ALL').n_signals > 0.6, 'S00: more names per panic day, but most signals on other days') }}{{ check(abs(H('S00', 'A', 'ELSEWHERE').excess) < 0.002 and H('S00', 'A', 'R4')['mean'] < 0 and H('S00', 'A', 'R4').excess < 0, 'S00 outside R1 level with any stock, R4 negative') }}
4. **Two of the prompts' own exit rules lowered the results; most other rules made no measurable difference.** On
   the same entries, S02's exit on a close below the moving average lowered the average trade by {{ pp(abs(P('S02', '200-day')['diff'])) }} percentage
   points and S04's exit on a close below the gap floor by {{ pp(abs(P('S04', 'gap floor')['diff'])) }}. Both are exploratory comparisons whose ranges only
   just exclude or reach zero. No scorecard has been shown to rank the picks: in none of the five did a higher score
   go with a measurably better result (section 6).
5. **The complete prompts are far narrower than their technical modules.** Once the fundamental hard gates that can
   be rebuilt are added, nothing is left on {{ pct(FU('S02', 'unknown = pass').share_zero, 0) }} of sessions for S02 and {{ pct(FU('S04', 'unknown = pass').share_zero, 0) }} for S04, and on {{ pct(min(FU(k, 'unknown = pass').share_zero for k in ('S00', 'S01', 'S03')), 0) }} to {{ pct(max(FU(k, 'unknown = pass').share_zero for k in ('S00', 'S01', 'S03')), 0) }} for
   the others. When nothing passes, the prompts tell the model to list the three closest misses as a watchlist and
   still write its full report, with entry, target and stop, on the closest one (a "Soft Pass"). For S02 and S04
   that fallback is therefore the normal output, not the exception (section 6).
6. **Held for six months without a bracket, the breakout and earnings-drift picks beat the average liquid stock**, by
   {{ est(F('S03', 126).excess_vs_universe, F('S03', 126).ex_lo, F('S03', 126).ex_hi, 1) }} and {{ est(F('S04', 126).excess_vs_universe, F('S04', 126).ex_lo, F('S04', 126).ex_hi, 1) }} (exploratory). The lead is spread across the picks,
   not carried by a few big winners: random stocks bought on the same days had best 1% about as large as the picks'
   best 1%, and without each set's best 1% the picks were still {{ pp(F('S03', 126).without_top1 - F('S03', 126).rand_without_top1, 1) }} and {{ pp(F('S04', 126).without_top1 - F('S04', 126).rand_without_top1, 1) }} points ahead of the random stocks
   treated the same way. Against the S&P 500 over the same six months, however, the breakout picks were
   {{ pp(abs(F('S03', 126).excess_vs_index), 1) }} points behind (range {{ rng(F('S03', 126).ix_lo, F('S03', 126).ix_hi, 1, pts) }}) and the earnings-drift picks {{ pp(F('S04', 126).excess_vs_index, 1) }} points ahead (range
   {{ rng(F('S04', 126).ix_lo, F('S04', 126).ix_hi, 1, pts) }}), neither confirmed. Holding also meant deep drawdowns: {{ pct(X('S03', 'hold 126 sessions').mae_worse_than_20pct, 0) }} of the breakout positions were
   down 20% or more at some point. In the earlier years 2014 to February 2018 (only stocks still listed later) the
   breakout picks' six-month lead was smaller, {{ est(F('S03', 126, 'PRIMARY_EXT').excess_vs_universe, F('S03', 126, 'PRIMARY_EXT').ex_lo, F('S03', 126, 'PRIMARY_EXT').ex_hi, 1) }}. A bracket cuts the drift short, through its stop as
   well as its target (section 6.6). The early-recovery picks lagged when held: {{ pp(abs(F('S01', 126).excess_vs_universe), 1) }} points behind any stock
   (range {{ rng(F('S01', 126).ex_lo, F('S01', 126).ex_hi, 1, pts) }}) and {{ pp(abs(F('S01', 126).excess_vs_index), 1) }} points behind the index (range {{ rng(F('S01', 126).ix_lo, F('S01', 126).ix_hi, 1, pts) }}).
{{ check(P('S02', '200-day').diff_hi < 0 and P('S04', 'gap floor')['diff'] < 0, 'S02 and S04 rule exits lower the mean') }}{{ check(F('S03', 126).ex_lo > 0 and F('S04', 126).ex_lo > 0 and F('S01', 126).excess_vs_universe < 0, 'six-month drift: S03 and S04 ahead, S01 behind') }}{{ check(all(PT(k).vs_mkt < 0 for k in NEW), 'no new screen beat the index over the same days') }}{{ check(F('S03', 126, 'PRIMARY_EXT').ex_lo < 0 < F('S03', 126, 'PRIMARY_EXT').excess_vs_universe < F('S03', 126).excess_vs_universe / 2, 'S03 six-month lead smaller and unconfirmed in 2014-2018') }}{{ check(F('S01', 126).ix_hi < 0 < F('S01', 126).ex_hi and X('S03', 'hold 126 sessions').mae_worse_than_20pct > 0.35, 'S01 held: behind the index (confirmed), behind any stock (not); S03 drawdowns') }}{{ check(all(abs(F(k, 126).top1_mean / F(k, 126).rand_top1_mean - 1) < 0.1 and F(k, 126).without_top1 - F(k, 126).rand_without_top1 > 0.8 * F(k, 126).excess_vs_universe for k in ('S03', 'S04')), 'six-month edge of S03 and S04 is broad, not the best 1%') }}

![Mean return per trade with its 95% range](results/figures/fig2_mean_per_trade.png)

![Selection edge of each screen over all stocks bought the same day](results/figures/fig3_selection_edge.png)

### What I would change first

1. **Make the regime step complete and binding.** Give the regime table a row for every market state: it has none
   for an index above its 200-day average with the VIX above 25, and it does not say what a flat average means when
   the index is below it (together {{ pct((B('ALL').unassigned + B('ALL').flat_below) / B('ALL').sessions, 0) }} of the sessions tested). Say how many closes a new reading must
   last. Where the results support it, make "off-regime" mean "no trade" instead of "run the screen anyway and note
   the mismatch": for S01 in the uptrend regimes, where its picks lost money and trailed any stock (section 9.1).
2. **Decide whether the hard gates are gates, and drop the report on a "Soft Pass".** With the hard gates that can be
   rebuilt, nothing passes on most sessions for S02 and S04. The prompts already call an empty table information and
   keep the closest misses as a watchlist, but they still have the model write a full report, with entry, target and
   stop, on a stock that failed a hard gate; they should stop at the watchlist. Where the stocks that passed every
   gate did better (S04, on few trades; perhaps S03), keep the gates. Where they did worse (S02, by a margin outside
   the noise) or no better (S01), turn the growth and valuation gates into scored items instead (sections 6.4 and
   9.1). Keeping the distress gates (free cash flow, leverage) was not tested as a set, and in S02 even the leverage
   gate's passers did no better than any stock: trade S02 in the form tested, without the fundamental gates.{{ check(abs(FO('S02', 'leverage').excess_pass) < 0.001 and FO('S02', 'leverage').diff_hi < 0, 'S02 leverage gate: passers level with any stock, removed stocks better') }}{{ check(T1('S04', 'unknown = pass').excess > H('S04').excess and T1('S01', 'unknown = pass').excess < H('S01').excess and T1('S02', 'unknown = pass').excess < H('S02').excess, 'full passers: better in S04, worse in S01 and S02') }}{{ check(T1('S02', 'unknown = pass').ex_hi < 0 and T1('S01', 'unknown = pass').ex_hi > H('S01').excess and T1('S03', 'unknown = pass').excess > H('S03').excess and T1('S03', 'unknown = pass').ex_lo < 0, 'full passers: S02 clearly worse, S01 no different, S03 ahead unconfirmed') }}
3. **Trade the simple version.** Buy at the next open with the fixed bracket. Drop S02's moving-average exit and
   S04's gap-floor exit, and do not wait for S01's limit fill or S02's turn signal (sections 6.1 and 9.2 to 9.5).
4. **Do not let the ranking choose the stock.** Neither the scorecards nor the prompts' weighted ranking, as far as
   it could be rebuilt, picked better stocks. The first-ranked passer was never measurably better than one chosen at
   random, and in S01, S02 and S04 it trailed the day's average passer (by {{ pp(abs(TN('S01', 'composite', 1).vs_pool)) }}, {{ pp(abs(TN('S02', 'composite', 1).vs_pool)) }} and {{ pp(abs(TN('S04', 'composite', 1).vs_pool)) }} points; S02's
   range lies clearly below zero, S01's only just, S04's includes zero). The results in this report are those of
   buying every passer; if you buy fewer, choose them at random. A ranking built on an upward FY1 revision and a
   positive three-year price return would need its own test first (sections 6.3 and 6.5).{{ check(all(TN(k, 'composite', 1).vs_pool < 0 for k in ('S01', 'S02', 'S04')) and TN('S02', 'composite', 1).vs_pool_hi < -0.002 and -0.002 < TN('S01', 'composite', 1).vs_pool_hi < 0 and TN('S04', 'composite', 1).vs_pool_hi > 0, 'first-ranked minus average passer: S02 clearly below, S01 just, S04 includes zero') }}
5. **Do not trade S03 yet, in either its written or its simple form, and test a longer hold for S03 and S04 at small
   size first.** With its bracket in the calm uptrend S03 broke even and trailed the S&P 500. Both screens' picks
   kept drifting ahead of the average stock for six months, which the bracket cuts short, but held they did not
   clearly beat the S&P 500 (S03 {{ pp(abs(F('S03', 126).excess_vs_index), 1) }} points behind, S04 {{ pp(F('S04', 126).excess_vs_index, 1) }} ahead), and for S03 the drift was weaker in the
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
  advantage of about {{ pp(min(PT(k).mde for k in ('S02', 'S03', 'S04')), 1) }} to {{ pp(max(PT(k).mde for k in ('S02', 'S03', 'S04')), 1) }} percentage points per trade or more; for the early-recovery screen about
  {{ pp(PT('S01').mde, 1) }} points, and in truth more, because its ranges are too narrow (section 2). An advantage the size the screens
  show, about {{ pp(sum(PT(k).excess for k in NEW) / 4, 1) }} points, could be real and would usually go unseen here.{{ check(PT('S01').mde > max(PT(k).mde for k in ('S02', 'S03', 'S04')), 'S01 has the largest detectable advantage') }}
* Panic sessions are rare ({{ num(B('R1').sessions) }} of the {{ num(B('ALL').sessions) }} sessions tested). Merged when no more than 20 sessions apart, they form
  {{ episodes_up('S00')[1] }} episodes, which belong to about six separate market events (late 2018, 2020, 2022, March 2023, spring 2025 and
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
In the screens' own regimes {{ pct(min(TD(k).gap_share_of_stops for k in KEYS), 0) }} to {{ pct(max(TD(k).gap_share_of_stops for k in KEYS), 0) }} of the stop-outs happened this way, losing {{ pct(-max(TD(k).gap_stop_mean for k in KEYS)) }} (S04) to
{{ pct(-min(TD(k).gap_stop_mean for k in KEYS)) }} (S03) on average, and up to {{ pct(max(TD(k).share_below_m20 for k in KEYS), 1) }} of a screen's trades lost more than a fifth, the worst about half their value,
in a single gap (one larger loss is a data error, section 7). All averages in this report include these losses; size
positions with them in mind.{{ check(max(TD(k).gap_stop_mean for k in KEYS) == TD('S04').gap_stop_mean and min(TD(k).gap_stop_mean for k in KEYS) == TD('S03').gap_stop_mean, 'gap stops: S04 mildest, S03 worst') }}{{ check(all(-0.60 < TD(k).worst < -0.44 for k in ('S00', 'S01', 'S02', 'S04')) and TD('S03').worst < -0.8, 'worst trades about half; S03 data error') }}{{ check(all(abs(TD(k).stop_mean - H(k).avg_stop) < 1e-4 and TD(k).n_trades == H(k).n_trades for k in KEYS), 'trade detail matches the headline') }}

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
edge wrongly lay above zero in {{ pct(min(CB(k + ' own regime').range_above_zero for k in ('S02', 'S03', 'S04')), 0) }} to {{ pct(max(CB(k + ' own regime').range_above_zero for k in ('S02', 'S03', 'S04')), 0) }} of runs, close to the 2.5% it should be, so their ranges can be
read at face value. For the two panic screens, whose signals come in a few bursts, it wrongly lay above zero in
{{ pct(CB('S01 own regime').range_above_zero, 0) }} (S01) and {{ pct(CB('S00 own regime').range_above_zero, 0) }} (S00) of runs, and the range of their average trade in {{ pct(min(CB(k + ' own regime', 'mean per trade').range_above_zero for k in ('S00', 'S01')), 0) }} to {{ pct(max(CB(k + ' own regime', 'mean per trade').range_above_zero for k in ('S00', 'S01')), 0) }}. So for S00
and S01 the ranges are too narrow: a result needs a p below about 0.01 to keep false alarms near 5%, and their
average-trade ranges cannot confirm a gain on their own. For every screen, a result that only just clears zero is
treated as unproven.
{{ check(all(CB(k + ' own regime').range_above_zero < 0.05 for k in ('S02', 'S03', 'S04')) and all(CB(k + ' own regime').range_above_zero > 0.08 for k in ('S00', 'S01')) and min(CB(k + ' own regime', 'mean per trade').range_above_zero for k in ('S00', 'S01')) > 0.15, 'bootstrap ranges too narrow, most for the panic screens') }}{{ check(all(0.004 < CB(k + ' own regime').p_for_5pct < 0.015 and CB(k + ' own regime').p_below_001 < 0.07 for k in ('S00', 'S01')), 'panic screens: p of about 0.01 for a 5% false-alarm rate') }}

**Planned test and exploration.** One test per prompt was fixed in advance: the picks of the technical module,
bought at the next open with the bracket, in the prompt's own regime, against the same-day universe. Those five rows
are the table in section 1. For the four new prompts the selection edge has a one-sided p of {{ pval(PT('S01').ex_p) }} (S01), {{ pval(PT('S02').ex_p) }}
(S02), {{ pval(PT('S03').ex_p) }} (S03) and {{ pval(PT('S04').ex_p) }} (S04); adjusted for testing four prompts (Holm's method) they are {{ dec(min(PT(k).ex_p_holm for k in NEW), 2) }} to {{ dec(max(PT(k).ex_p_holm for k in NEW), 2) }}, so
none of the four planned tests is passed.{{ check(min(PT(k).ex_p_holm for k in NEW) > 0.2, 'no planned test passed after Holm') }} Everything else in this report (other entries and exits, single rules, scorecards, other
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

{{ t_baseline() }}

![Target-hit rate of all liquid stocks by the regime of the day they were bought](results/figures/fig4_regime_baseline.png)

Three things follow.

* **In this sample, buying in a panic worked for the average stock.** In R1 a random liquid stock reached +12% before
  −8% in {{ pct(B('R1').target_12_8) }} of trades and made {{ spct(B('R1').mean_12_8) }} per trade (range {{ rng(B('R1').lo_12_8, B('R1').hi_12_8) }}); held six months it gained {{ spct(B('R1').fwd126, 1) }} on
  average. That range only just clears zero and rests on about six market events; in simulations a range of this kind
  lay wrongly above zero in {{ pct(CB('universe, R1 sessions', 'mean per trade').range_above_zero, 0) }} of cases. This is the background against which the oversold and early-recovery
  prompts operate, and it explains most of what they deliver.{{ check(0 < B('R1').lo_12_8 < 0.005 and CB('universe, R1 sessions', 'mean per trade').range_above_zero > 0.05, 'R1 universe range only just clears zero') }}
* **The calm uptrend (R4) and the quiet downtrend (R2) were the hardest regimes for a bracket trade.** A random stock
  reached +15% before −10% in only {{ pct(B('R4').target_15_10) }} of trades in R4 and {{ pct(B('R2').target_15_10) }} in R2; R4 was slightly lower, but the two
  cannot be told apart (table below). Held six months, a stock bought in R4 gained only {{ spct(B('R4').fwd126, 1) }}. The breakout prompt is
  assigned to exactly this regime.{{ check(B('R4').target_15_10 < B('R2').target_15_10 < min(B('R1').target_15_10, B('R3').target_15_10) and B('R4').target_12_8 < B('R2').target_12_8 < min(B('R1').target_12_8, B('R3').target_12_8) and RD('R2', 'R4').diff_lo < 0 < RD('R2', 'R4').diff_hi and B('R4').fwd126 == min(B(g).fwd126 for g in ('R1', 'R2', 'R3', 'R4')), 'R4 and R2 the two hardest, not told apart; R4 lowest held six months') }} In this window calm stretches were several times followed by a sell-off (late 2018, early 2020, early
  2022); from 2023 on, trades opened in calm sessions did better (appendix B).
* **R3 was kinder than R4.** The pullback prompt, which runs in both, earned {{ spct(H('S02', 'A', 'R3')['mean']) }} per trade in R3 and
  {{ spct(H('S02', 'A', 'R4')['mean']) }} in R4, and any stock bought on its days {{ spct(H('S02', 'A', 'R3').base) }} and {{ spct(H('S02', 'A', 'R4').base) }}.{{ check(H('S02', 'A', 'R3')['mean'] > H('S02', 'A', 'R4')['mean'] and H('S02', 'A', 'R3').base > H('S02', 'A', 'R4').base, 'S02 and any stock: R3 above R4') }}

**How certain are these differences?** Each pair of regimes was compared with the same resampling of whole months
that is used everywhere else in this report:

{{ t_regime_diffs() }}

Only the gap between the nervous and the calm uptrend has a range above zero, and most of it comes from the years
before 2023. Panic sessions did best, but they fall in so few months that their lead over the other regimes cannot
be told apart from zero. The regime label also explains only about {{ pct(RD('R1', 'R4').r2_sessions, 0) }} of the session-to-session variation in
the target rate of any stock: within every regime there were good and bad days to buy.
{{ check(RD('R1', 'R4').r2_sessions < 0.1, 'regime explains under a tenth of session variation') }}

Panic sessions are rare and bunched, which limits how much can be learned about the two panic prompts:

![Sessions per year in each regime](results/figures/fig8_regime_calendar.png)

{{ t_calendar() }}

The table counts calendar years from January 2018 up to the last signal day (5 May 2026, so 2026 is partial) and
includes four sessions that the test leaves out because the data hold an intraday snapshot instead of the close;
hence {{ num(CAL().sessions) }} sessions rather than {{ num(B('ALL').sessions) }}. The test window runs from 1 March 2018 to 5 May 2026 ({{ num(B('ALL').sessions) }} sessions); the
last signal day leaves room inside the data for a six-month trade and for the entries that wait several days.{{ check(CAL().sessions - B('ALL').sessions == 44 and CAL(2026).sessions < 100, 'calendar: 40 Jan-Feb 2018 sessions and 4 snapshots; 2026 partial') }}
{{ check(B('ALL').window == '2018-03-01..2026-05-05', 'test window dates') }}

**A gap in the regime table.** The table has no row for "index above its 200-day average with VIX above 25 and the
average not flat": R3 as written stops at VIX 25. That state occurred on {{ num(B('ALL').unassigned) }} of the sessions tested and
is counted as R3 here. Leaving those sessions out changes S02's edge from {{ spct(S('S02', 'base case').excess) }} to {{ spct(S('S02', 'leaves unassigned').excess) }} and S04's from
{{ spct(S('S04', 'base case').excess) }} to {{ spct(S('S04', 'leaves unassigned').excess) }}. The rule that R3 "takes precedence" over R4 for a flat slope also leaves
open what happens when the index is *below* a flat average. That is not a corner case: it was true on {{ num(B('ALL').flat_below) }} of the
{{ num(B('R1').sessions + B('R2').sessions) }} sessions below the average. This report keeps such days in R1 or R2. Together the two gaps cover {{ num(B('ALL').unassigned + B('ALL').flat_below) }} of the {{ num(B('ALL').sessions) }} sessions
({{ pct((B('ALL').unassigned + B('ALL').flat_below) / B('ALL').sessions, 0) }}), on which two careful readers of the table can disagree. The table's "flat" (a change of less than
2% over 60 sessions) also covers an index rising at up to about 8.7% a year, so a calm, steadily rising market can
be read as R3 rather than R4. Read the other way (a flat average always
means R3), {{ pct(1 - S('S00', 'flat 200-day slope').n_signals / S('S00', 'base case').n_signals, 0) }} of the oversold prompt's panic signals would move to the pullback prompt's regime: R1 would keep
{{ num(S('S00', 'flat 200-day slope').n_signals) }} of its {{ num(S('S00', 'base case').n_signals) }} signals and lose {{ pct(1 - S('S00', 'flat 200-day slope').n_trades / S('S00', 'base case').n_trades, 0) }} of its trades (appendix A).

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

{{ t_arms('S01') }}

* Bought at the next open, {{ pct(H('S01').target) }} of trades reached +12% before −8% and the average trade made {{ spct(H('S01')['mean']) }}. The
  range around that average ({{ rng(H('S01').mean_lo, H('S01').mean_hi) }}) includes zero because the {{ num(H('S01').n_months) }} signal months behave like
  about {{ dec(H('S01').eff_months, 0) }} independent ones and three of them hold {{ pct(H('S01').top3_month_share, 0) }} of the trades.
* Any liquid stock bought at the same opens: {{ pct(H('S01').base_target) }} and {{ spct(H('S01').base) }}. The picks' advantage is
  {{ est(H('S01').excess, H('S01').ex_lo, H('S01').ex_hi) }}: not distinguishable from zero, and an advantage of up to about one percentage point is not
  ruled out either.
* The screen fires later in a panic than the oversold screen does, because few stocks are back above their 20-day
  average while the market is still falling. Per trade, any stock bought on S01's signal days made {{ spct(H('S01').base) }}, against
  {{ spct(H('S00').base) }} on S00's. That gap is the February to June 2020 episode, in which S00 placed {{ num(EP('S00', '2020').n_trades) }} trades and S01
  {{ num(EP('S01', '2020').n_trades) }}. Counting each signal day once, any stock made {{ spct(H('S01').day_base) }} on S01's days and {{ spct(H('S00').day_base) }} on S00's: the later
  timing did not find better days.{{ check(H('S01').base > H('S00').base and H('S01').day_base < H('S00').day_base, 'S01 vs S00 days: better per trade only, not per day') }}
* **The limit entry the prompt prescribes** (buy on a pullback to the 20-day average or the higher low) would also
  have filled for {{ pct(P('S01', 'day-limit').share_taken, 0) }} of the simple version's trades. Those are the weaker half: bought at the open instead, they
  made {{ spct(P('S01', 'day-limit').a_mean_taken) }}, while the ones that never came back to the limit made {{ spct(P('S01', 'day-limit').a_mean_not_taken) }}. On the trades that do fill, the
  better price is worth {{ spct(P('S01', 'day-limit')['diff']) }} each. Against a placebo that places the same order in every stock above its 20-day
  average, the filled picks are ahead by {{ est(X1('Be', 'placebo: the same order').excess, X1('Be', 'placebo: the same order').ex_lo, X1('Be', 'placebo: the same order').ex_hi) }}, which is not confirmed.
* **The exit on a close below the higher low** triggers in {{ pct(H('S01', 'Bx').invalid, 0) }} of trades and changes the average by
  {{ est(P('S01', 'confirmed higher low')['diff'], P('S01', 'confirmed higher low').diff_lo, P('S01', 'confirmed higher low').diff_hi) }}: no measurable effect.
{{ check(P('S01', 'day-limit').a_mean_taken < P('S01', 'day-limit').a_mean_not_taken, 'S01 limit fills the weaker half') }}

**In other regimes**

{{ t_regimes('S01') }}

* In the quiet downtrend (R2, its secondary regime) the picture is the same at a lower level: {{ spct(H('S01', 'A', 'SECONDARY')['mean']) }} per trade,
  advantage {{ est(H('S01', 'A', 'SECONDARY').excess, H('S01', 'A', 'SECONDARY').ex_lo, H('S01', 'A', 'SECONDARY').ex_hi) }}. Per session it was {{ spct(H('S01', 'A', 'SECONDARY').day_mean) }} (range {{ rng(H('S01', 'A', 'SECONDARY').day_mean_lo, H('S01', 'A', 'SECONDARY').day_mean_hi) }}): the per-trade gain
  rests on the busiest sessions (R2 sessions had a median of {{ dec(FU('S01', 'technical module', 'R2')['median'], 0) }} passers, the busiest tenth {{ dec(FU('S01', 'technical module', 'R2').p90, 0) }} or more). Counted
  once per signal month it was {{ spct(H('S01', 'A', 'SECONDARY').mo_mean) }}, ahead of the panic sessions' {{ spct(H('S01').mo_mean) }}: how the two regimes compare depends on
  the weighting.{{ check(H('S01', 'A', 'SECONDARY').mo_mean > H('S01').mo_mean and H('S01', 'A', 'SECONDARY').day_mean < H('S01').day_mean and FU('S01', 'technical module', 'R2').p90 > 3 * FU('S01', 'technical module', 'R2')['median'], 'S01 R1 vs R2: order flips with the weighting') }}
* In the uptrend regimes, which the regime table marks as off-regime for this prompt (it still runs there; see
  problem 1), the picks lost {{ pp(abs(H('S01', 'A', 'OFF')['mean'])) }}% per trade
  and did worse than any stock ({{ esti(H('S01', 'A', 'OFF').excess, H('S01', 'A', 'OFF').ex_lo, H('S01', 'A', 'OFF').ex_hi) }}). The regime table is right to mark uptrends as
  off-regime; the prompt should stop there, not just note the mismatch.
* The prompt expects its list to fill in the weeks after a broad selloff. On sessions within 30 sessions after the
  last panic session, but no longer in panic, the picks made {{ spct(S('S01', 'but not today')['mean']) }} per trade with a {{ pct(S('S01', 'but not today').target) }} target rate
  ({{ num(S('S01', 'but not today').n_trades) }} trades). That average mixes two situations. While the index was still below its 200-day
  average (R2, the prompt's secondary regime) the picks made {{ est(S('S01', 'split: index still below')['mean'], S('S01', 'split: index still below').mean_lo, S('S01', 'split: index still below').mean_hi) }} per trade
  ({{ num(S('S01', 'split: index still below').n_trades) }} trades). Once it was back above, where the prompt's own table already calls the screen
  off-regime, they lost {{ pp(abs(S('S01', 'split: index back above')['mean'])) }}% per trade ({{ num(S('S01', 'split: index back above').n_trades) }} trades; range {{ rng(S('S01', 'split: index back above').mean_lo, S('S01', 'split: index back above').mean_hi) }}, which rests on a few
  events), but any stock bought on those days lost {{ pp(abs(S('S01', 'split: index back above').base)) }}% too. Most of that loss came in rallies after which
  the index fell back below its average within weeks: there the picks lost {{ pp(abs(S('S01', 'below it again')['mean'])) }}% per trade, against
  {{ spct(S('S01', 'still above it')['mean']) }} where the index stayed above (which kind of rally it was is known only afterwards). What held in
  both is that the picks trailed any stock: by {{ pp(abs(S('S01', 'split: index back above').excess)) }} points over all those sessions (range {{ pp(abs(S('S01', 'split: index back above').ex_hi)) }} to
  {{ pp(abs(S('S01', 'split: index back above').ex_lo)) }}), and by {{ pp(abs(S('S01', 'below it again').excess)) }} and {{ pp(abs(S('S01', 'still above it').excess)) }} points in the two kinds of rally, which rest on too few
  independent months for a range. The screen did not find the stocks that led the rebound. Per session the picks
  were slightly down in both situations ({{ esti(S('S01', 'split: index still below').day_mean, S('S01', 'split: index still below').day_mean_lo, S('S01', 'split: index still below').day_mean_hi) }}, while the index was still below its
  average; {{ esti(S('S01', 'split: index back above').day_mean, S('S01', 'split: index back above').day_mean_lo, S('S01', 'split: index back above').day_mean_hi) }}, once it was back above), neither distinguishable from zero: the
  per-trade gain while it was still below came from the busiest sessions.{{ check(S('S01', 'split: index still below').day_mean_lo < 0 < S('S01', 'split: index still below').day_mean_hi and S('S01', 'split: index back above').day_mean_lo < 0 < S('S01', 'split: index back above').day_mean_hi, 'S01 after a panic: per-session ranges include zero') }}{{ check(S('S01', 'split: index still below').day_mean < 0 and S('S01', 'split: index back above').day_mean < 0 and abs(S('S01', 'split: index still below').day_mean - S('S01', 'split: index back above').day_mean) < 0.002, 'S01 after a panic: per session both splits negative, about equal') }}
{{ check(S('S01', 'split: index still below').n_trades + S('S01', 'split: index back above').n_trades == S('S01', 'but not today').n_trades, 'S01 after a panic: the split covers the whole trade set') }}{{ check(S('S01', 'split: index back above').mean_hi < 0 and S('S01', 'split: index back above').base < 0 and S('S01', 'split: index back above').ex_hi < 0 and S('S01', 'split: index still below')['mean'] > 0 > S('S01', 'split: index still below').mean_lo, 'S01 after a panic: positive below the 200-day, negative above, any stock negative too') }}{{ check(S('S01', 'below it again')['mean'] < S('S01', 'split: index back above')['mean'] < S('S01', 'still above it')['mean'] and S('S01', 'below it again').excess < 0 and S('S01', 'still above it').excess < 0 and max(S('S01', 'below it again').eff_months, S('S01', 'still above it').eff_months) < MIN_EFF_MONTHS, 'S01 back above: loss in failed rallies, trails any stock in both') }}
{{ check(H('S01', 'A', 'OFF').ex_hi < 0, 'S01 worse than any stock in uptrend regimes') }}{{ check(S('S01', 'but not today')['mean'] < H('S01')['mean'] / 2, 'S01 weak just after a panic') }}

**Which rules earn their place** (exploratory)

{{ t_exclusions('S01') }}

{{ t_score_items('S01') }}

* The chase guard removes about half of the candidates, and the trades it removes did worse than the ones it keeps
  ({{ spct(EX('S01', 'chase').removed_excess) }} against {{ spct(EX('S01', 'chase').kept_excess) }} relative to any stock; difference {{ est(EX('S01', 'chase')['diff'], EX('S01', 'chase').diff_lo, EX('S01', 'chase').diff_hi) }}). It may be
  useful, but that is not confirmed. The relapse guard made no difference. The carry-over rule flagged
  {{ pct(EX('S01', 'carryover', 'any').share_of_gate_passers, 1) }} of the candidates, nearly all of them removed by another rule as well; the stock-days only it removes gave
  {{ num(EX('S01', 'carryover').removed_trades) }} trades in eight years, too few to judge.{{ check(EX('S01', 'chase').diff_lo < 0 < EX('S01', 'chase')['diff'] and EX('S01', 'carryover').removed_trades < 30 and EX('S01', 'carryover', 'any').share_alone < EX('S01', 'carryover', 'any').share_of_gate_passers / 5, 'S01 chase guard unconfirmed, carry-over too rare') }}
* The scorecard's heaviest item, the confirmed higher low (2 points), made no difference
  ({{ esti(SI('S01', 'higher_low')['diff'], SI('S01', 'higher_low').diff_lo, SI('S01', 'higher_low').diff_hi) }}). A rising 20-day average went with *worse* results
  ({{ esti(SI('S01', 'ma20_rising')['diff'], SI('S01', 'ma20_rising').diff_lo, SI('S01', 'ma20_rising').diff_hi) }}). Each extra scorecard point changed the advantage by
  {{ est(SB('S01').slope_per_point, SB('S01').slope_lo, SB('S01').slope_hi) }}.
* Held for six months without the bracket, the picks trailed any stock bought the same day by
  {{ pp(-F('S01', 126).excess_vs_universe, 1) }} points (range {{ rng(F('S01', 126).ex_lo, F('S01', 126).ex_hi, 1, pts) }}) and the index by {{ pp(-F('S01', 126).excess_vs_index, 1) }} points (range {{ rng(F('S01', 126).ix_lo, F('S01', 126).ix_hi, 1, pts) }}).{{ check(F('S01', 126).excess_vs_universe < 0 and F('S01', 126).excess_vs_index < 0 and F('S01', 126).ix_hi < 0, 'S01 six-month: behind any stock and the index') }} If this screen is used at all, it is
  as a short bracket trade, not as a way to find six-month holdings.
* A median of {{ dec(FU('S01', 'technical module')['median'], 0) }} stocks pass the technical module on a panic session; {{ dec(FU('S01', 'unknown = pass')['median'], 0) }} remain after the fundamental hard gates
  that can be rebuilt, and nothing remains on {{ pct(FU('S01', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S01', 'unknown = fail').share_zero, 0) }} of sessions.

**Problems in the prompt text**

1. **The regime check does not stop anything.** The prompt tells the model to run the screen in any regime and
   only to mention a mismatch. In the uptrend regimes, where it is off-regime, the picks lost
   {{ pp(abs(H('S01', 'A', 'OFF')['mean'])) }}% per trade and did worse than any stock bought on the same days (see above).
2. **The regime is read from a single close, and the setup appears after the panic label has gone.** No rule
   says how long a reading must hold. The label changed {{ num(PF('ALL', 'regime label changes').value) }} times in {{ num(PF('ALL', 'sessions in the window').value) }} sessions, and
   {{ num(PF('ALL', 'R1 runs of one').value) }} of the {{ num(PF('ALL', 'R1 runs').value) }} panic stretches lasted one or two sessions. The recovery pattern takes one to three weeks to
   form, so the list is longest when the label already says something else: a median of
   {{ num(PF('S01', 'after a panic').value) }} technical passers a session in the 30 sessions after a panic session, against {{ num(PF('S01', 'panic sessions (R1)').value) }} on panic
   sessions. What those later signals earned depended on whether the index was back above its 200-day average.
3. **The hard gates often leave nothing, and the fallback reports anyway.** With the fundamental gates that
   could be rebuilt, nothing passes on {{ pct(FU('S01', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S01', 'unknown = fail').share_zero, 0) }} of panic sessions, before the analyst-target, broker
   and news gates. The prompt then asks for a full report, with entry, target and stop, on the "closest match", a
   stock that failed a hard gate, and does not define "closest". The names that passed every rebuilt gate did no
   better than any stock bought on the same days ({{ esti(T1('S01', 'unknown = pass').excess, T1('S01', 'unknown = pass').ex_lo, T1('S01', 'unknown = pass').ex_hi) }}).
4. **Entry and exit cannot be executed as written.** The entry waits for a pullback to the 20-day average or the
   higher low with no order type, validity or fallback; the exit on a close below the higher low has no level
   when no higher low has formed. Read as a one-day limit order the entry filled on {{ pct(P('S01', 'day-limit').share_taken, 0) }} of trades and missed the
   stronger half (see above).
5. **The scorecard's heaviest item is not fully defined, and another points the wrong way.** "Higher low confirmed"
   (2 of 6 points) is defined only as the most recent pullback low lying above the capitulation low, without saying
   how either low is found; as read here (a swing low above the 30-session low) it made no difference. The point for a rising 20-day average
   went with worse results ({{ esti(SI('S01', 'ma20_rising')['diff'], SI('S01', 'ma20_rising').diff_lo, SI('S01', 'ma20_rising').diff_hi) }}); the MACD point leaned the other way
   ({{ esti(SI('S01', 'macd')['diff'], SI('S01', 'macd').diff_lo, SI('S01', 'macd').diff_hi) }}).
6. **Inputs that are missing or do not fit.** The prompt's list of data providers assigns no source to the daily
   price history the technical gate needs. Financial companies, {{ pct(PF('S01', 'financials').value, 0) }} of the technical passers on panic sessions, face
   free-cash-flow and EV/EBITDA gates that do not suit them, and, except for the leverage and EV/EBITDA gates, the
   prompt does not say whether a gate that cannot be evaluated passes or fails. The
   analyst-target gate relies on targets that the prompt itself calls inflated after a fall; with no history of
   targets, that risk could not be measured.
{{ check(H('S01', 'A', 'OFF')['mean'] < 0 and SI('S01', 'ma20_rising').diff_hi < 0 and SI('S01', 'macd')['diff'] > 0 and SI('S01', 'higher_low').diff_lo < 0 < SI('S01', 'higher_low').diff_hi, 'S01 logic block: off-regime loss, MA-rising negative, MACD positive, higher low neutral') }}{{ check(PF('S01', 'after a panic').value > 1.5 * PF('S01', 'panic sessions (R1)').value and PF('ALL', 'R1 runs of one').value > PF('ALL', 'R1 runs').value / 2, 'S01 logic block: list fuller after the panic, panic runs short') }}{{ check(T1('S01', 'unknown = pass').ex_lo < 0 < T1('S01', 'unknown = pass').ex_hi, 'S01 full passers no different') }}

**Verdict.** In panic sessions the early-recovery picks rose about as often as any stock bought on those days. Per
trade they reached the target more often than the oversold picks ({{ pct(H('S01').target, 0) }} against {{ pct(H('S00').target, 0) }}), but that is the 2020 episode, in
which S00 placed {{ num(EP('S00', '2020').n_trades) }} trades and S01 {{ num(EP('S01', '2020').n_trades) }}. Counted per signal day the two were level ({{ pct(H('S01').day_target, 0) }} and {{ pct(H('S00').day_target, 0) }}), and outside
that episode the oversold picks reached the target more often ({{ pct((H('S00').target * H('S00').n_trades - EP('S00', '2020').target * EP('S00', '2020').n_trades) / (H('S00').n_trades - EP('S00', '2020').n_trades), 0) }} against {{ pct((H('S01').target * H('S01').n_trades - EP('S01', '2020').target * EP('S01', '2020').n_trades) / (H('S01').n_trades - EP('S01', '2020').n_trades), 0) }} per trade). The data do
not show that it selects better stocks. In the weeks after a panic it made money per trade only while the index was
still below its 200-day average, and then only on the strength of its busiest sessions; once the index was back
above it, the picks trailed any stock bought on the same days. At small size it is usable as a second way to buy
panic sessions; it is not validated as a recovery screen.
{{ check(H('S01').target > H('S00').target + 0.03 and abs(H('S01').day_target - H('S00').day_target) < 0.02, 'S01 vs S00 target: ahead per trade, level per day') }}{{ check((H('S00').target * H('S00').n_trades - EP('S00', '2020').target * EP('S00', '2020').n_trades) / (H('S00').n_trades - EP('S00', '2020').n_trades) > (H('S01').target * H('S01').n_trades - EP('S01', '2020').target * EP('S01', '2020').n_trades) / (H('S01').n_trades - EP('S01', '2020').n_trades) + 0.03 and EP('S00', '2020').n_trades > 10 * EP('S01', '2020').n_trades, 'S00 ahead of S01 outside the 2020 episode') }}

### 4.2 S02 Pullback in an Uptrend

**What the rules select.** A stock in an uptrend (close above its 200-day average, 50-day average above the
200-day) whose RSI has cooled to between 35 and 50 and which closed 3% to 10% below its 50-day average. Dropped: stocks
with a heavy-volume down day "inside the pullback", stocks that closed below the 200-day average in the last ten
sessions, and stocks more than 20% below their 52-week high.

**In uptrend sessions (R3 and R4), its own regime**

{{ t_arms('S02') }}

* Bought at the next open, {{ pct(H('S02').target) }} of trades reached +12% before −8% and the average trade made
  {{ est(H('S02')['mean'], H('S02').mean_lo, H('S02').mean_hi) }}. This is the only one of the five screens whose range for the average trade lies
  above zero, and its trades are spread over {{ num(H('S02').n_months) }} months, so no single episode dominates. The lower end is close to
  zero. In simulations a range of this kind lay wrongly above zero in {{ pct(CB('S02 own regime', 'mean per trade').range_above_zero, 0) }} of cases rather than 2.5%, so the range
  is somewhat too narrow; but a p as small as this one ({{ dec(H('S02').mean_p, 5) }}, just under 0.01) came up in only {{ pct(CB('S02 own regime', 'mean per trade').p_below_001, 0) }} of
  them, so the result survives that correction, if only just. It also needs the same amount in every trade, so that
  busy sessions carry more money: per session the average trade is {{ est(H('S02').day_mean, H('S02').day_mean_lo, H('S02').day_mean_hi) }}. And the test
  fixed in advance is this row's comparison with any stock, not its average trade. Treat it as suggestive rather
  than proof.{{ check(H('S02').mean_p < 0.01 and CB('S02 own regime', 'mean per trade').p_below_001 < 0.025 and H('S02').day_mean_lo < 0, 'S02 mean: survives the calibration, not per session') }}
* Any liquid stock bought at the same opens: {{ pct(H('S02').base_target) }} and {{ spct(H('S02').base) }}, with a range that reaches down to about
  zero ({{ rng(H('S02').base_lo, H('S02').base_hi) }}).{{ check(0 < H('S02').base_lo < 0.002, 'S02 any stock: range only just above zero') }} The picks' advantage is
  {{ est(H('S02').excess, H('S02').ex_lo, H('S02').ex_hi) }}; they reached the target {{ pts(PT('S02').hit_edge) }} points more often ({{ pts(PT('S02').hit_lo) }} to {{ pts(PT('S02').hit_hi) }}).
* **Against other stocks in an uptrend the advantage disappears.** Buying every stock that is above its 200-day
  average with the 50-day above the 200-day, on the same days, made {{ spct(X2('A', 'uptrend stocks').base) }} per trade; the picks are ahead
  of that by {{ est(X2('A', 'uptrend stocks').excess, X2('A', 'uptrend stocks').ex_lo, X2('A', 'uptrend stocks').ex_hi) }}. Whatever lead the picks have over any stock, other
  uptrend stocks bought on the same days had too. The pullback pattern itself adds nothing that can be measured.
* **The prompt's exit rule ends most trades early and lowered the result.** Selling on a close below the 200-day
  average (or the 100-day average when that was the named support) ends {{ pct(H('S02', 'Bx').invalid, 0) }} of trades, and the average trade lasts
  {{ dec(H('S02', 'Bx').hold, 0) }} sessions instead of {{ dec(H('S02').hold, 0) }}. The share that reaches the target falls from {{ pct(H('S02').target, 0) }} to {{ pct(H('S02', 'Bx').target, 0) }}, and on the same entries the average trade
  is {{ pp(abs(P('S02', '200-day')['diff'])) }} percentage points lower (range {{ pp(abs(P('S02', '200-day').diff_hi)) }} to {{ pp(abs(P('S02', '200-day').diff_lo)) }}, which only just excludes zero). For a stock 3% to 10%
  below its 50-day average the support level is usually close by, or already above the price, so the rule is
  triggered by ordinary noise.{{ check(P('S02', '200-day').diff_hi < 0, 'S02 moving-average exit: range excludes zero') }}
* **The turn-signal entry does not help.** Trades taken on a turn-signal day did no better than the rest
  ({{ esti(P('S02', 'turn-signal')['diff'], P('S02', 'turn-signal').diff_lo, P('S02', 'turn-signal').diff_hi) }}), and waiting for the signal discards {{ pct(1 - H('S02', 'Be').n_signals / H('S02').n_signals, 0) }} of the signals.
* Traded exactly as written (turn-signal entry, moving-average exit) the average trade made {{ est(H('S02', 'B')['mean'], H('S02', 'B').mean_lo, H('S02', 'B').mean_hi) }},
  about a third of the simple version.
{{ check(abs(X2('A', 'uptrend stocks').excess) < 0.002, 'S02 edge over uptrend stocks about zero') }}{{ check(H('S02', 'B')['mean'] < H('S02')['mean'] / 2, 'S02 as written well below simple version') }}

**In other regimes**

{{ t_regimes('S02') }}

The nervous uptrend (R3) carried the result: {{ est(H('S02', 'A', 'R3')['mean'], H('S02', 'A', 'R3').mean_lo, H('S02', 'A', 'R3').mean_hi) }} per trade, against
{{ est(H('S02', 'A', 'R4')['mean'], H('S02', 'A', 'R4').mean_lo, H('S02', 'A', 'R4').mean_hi) }} in the calm uptrend (R4). Any stock showed the same split
({{ spct(H('S02', 'A', 'R3').base) }} and {{ spct(H('S02', 'A', 'R4').base) }}).{{ check(H('S02', 'A', 'R3')['mean'] > H('S02', 'A', 'R4')['mean'] and H('S02', 'A', 'R3').base > H('S02', 'A', 'R4').base, 'S02 and any stock: R3 above R4') }}

**Which rules earn their place** (exploratory)

{{ t_exclusions('S02') }}

{{ t_score_items('S02') }}

{{ check(0.84 < EX('S02', 'distribution').share_of_gate_passers < 0.91 and EX('S02', 'distribution').share_alone > 0.5, 'S02 distribution guard flags about seven of eight, more than half alone') }}{{ check(0.45 < EX('S01', 'chase').share_of_gate_passers < 0.60, 'S01 chase guard flags about half') }}* **The distribution guard discards seven of eight candidates for no measurable gain.** It flags {{ pct(EX('S02', 'distribution').share_of_gate_passers, 0) }} of the
  stocks that pass the hard gates and is the only reason for removing {{ pct(EX('S02', 'distribution').share_alone, 0) }} of them. The trades from the stock-days
  only it removes did about as well as the ones kept ({{ spct(EX('S02', 'distribution').removed_excess) }} against {{ spct(EX('S02', 'distribution').kept_excess) }}; difference
  {{ est(EX('S02', 'distribution')['diff'], EX('S02', 'distribution').diff_lo, EX('S02', 'distribution').diff_hi) }}). The reason is that "the pullback" is never defined. Read as "since the 52-week high" it can be
  months long, and almost every stock has one heavy-volume down day in such a window.
* The trend-break guard and the depth guard do remove weaker trades ({{ spct(EX('S02', 'trend_break').removed_excess) }} and {{ spct(EX('S02', 'depth').removed_excess) }} relative to
  any stock), though mostly on stock-days that another rule removes as well: on their own they flag only
  {{ pct(EX('S02', 'trend_break').share_alone, 1) }} and {{ pct(EX('S02', 'depth').share_alone, 1) }} of the candidates. Both look useful.{{ check(EX('S02', 'trend_break').diff_lo > 0 and EX('S02', 'depth').diff_lo > 0 and EX('S02', 'trend_break').share_alone < 0.05 and EX('S02', 'depth').share_alone < 0.05, 'S02 trend-break and depth guards: positive, mostly overlapping') }}
* None of the five scorecard items separates better trades from worse ones. "200-day average rising" is awarded to
  {{ pct(SI('S02', 'ma200_rising').share_awarded, 0) }} of the picks and so cannot rank anything. Each extra point changed the advantage by
  {{ est(SB('S02').slope_per_point, SB('S02').slope_lo, SB('S02').slope_hi) }}.
* The undefined "pullback" changes how many signals there are far more than what they earn:

{{ t_variants('S02') }}

**How many names it finds.** A median of {{ dec(FU('S02', 'technical module')['median'], 0) }} stocks pass the technical module per session. After the fundamental hard
gates that can be rebuilt, nothing is left on {{ pct(FU('S02', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S02', 'unknown = fail').share_zero, 0) }} of sessions and fewer than three names on
{{ pct(FU('S02', 'unknown = pass').share_lt3, 0) }} to {{ pct(FU('S02', 'unknown = fail').share_lt3, 0) }}. The stocks that did pass everything ({{ num(T1('S02', 'unknown = fail').n_trades) }} to {{ num(T1('S02', 'unknown = pass').n_trades) }} trades in eight years) made
{{ spct(T1('S02', 'unknown = fail')['mean']) }} to {{ spct(T1('S02', 'unknown = pass')['mean']) }} per trade and trailed any stock by about {{ pp(abs(T1('S02', 'unknown = pass').excess), 1) }} percentage points. That sample is small, but it gives
no support to the idea that the fundamental gates improve this screen.

**Problems in the prompt text**

1. **The complete prompt usually has nothing to report, and then reports anyway.** With the rebuilt fundamental
   gates the table is empty on {{ pct(FU('S02', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S02', 'unknown = fail').share_zero, 0) }} of sessions, so the "Soft Pass" (a full report with entry, target
   and stop on the nearest miss) is this prompt's normal output, not its exception. The names that passed
   everything did worse than any stock (see above).
2. **The 100-day "support" is mostly not support.** With a close 3% to 10% below the 50-day average required, on
   {{ pct(PF('S02', 'closing below their 100-day').value, 0) }} of the signal days the stock closed below its 100-day average, where a stop "below the 100-day average" would
   sit above the entry price, and on another {{ pct(PF('S02', 'less than 3% above').value, 0) }} less than 3% above it, too close to act as a stop. The 2-point scorecard item
   built on that level made no difference ({{ esti(SI('S02', 'support_100dma')['diff'], SI('S02', 'support_100dma').diff_lo, SI('S02', 'support_100dma').diff_hi) }}).
3. **Three exit rules, and the closest one decides.** The prompt sets a +12% / −8% bracket, puts the stop below the
   100-day average or a prior breakout level where that lies within 8%, checks a 1.5:1 reward-to-risk ratio, speaks
   of a six-month horizon, and also sells on a close below the 200-day average or the named support. The last rule
   decides: it ended {{ pct(H('S02', 'Bx').invalid, 0) }} of trades, halved the average holding period and lowered the result. The ratio check can
   always be met by raising the target, so it screens nothing, and the prompt does not say whether the stop is a
   resting order or a closing rule.
4. **"The pullback" is never defined**, yet the distribution guard depends on it. Measured from the 52-week high
   the guard flags {{ pct(EX('S02', 'distribution').share_of_gate_passers, 0) }} of the candidates; shorter readings flag fewer and change the list (table of readings above).
5. **The "relaxed" EV/EBITDA gate is in effect one test**, at or below the stock's own five-year median. It
   rejected {{ pct(1 - FO('S02', 'EV/EBITDA').pass_rate, 0) }} of the technical passers it could evaluate, with no sign that it helped ({{ esti(FO('S02', 'EV/EBITDA')['diff'], FO('S02', 'EV/EBITDA').diff_lo, FO('S02', 'EV/EBITDA').diff_hi) }}
   for passers against failers).
6. **Smaller inconsistencies.** The turn signal is one scorecard point at screening but a condition at entry,
   with no limit on how long to wait. Two scorecard points go to nearly every pick ("200-day average rising"
   {{ pct(SI('S02', 'ma200_rising').share_awarded, 0) }}, "light-volume pullback" {{ pct(SI('S02', 'light_volume').share_awarded, 0) }}). The relative-strength point ("six-month return vs the S&P 500,
   ratio above 1") can be read as the stock's six-month return divided by the index's, which would give the opposite
   answer whenever the index's six-month return is negative: on {{ pct(PF('S02', 'own regime').value, 0) }} of this prompt's own sessions and
   {{ pct(PF('S02', 'all sessions').value, 0) }} of all sessions. The back-test used the usual reading, the ratio of the two price relatives. An
   earnings report within five weeks is rewarded twice, although a report gap can jump the fixed stop.
{{ check(H('S02', 'Bx').hold < 0.6 * H('S02').hold and H('S03', 'Bx').hold < 0.6 * H('S03').hold and PF('S02', 'closing below their 100-day').value > 0.4 and SI('S02', 'support_100dma').diff_lo < 0 < SI('S02', 'support_100dma').diff_hi and FO('S02', 'EV/EBITDA').diff_lo < 0 < FO('S02', 'EV/EBITDA').diff_hi and SI('S02', 'ma200_rising').share_awarded > 0.95, 'S02 logic block') }}

**Verdict.** Traded simply (buy at the next open, hold to +12% or −8%), the pullback prompt has the steadiest
record of the five: a positive average trade, spread over many separate months. Its results come from being in
uptrending stocks in an uptrending market, which other uptrend stocks bought on the same days shared; the pullback
pattern, the turn signal and the scorecard add nothing measurable, and the moving-average exit lowered the result. The
complete prompt with its fundamental gates finds nothing on about two sessions in three, and when it does find names
they trailed any stock by about {{ pp(-T1('S02', 'unknown = pass').excess, 1) }} points (range below zero). The steady record is that of the technical module
bought whole, not of the prompt as written.{{ check(0.6 < FU('S02', 'unknown = pass').share_zero and FU('S02', 'unknown = fail').share_zero < 0.75 and T1('S02', 'unknown = pass').ex_hi < 0 and T1('S02', 'unknown = fail').ex_hi < 0, 'S02 complete prompt: empty two sessions in three, full passers behind any stock') }}

### 4.3 S03 Momentum Breakout

**What the rules select.** A stock that broke out within the last ten sessions (a close above its prior 52-week
high, or above the top of a base at least eight weeks long and at most 35% deep) on at least 1.5 times its average
volume, and is still above the breakout level. Dropped: stocks with RSI above 80 and stocks more than 10% above the
breakout level. The prompt's third exclusion, of late-stage bases, could not be applied (see below).

**In calm-uptrend sessions (R4), its own regime**

{{ t_arms('S03') }}

* Bought at the next open with the prompt's +15% / −10% bracket, {{ pct(H('S03').target) }} of trades reached the target and
  {{ pct(H('S03').stop) }} were stopped out. With these outcomes a target rate of {{ pct(H('S03').breakeven) }} is needed to break even, so the screen broke
  even: {{ est(H('S03')['mean'], H('S03').mean_lo, H('S03').mean_hi) }} per trade.
* Any liquid stock bought at the same opens did slightly worse: {{ pct(H('S03').base_target) }} and {{ spct(H('S03').base) }}. The picks' advantage is
  {{ est(H('S03').excess, H('S03').ex_lo, H('S03').ex_hi) }}, and they reached the target {{ pts(PT('S03').hit_edge) }} points more often ({{ pts(PT('S03').hit_lo) }} to {{ pts(PT('S03').hit_hi) }}).
* **The regime makes bracket trades hard, but moving the screen does not help.** The calm uptrend was, with the
  quiet downtrend, the weakest regime for a bracket trade for the average stock (section 3). In the nervous uptrend
  (R3), which the regime table does not assign to this prompt, the same screen made {{ spct(H('S03', 'A', 'R3')['mean']) }} per trade, but any stock
  made {{ spct(H('S03', 'A', 'R3').base) }} there. The prompt's relative advantage is in R4; its absolute results were better in R1 and R3 but worse
  in R2 ({{ spct(H('S03', 'A', 'R2')['mean']) }} per trade), and in every other regime the picks trailed any stock.{{ check(H('S03', 'A', 'R1')['mean'] > H('S03')['mean'] and H('S03', 'A', 'R3')['mean'] > H('S03')['mean'] and H('S03', 'A', 'R2')['mean'] < H('S03')['mean'] and all(H('S03', 'A', g).excess < 0 for g in ('R1', 'R2', 'R3')) and H('S03').excess > 0, 'S03: absolute better in R1 and R3, worse in R2; behind any stock outside R4') }}
* **The buy-zone entry and the failed-breakout exit change the shape of the trades, not the result.** The exit rule
  sells {{ pct(H('S03', 'Bx').invalid, 0) }} of trades, halves the average holding period ({{ dec(H('S03', 'Bx').hold, 0) }} sessions instead of {{ dec(H('S03').hold, 0) }}) and cuts stop-outs from {{ pct(H('S03').stop, 0) }} to {{ pct(H('S03', 'Bx').stop, 0) }}, but the average
  stays where it was ({{ spct(H('S03', 'Bx')['mean']) }}; effect of the exit {{ est(P('S03', 'on above-average volume')['diff'], P('S03', 'on above-average volume').diff_lo, P('S03', 'on above-average volume').diff_hi) }}).
* With the +12% / −8% bracket, which the prompt allows when the pivot is within 8% of the entry (true for at least
  {{ pct(1 - PF('S03', 'at least 7%').value, 0) }} of the signals), the result is no better ({{ spct(H('S03', 'A12')['mean']) }} per trade).{{ check(1 - PF('S03', 'at least 7%').value > 0.9, 'S03 pivot within 8% for nine signals in ten') }}
* **It lost in the first half of the window and made money in the second.** The average trade was negative in every
  year from 2018 to 2022 and positive in every year from 2023 to 2026 ({{ spct(min(Y('S03', y)['mean'] for y in (2023, 2024, 2025, 2026))) }} to {{ spct(max(Y('S03', y)['mean'] for y in (2023, 2024, 2025, 2026))) }}), as it was for any
  stock bought on the same days in all but the last of those years.
{{ check(all(Y('S03', y)['mean'] < 0 for y in (2018, 2019, 2020, 2021, 2022)) and all(Y('S03', y)['mean'] > 0 for y in (2023, 2024, 2025, 2026)), 'S03 negative 2018-2022, positive 2023-2026') }}{{ check(all(Y('S03', y).base > 0 for y in (2023, 2024, 2025)) and Y('S03', 2026).base < 0, 'S03 same-day universe positive 2023-2025, negative 2026') }}
{{ check(abs(H('S03').target - H('S03').breakeven) < 0.01, 'S03 target rate equals break-even rate') }}{{ check(H('S03', 'A', 'R3')['mean'] > 0.01 and H('S03', 'A', 'R3').excess < 0, 'S03 in R3: positive mean, negative edge') }}

**In other regimes**

{{ t_regimes('S03') }}

**Which rules earn their place** (exploratory)

{{ t_s03_kinds() }}

{{ t_exclusions('S03') }}

{{ t_score_items('S03') }}

* **If the screen has an advantage, it is more likely in plain new highs than in bases.** Stocks making a new
  52-week high within days of the previous one show an advantage of {{ est(K3('at most 5 sessions old').excess, K3('at most 5 sessions old').ex_lo, K3('at most 5 sessions old').ex_hi) }}; breakouts from a base of
  eight weeks or more, the pattern the prompt describes, show {{ est(K3('breakout from a base').excess, K3('breakout from a base').ex_lo, K3('breakout from a base').ex_hi) }}, and base breakouts below the
  52-week high {{ spct(K3('below the 52-week high').excess) }}. But the difference between new highs made within eight weeks of the previous one and base
  breakouts ({{ est(K3('continuation minus base').excess, K3('continuation minus base').ex_lo, K3('continuation minus base').ex_hi) }}) is not confirmed.{{ check(K3('continuation minus base').ex_lo < 0 < K3('continuation minus base').excess and K3('at most 5 sessions old').excess > K3('breakout from a base').excess, 'S03 new highs ahead of bases, unconfirmed') }}
* Both exclusions remove trades that did no worse than the ones kept (RSI above 80: {{ spct(EX('S03', 'rsi_gt80').removed_excess) }} against
  {{ spct(EX('S03', 'rsi_gt80').kept_excess) }}; more than 10% extended: {{ spct(EX('S03', 'extended').removed_excess) }}). In a momentum screen the strongest stocks are the ones these
  rules throw out.
* Of six scorecard items only the rising FY1 estimate shows a hint of value
  ({{ esti(SI('S03', 'est_revision')['diff'], SI('S03', 'est_revision').diff_lo, SI('S03', 'est_revision').diff_hi) }}). Each extra point changed the advantage by {{ est(SB('S03').slope_per_point, SB('S03').slope_lo, SB('S03').slope_hi) }}.
* The "late-stage base" exclusion cannot be applied as written (the prompt defines neither a base count nor where a
  trend starts). With a simple proxy, late-stage breakouts did no worse than other stocks bought on the same days
  ({{ spct(K3('late (4th+)').excess) }} against {{ spct(K3('early (1st-3rd)').excess) }} for early-stage ones), although in absolute terms they reached the target less often
  ({{ pct(K3('late (4th+)').target, 0) }} against {{ pct(K3('early (1st-3rd)').target, 0) }}).{{ check(K3('late (4th+)').excess >= K3('early (1st-3rd)').excess and K3('late (4th+)').target < K3('early (1st-3rd)').target, 'S03 late-stage: no worse relative, lower target rate') }}
* **Simply held, the picks did beat the average stock** (exploratory). After six months without a bracket they were
  {{ est(F('S03', 126).excess_vs_universe, F('S03', 126).ex_lo, F('S03', 126).ex_hi, 1) }} ahead of any stock bought the same day. The advantage is broad, not a few outliers: the
  picks' best 1% gained {{ spct(F('S03', 126).top1_mean, 0) }} more than the average stock, much like the best 1% of random stocks bought on the same days
  ({{ spct(F('S03', 126).rand_top1_mean, 0) }}); without each set's best 1%, the picks were {{ spct(F('S03', 126).without_top1, 1) }} against the average stock and the random stocks
  {{ spct(F('S03', 126).rand_without_top1, 1) }} (range {{ rng(F('S03', 126).rand_wo_lo, F('S03', 126).rand_wo_hi, 1) }}). Against the S&P 500 the held picks were {{ est(F('S03', 126).excess_vs_index, F('S03', 126).ix_lo, F('S03', 126).ix_hi, 1) }}.
  The +15% / −10% bracket gives most of that drift up (section 6.6).

**How many names it finds.** This is the widest screen: a median of {{ dec(FU('S03', 'technical module')['median'], 0) }} technical passers per session, {{ dec(FU('S03', 'unknown = pass')['median'], 0) }} after
the fundamental hard gates, nothing on {{ pct(FU('S03', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S03', 'unknown = fail').share_zero, 0) }} of sessions. The stocks that passed everything ({{ num(T1('S03', 'unknown = fail').n_trades) }} to
{{ num(T1('S03', 'unknown = pass').n_trades) }} trades) made {{ spct(T1('S03', 'unknown = pass')['mean']) }} to {{ spct(T1('S03', 'unknown = fail')['mean']) }} per trade, an advantage of {{ est(T1('S03', 'unknown = pass').excess, T1('S03', 'unknown = pass').ex_lo, T1('S03', 'unknown = pass').ex_hi) }} to
{{ est(T1('S03', 'unknown = fail').excess, T1('S03', 'unknown = fail').ex_lo, T1('S03', 'unknown = fail').ex_hi) }}: better than the technical module alone, not confirmed.

**Problems in the prompt text**

1. **The breakout is not fully defined.** The prompt equates the pivot with the base high, but it does not say how a
   base is delimited, what the pivot is for a plain new 52-week high, or which day is the breakout day when several
   qualify, and its first leg (a new 52-week high) needs no base at all: {{ pct(K3('previous high less than 8 weeks old').share_of_signals, 0) }} of the signals were new highs
   made within eight weeks of the previous one, for which the base length and depth the output table asks for do
   not exist. Two defensible readings of "a base of at least eight weeks" give different lists (appendix A).
2. **The stop, the entry and the exit describe three different trades.** The stop is said to sit just below the
   pivot, typically 7% to 10% from entry, but the pivot was a median {{ pct(PF('S03', 'pivot below the signal close, median').value, 1) }} below the price and at least 7% below
   on only {{ pct(PF('S03', 'at least 7%').value, 0) }} of the signal days. The prompt does allow the +12% / −8% pair when the pivot is within 8%, which
   covers at least nine signals in ten, but a stop "just below the pivot" would then be about 3% away, not 8%. The
   exit on a close below the pivot comes long before either stop: it ended {{ pct(H('S03', 'Bx').invalid, 0) }} of trades (see above). The 1.5:1
   ratio and the six-month horizon describe none of these versions.
3. **Three different limits for the distance above the pivot.** More than 10% is excluded, within 5% earns a
   point, and the entry rule buys only within 5% or on a low-volume retest of the pivot, which it does not define. A
   stock 5% to 10% above its pivot ({{ pct(K3('5-10 %').share_of_signals, 0) }} of signals) passes the screen and can be ranked first, but may only be
   bought after such a retest.
4. **The exclusions remove stocks that did no worse.** RSI above 80 flags {{ pct(EX('S03', 'rsi_gt80').share_of_gate_passers, 0) }} of the candidates and the
   extension guard {{ pct(EX('S03', 'extended').share_of_gate_passers, 0) }}; the trades they remove did at least as well as those kept. The late-stage guard rests on a
   base count the prompt does not define; under a simple count it would remove {{ pct(K3('late (4th+)').share_of_signals, 0) }} of signals, which did no
   worse than other stocks bought on the same days either.
5. **The base leg has no trend condition.** A close above an eight-week base counts even well below the 52-week
   high, although the scorecard note says the gate guarantees a price near it. Such breakouts were
   {{ pct(K3('below the 52-week high').share_of_signals, 0) }} of signals and had the weakest result of the breakout types ({{ spct(K3('below the 52-week high').excess) }} against any stock).
6. **The regime it is given is one of the two hardest, and the label does not stay put.** The calm uptrend is,
   with the quiet downtrend, where a +15% / −10% bracket did worst for the average stock (section 3), and its stretches lasted a median of
   {{ dec(PF('ALL', 'R4 runs: median').value, 0) }} sessions against a holding period of up to 126. As in the other prompts, the rebuilt fundamental gates
   leave a median of {{ dec(FU('S03', 'unknown = pass')['median'], 0) }} names a session from about {{ dec(FU('S03', 'technical module')['median'], 0) }}, and a "Soft Pass" report follows when none is left.
{{ check(PF('S03', 'at least 7%').value < 0.2 and EX('S03', 'rsi_gt80').removed_excess >= EX('S03', 'rsi_gt80').kept_excess and EX('S03', 'extended').removed_excess >= EX('S03', 'extended').kept_excess and K3('late (4th+)').excess >= K3('early (1st-3rd)').excess, 'S03 logic block') }}{{ check(K3('below the 52-week high').excess < min(K3(b).excess for b in ('previous high less than 8 weeks old', 'at most 5 sessions old', 'breakout from a base', 'also a new 52-week-high close')), 'S03 base breakouts below the high weakest') }}

**Verdict.** As a bracket trade in the regime it is assigned to, the breakout prompt broke even. In this sample it
did select stocks that went on to outperform the average stock over months, which is what momentum is known for, but
the bracket and the regime assignment work against it. Of the four it is the one whose trade most needs redesigning:
its picks did about as well against other stocks as the other screens' picks did, but no bracket tried did better
than break even in the calm uptrend, and in the other regimes its picks did worse on average than any stock bought on
the same days.{{ check(max(X('S03', b)['mean'] for b in BRACKETS) < 0.002 and all(H('S03', 'A', g).excess < 0 for g in ('R1', 'R2', 'R3')), 'S03: no bracket above break-even; behind any stock outside R4') }}

### 4.4 S04 Earnings-Surprise Drift

**What the rules select.** A stock that reported within the last ten sessions with earnings at least 5% above
consensus, gapped up at least 3% on the report, has held that gap on every close since, and whose FY1 consensus has
been raised by at least 3% since the report. The last condition is the prompt's own substitute for "guidance
raised"; company guidance is not available historically, so the substitute is used for every stock. Dropped:
stocks already more than 20% above the pre-report close. The earnings calendar starts in 2020, so this prompt is
tested from 2020 on.

**In earnings-season weeks, its own regime**

{{ t_arms('S04') }}

* Bought at the next open, {{ pct(H('S04').target) }} of trades reached +12% before −8% and the average trade made
  {{ est(H('S04')['mean'], H('S04').mean_lo, H('S04').mean_hi) }}.
* Any liquid stock bought at the same opens: {{ pct(H('S04').base_target) }} and {{ spct(H('S04').base) }}. The picks' advantage is
  {{ est(H('S04').excess, H('S04').ex_lo, H('S04').ex_hi) }}; they reached the target {{ pts(PT('S04').hit_edge) }} points more often ({{ pts(PT('S04').hit_lo) }} to {{ pts(PT('S04').hit_hi) }}).
* **The gap-floor exit lowered the result.** Selling on a close below the report-day low or the pre-report close
  ends {{ pct(H('S04', 'Bx').invalid, 0) }} of trades, and on the same entries the average trade is {{ pp(abs(P('S04', 'gap floor')['diff'])) }} percentage points lower (range
  {{ pp(abs(P('S04', 'gap floor').diff_hi)) }} to {{ pp(abs(P('S04', 'gap floor').diff_lo)) }}, which reaches zero: a borderline result).{{ check(P('S04', 'gap floor')['diff'] < 0 and abs(P('S04', 'gap floor').diff_hi) < 0.0005, 'S04 gap-floor exit: negative, range reaches zero') }}
* **The consolidation wait changes nothing.** Because the consensus snapshot that confirms the revision arrives
  days after the report, only {{ num(H('S04').n_signals - H('S04', 'Be').n_signals) }} of {{ num(H('S04').n_signals) }} signals come earlier than the second session after the reaction.
  Those early trades did badly ({{ spct(K4('0-1 sessions')['mean']) }} over {{ num(K4('0-1 sessions').n_trades) }} trades), but the wait does not avoid them: in most of those
  earnings events it buys the same stock a session or two later, and those later entries did no better. Traded with
  the wait, the screen made {{ spct(H('S04', 'Be')['mean']) }} per trade over {{ num(H('S04', 'Be').n_trades) }} trades, against {{ spct(H('S04')['mean']) }} without it; on the same signals the
  difference is {{ est(P('S04', 'entry not before')['diff'], P('S04', 'entry not before').diff_lo, P('S04', 'entry not before').diff_hi) }}.
{{ check(abs(H('S04', 'Be')['mean'] - H('S04')['mean']) < 0.001 and abs(H('S04', 'Be').n_trades - H('S04').n_trades) < 20 and P('S04', 'entry not before').diff_lo < 0 < P('S04', 'entry not before').diff_hi and abs(P('S04', 'entry not before')['diff']) < 0.001, 'S04 consolidation wait: same result') }}

**In other regimes**

{{ t_regimes('S04') }}

The prompt is assigned to "any regime". In the two uptrend regimes the picks made {{ spct(H('S04', 'A', 'R3')['mean']) }} and
{{ spct(H('S04', 'A', 'R4')['mean']) }} per trade; in the two downtrend regimes they lost {{ pp(abs(H('S04', 'A', 'R1')['mean'])) }}% and {{ pp(abs(H('S04', 'A', 'R2')['mean'])) }}%
({{ num(H('S04', 'A', 'R1').n_trades + H('S04', 'A', 'R2').n_trades) }} trades, {{ num(round(H('S04', 'A', 'R1').top_year_trade_share * H('S04', 'A', 'R1').n_trades + H('S04', 'A', 'R2').top_year_trade_share * H('S04', 'A', 'R2').n_trades)) }} of them in 2022). The panic-session range includes zero, and the quiet-downtrend result rests on about
{{ dec(H('S04', 'A', 'R2').eff_months, 0) }} independent months, too few for a range.{{ check(H('S04', 'A', 'R2').eff_months < MIN_EFF_MONTHS <= H('S04', 'A', 'R1').eff_months and H('S04', 'A', 'R1').mean_lo < 0 < H('S04', 'A', 'R1').mean_hi, 'S04 downtrend: R1 range includes zero, R2 too few months') }} In the quiet downtrend any stock
bought on the same days lost about as much ({{ spct(H('S04', 'A', 'R2').base) }}); in panic sessions any stock made {{ spct(H('S04', 'A', 'R1').base) }} and the picks trailed it
by {{ pp(abs(H('S04', 'A', 'R1').excess)) }} points ({{ esti(H('S04', 'A', 'R1').excess, H('S04', 'A', 'R1').ex_lo, H('S04', 'A', 'R1').ex_hi) }}), {{ pct(H('S04', 'A', 'R1').top_year_trade_share, 0) }} of those trades in 2022. The downtrend result is mostly one difficult
year rather than a measured weakness of the screen, but in that year the picks did worse than the market in panic
sessions. Outside the earnings-season weeks the screen still fires on late reporters, with a weaker result
({{ spct(H('S04', 'A', 'OFFSEASON')['mean']) }}).{{ check(H('S04', 'A', 'R1').base > 0 > H('S04', 'A', 'R1').excess and H('S04', 'A', 'R1').ex_lo < 0 < H('S04', 'A', 'R1').ex_hi and H('S04', 'A', 'R1').top_year_trade_share > 0.5 and int(H('S04', 'A', 'R1').top_year) == 2022, 'S04 in R1: any stock positive, picks behind, unconfirmed, mostly 2022') }}
{{ check(int(H('S04', 'A', 'R1').top_year) == 2022 and int(H('S04', 'A', 'R2').top_year) == 2022 and H('S04', 'A', 'R1').mean_hi > 0 and H('S04', 'A', 'R2').mean_hi > 0 and H('S04', 'A', 'R2').base < 0, 'S04 downtrend: mostly 2022, ranges include zero, R2 universe also lost') }}
{{ check(H('S04', 'A', 'R1')['mean'] < 0 and H('S04', 'A', 'R2')['mean'] < 0 and H('S04', 'A', 'R3')['mean'] > 0 and H('S04', 'A', 'R4')['mean'] > 0, 'S04 positive in uptrend regimes, negative in downtrend regimes') }}

**Which rules earn their place** (exploratory)

{{ t_s04_gates() }}

{{ t_s04_extras() }}

{{ t_exclusions('S04') }}

{{ t_score_items('S04') }}

* **The revision gate removes most candidates without a measurable gain.** Surprise, gap and held gap alone give
  {{ num(G4('no revision test)').n_trades) }} trades with an average of {{ spct(G4('no revision test)')['mean']) }} and an advantage of {{ spct(G4('no revision test)').excess) }}; adding the revision gate leaves
  {{ num(H('S04').n_trades) }} trades at {{ spct(H('S04')['mean']) }} and {{ spct(H('S04').excess) }}. The gate also delays the entry until the next consensus snapshot.
* **Whether a stock beat or missed made no measurable difference, and among the picks the smaller beats did better.**
  Stocks that missed made {{ spct(G4('surprise <= 0').excess) }} relative to any stock, stocks that beat by more than 5% {{ spct(G4('surprise > 5 % only').excess) }} (difference
  {{ esti(G4('beats above 5 % minus misses').excess, G4('beats above 5 % minus misses').ex_lo, G4('beats above 5 % minus misses').ex_hi) }}). Among the picks, beats of 5% to 10% were {{ est(K4('5%..10%').excess, K4('5%..10%').ex_lo, K4('5%..10%').ex_hi) }} ahead of any stock
  ({{ num(K4('5%..10%').n_trades) }} trades) and beats of more than 50% {{ spct(K4('> 50%').excess) }}: the opposite of the prompt's ranking, which rewards larger
  surprises (difference {{ esti(K4('minus beats above 50%').excess, K4('minus beats above 50%').ex_lo, K4('minus beats above 50%').ex_hi) }}; exploratory).{{ check(G4('beats above 5 % minus misses').ex_lo < 0 < G4('beats above 5 % minus misses').excess and K4('minus beats above 50%').ex_lo > 0 and K4('5%..10%').ex_lo > 0 and K4('> 50%').excess < 0.002, 'S04 surprise: direction unconfirmed, small beats ahead of large ones') }}
* The "exhausted reaction" exclusion removes trades that did no worse than the ones kept ({{ spct(EX('S04', 'exhausted').removed_excess) }} against
  {{ spct(EX('S04', 'exhausted').kept_excess) }}).
* No scorecard item separates better trades from worse ones; each extra point changed the advantage by
  {{ est(SB('S04').slope_per_point, SB('S04').slope_lo, SB('S04').slope_hi) }}.
* **Simply held, the picks did beat the average stock** (exploratory): {{ est(F('S04', 126).excess_vs_universe, F('S04', 126).ex_lo, F('S04', 126).ex_hi, 1) }} after six months,
  and {{ est(F('S04', 126).excess_vs_index, F('S04', 126).ix_lo, F('S04', 126).ix_hi, 1) }} against the S&P 500. As with the breakout picks the advantage is broad: the
  picks' best 1% ({{ spct(F('S04', 126).top1_mean, 0) }}) were about as large as the best 1% of random stocks bought on the same days ({{ spct(F('S04', 126).rand_top1_mean, 0) }}),
  and without each set's best 1% the picks were {{ spct(F('S04', 126).without_top1, 1) }} against the average stock and the random stocks {{ spct(F('S04', 126).rand_without_top1, 1) }}.

**How many names it finds.** This is the narrowest screen: a median of {{ dec(FU('S04', 'technical module')['median'], 0) }} passers per session and none on
{{ pct(FU('S04', 'technical module').share_zero, 0) }} of earnings-season sessions. After the fundamental hard gates nothing is left on {{ pct(FU('S04', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S04', 'unknown = fail').share_zero, 0) }} of
sessions. The stocks that passed everything ({{ num(T1('S04', 'unknown = fail').n_trades) }} to {{ num(T1('S04', 'unknown = pass').n_trades) }} trades in six years, about fifteen to twenty a year) did
better: {{ spct(T1('S04', 'unknown = pass')['mean']) }} to {{ spct(T1('S04', 'unknown = fail')['mean']) }} per trade, an advantage over any stock of {{ est(T1('S04', 'unknown = pass').excess, T1('S04', 'unknown = pass').ex_lo, T1('S04', 'unknown = pass').ex_hi) }} to
{{ est(T1('S04', 'unknown = fail').excess, T1('S04', 'unknown = fail').ex_lo, T1('S04', 'unknown = fail').ex_hi) }}. This is the one screen where the stocks that passed every rebuilt gate did measurably better
than any stock (S03's full passers were also ahead, without a confirmed difference). It is also one cell among many
that were looked at, on few trades, so it is worth watching and too thin to rely on.{{ check(all(T1(k, s).ex_lo > 0 for s in ('unknown = pass', 'unknown = fail') for k in ('S04',)) and all(not (T1(k, s).ex_lo > 0) for s in ('unknown = pass', 'unknown = fail') for k in ('S00', 'S01', 'S02', 'S03')) and T1('S03', 'unknown = pass').excess > 0 > T1('S03', 'unknown = pass').ex_lo, 'full passers: only S04 measurably ahead of any stock; S03 ahead, unconfirmed') }}

**Problems in the prompt text**

1. **"Guidance raised" is not defined, and its stand-in measures the beat again.** The prompt does not say which
   guidance, compared with what, or by how much. For companies that do not guide it substitutes a 3% rise in the
   FY1 consensus since the report; with no guidance history, this back-test had to use that substitute for every
   stock. It removed most candidates ({{ num(G4('no revision test)').n_trades) }} trades without it, {{ num(H('S04').n_trades) }} with it) and did not select better ones.
2. **"Report day" is tied to the release time only by a gloss.** The gap, the low, the volume and the day count are
   all measured on the "report day"; only the stop rule glosses it as the gap day. For a company that reports after
   the close the reaction comes on the next session, and the prompt should say that this is the session meant. (The
   back-test uses the first session after the release.)
3. **The stop and the gap-floor exit sit close to the entry.** The prompt places the stop below the report-day low
   where that is within 8%, and exits on a close below that low or below the pre-report close. The floor, the higher
   of the two, was less than 8% below the price for {{ pct(PF('S04', 'gap floor less than 8%').value, 0) }} of signals (median {{ pct(PF('S04', 'gap floor below the signal close, median').value, 1) }}), so for most picks the
   prompt's stop sits at or just below that floor, not at the −8% default used for the plain bracket here, and the
   close below the floor usually comes before either. Traded with the floor exit, {{ pct(H('S04', 'Bx').invalid, 0) }} of trades ended on it and the
   result was lower (see above).
4. **The EV/EBITDA cap could not be tested as the prompt specifies it.** The prompt replaces the below-history
   valuation gate with a cap at the 75th percentile of the stock's own five-year range, recalculated with the
   post-report trailing EBITDA, so that a stock may re-rate after a beat. In this back-test a quarter's statement
   counts as known only 45 days after the quarter ends (later after a fiscal year end), so for {{ pct(PF('S04', 'not yet usable on the signal day').value, 0) }} of the signals the multiple was computed with
   the previous quarter's EBITDA (the median signal came {{ num(PF('S04', 'days from the end of the reported quarter').value) }} days after the quarter end). That makes a stock that has
   just beaten look more expensive than the prompt intends. Measured that way, the trades that passed the cap
   trailed those that failed it by {{ pp(abs(FO('S04', 'P75')['diff'])) }} points (range {{ pp(abs(FO('S04', 'P75').diff_hi)) }} to {{ pp(abs(FO('S04', 'P75').diff_lo)) }}) against any stock. Whether the cap as
   written does the same is not known.
5. **The ranking rewards the size of the surprise, but bigger beats did not drift further.** Beats of more than
   50% did worse than beats of 5% to 10% relative to any stock ({{ spct(K4('> 50%').excess) }} against {{ spct(K4('5%..10%').excess) }}; difference
   {{ esti(K4('minus beats above 50%').excess, K4('minus beats above 50%').ex_lo, K4('minus beats above 50%').ex_hi) }}; the smaller group has {{ num(K4('5%..10%').n_trades) }} trades).{{ check(PF('S04', 'not yet usable on the signal day').value > 0.6 and FO('S04', 'P75').diff_hi < 0, 'S04 EV/EBITDA cap: mostly previous-quarter EBITDA, passers behind') }}
6. **The season window and the growth gate leave cases open.** The "weeks 2 to 7" window misses many reports:
   {{ num(H('S04', 'A', 'OFFSEASON').n_trades) }} trades fell outside it against {{ num(H('S04', 'A', 'SEASON').n_trades) }} inside. The three-year EPS growth gate cannot be computed when
   earnings were zero or negative at either end, which was the case for {{ pct(PF('S04', 'undefined').value, 0) }} of the technical passers; the
   prompt does not say whether they pass (this back-test fails them).
7. **The Soft Pass matters more here than anywhere.** Nothing passes the rebuilt gates on {{ pct(FU('S04', 'unknown = pass').share_zero, 0) }} to
   {{ pct(FU('S04', 'unknown = fail').share_zero, 0) }} of season sessions, and the fallback then writes a full report on a stock that failed a gate, although in this
   screen the stocks that passed every gate were the better ones (see above).
{{ check(FO('S04', 'P75').diff_hi < 0 and K4('> 50%').excess < K4('5%..10%').excess and PF('S04', 'gap floor less than 8%').value > 0.5 and T1('S04', 'unknown = pass').ex_lo > 0, 'S04 logic block') }}

**Verdict.** The earnings-drift prompt made money on average ({{ spct(H('S04')['mean']) }} per trade, with a range of {{ rng(H('S04').mean_lo, H('S04').mean_hi) }} that
includes zero), with better results in uptrend regimes, and held without a bracket its picks kept drifting ahead of the
average stock for months (exploratory). The advantage over any stock with the bracket is small and unconfirmed. Its
gap-floor exit did not help and probably hurt, and its revision gate is not earning the candidates it costs.{{ check(H('S04').mean_lo < 0 < H('S04')['mean'], 'S04 average trade: range includes zero') }} Its downtrend results were weaker, but they come mostly from 2022 and cannot be told apart from zero.

## 5. The control: what the oversold prompt actually delivers

The oversold prompt was run through the same machinery so that the new prompts can be compared with something you
already trust.

{{ t_arms('S00') }}

* **Your observation holds.** In {{ episodes_up('S00')[0] }} of the {{ episodes_up('S00')[1] }} panic episodes since 2018 the picks made money on average. In the two
  most recent ones, which are the ones you are most likely to have traded, {{ pct(EP('S00', '2025')['target'], 0) }} and {{ pct(EP('S00', '2026')['target'], 0) }} of trades reached +12%
  before −8%.
* **So did everything else.** A random liquid stock bought at the same opens reached its target in {{ pct(EP('S00', '2025').base_target, 1) }} and
  {{ pct(EP('S00', '2026').base_target, 1) }} of trades in those two episodes. Over all {{ episodes_up('S00')[1] }} episodes, the picks' advantage is {{ est(PT('S00').excess, PT('S00').ex_lo, PT('S00').ex_hi) }} per
  trade.
* **One episode can undo the rest.** February to June 2020 produced {{ num(EP('S00', '2020').n_trades) }} trades, {{ pct(EP('S00', '2020').n_trades / H('S00').n_trades, 0) }} of the total, of which
  only {{ pct(EP('S00', '2020')['target'], 0) }} reached the target: the screen kept buying as the market kept falling. That is why the average trade
  over all episodes is only {{ est(H('S00')['mean'], H('S00').mean_lo, H('S00').mean_hi) }}.
* **Waiting for stabilisation, as the prompt requires, made no measurable difference to the average trade.** The
  same signals bought at the next open or after five sessions without a new low differed by
  {{ est(X0('waiting minus')['mean'], X0('waiting minus').mean_lo, X0('waiting minus').mean_hi) }} per trade on the {{ num(X0('waiting minus').n_trades) }} trades the waiting rule takes ({{ spct(P('S00', 'wait')['diff']) }} on the simple version's
  trades, section 6.1). It did not help the picks against other stocks: on the signals the waiting rule eventually
  buys, the next-open entry was {{ est(X0('the same signals bought').excess, X0('the same signals bought').ex_lo, X0('the same signals bought').ex_hi) }} ahead of any stock bought that day (p {{ pval(X0('the same signals bought').ex_p) }}, not enough
  for a panic screen, section 2), and the entry after the wait {{ est(X0('arm B').excess, X0('arm B').ex_lo, X0('arm B').ex_hi) }}. That set leaves out the signals whose
  stock never stabilised, which is known only afterwards; bought at the next open, all signals were {{ spct(H('S00').excess) }} ahead (table
  above). While the screen waited, the market recovered without it.{{ check(X0('the same signals bought').ex_p > 0.01 and X0('the same signals bought').excess > H('S00').excess, 'S00 wait subset: p above 0.01, lead larger than on all signals') }}{{ check(X0('the same signals bought').ex_lo > 0 and X0('arm B').excess < 0 and X0('arm B').base > X0('the same signals bought').base, 'S00 wait: edge lost while the market recovered') }}
* **On all sessions, not only panic ones,** the picks made {{ spct(H('S00', 'A', 'ALL')['mean']) }} per trade with an advantage of
  {{ est(H('S00', 'A', 'ALL').excess, H('S00', 'A', 'ALL').ex_lo, H('S00', 'A', 'ALL').ex_hi) }}. Per trade the panic sessions look no better than the rest, because the 2020 episode weighs so
  heavily. Counting each signal day once, the average pick made {{ spct(H('S00', 'A', 'R1').day_mean) }} on panic days, {{ spct(H('S00', 'A', 'R2').day_mean) }} in the quiet
  downtrend, {{ spct(H('S00', 'A', 'R3').day_mean) }} in the nervous uptrend, and lost {{ pp(abs(H('S00', 'A', 'R4').day_mean)) }}% in the calm uptrend ({{ pp(abs(H('S00', 'A', 'R4')['mean'])) }}% per trade). The S00
  prompt itself has no regime table; the calm uptrend is where it would have needed one.
{{ check(H('S00', 'A', 'R4').day_mean < 0 and H('S00', 'A', 'R4')['mean'] < 0 and H('S00', 'A', 'R1').day_mean > max(H('S00', 'A', g).day_mean for g in ('R2', 'R3', 'R4')), 'S00 by regime, day-weighted: R1 best, R4 negative') }}

![The oversold picks, panic episode by panic episode](results/figures/fig5_s00_episodes.png)

{{ t_episodes('S00') }}

{{ t_regimes('S00') }}

The same exploratory look at S00's own rules. The "falling knife" exclusion (RSI below 15) removes trades that did
worse than the ones kept ({{ spct(EX('S00', 'rsi_lt15').removed_excess) }} against {{ spct(EX('S00', 'rsi_lt15').kept_excess) }} relative to any stock; difference
{{ est(EX('S00', 'rsi_lt15')['diff'], EX('S00', 'rsi_lt15').diff_lo, EX('S00', 'rsi_lt15').diff_hi) }}, appendix D). Their raw loss of {{ pp(abs(EX('S00', 'rsi_lt15').removed_mean)) }}% per trade is mostly the 2020 crash, when any stock bought
on the same days lost {{ pp(abs(EX('S00', 'rsi_lt15').removed_mean - EX('S00', 'rsi_lt15').removed_excess)) }}%, so the range rests on very few independent months: one episode rather than an
established effect.{{ check(EX('S00', 'rsi_lt15').diff_lo > 0, 'S00 falling knife: range above zero') }} The exclusion of stocks more than 25% below their 50-day average, which
the prompt suspends when the S&P 500 itself closes more than 10% below its own 50-day average (its "systemic-panic
switch"), removes trades that did no worse than the ones kept on the days it applies ({{ spct(EX('S00', 'fence').removed_excess) }} against
{{ spct(EX('S00', 'fence').kept_excess) }} relative to any stock; the difference is not distinguishable from zero). On the days the switch let such
stocks in ({{ pct(X0('kept only because of the switch').share_of_signals, 0) }} of the panic-regime signals) they were the weakest picks: {{ spct(X0('kept only because of the switch')['mean']) }} per trade and
{{ spct(X0('kept only because of the switch').excess) }} against any stock, against {{ spct(X0('other picks on the same panic days').excess) }} for the other picks on the same days (appendix B; too few
independent months for a range). Its scorecard does not rank the picks either ({{ esti(SB('S00').slope_per_point, SB('S00').slope_lo, SB('S00').slope_hi) }} per
point).
{{ check(EX('S00', 'fence').diff_lo < 0 < EX('S00', 'fence').diff_hi and EX('S00', 'rsi_lt15').removed_excess < EX('S00', 'rsi_lt15').kept_excess and EX('S00', 'rsi_lt15').removed_mean - EX('S00', 'rsi_lt15').removed_excess < -0.02, 'S00 exclusions: fence unconfirmed, RSI<15 removes weaker trades in a falling market') }}{{ check(X0('kept only because of the switch')['mean'] < 0 and X0('kept only because of the switch').excess < X0('other picks on the same panic days').excess and X0('kept only because of the switch').eff_months < MIN_EFF_MONTHS, 'S00 switch admissions weakest, too few months for a range') }}

**What this means for the comparison.** The honest benchmark for the new prompts is not "an advantage over the
market" but "what S00 does": make money when its regime is favourable, with no confirmed stock-picking advantage.
By that benchmark S01, S02 and S04 are in the same class as the prompt you trust: they made money when their regime
was favourable, and so did a random liquid stock bought on the same days. Neither they nor S00 has shown that the
particular stock picked matters. S03 falls short even of that, because of its regime and bracket.
{{ check(episodes_up('S00')[0] >= 7, 'S00 made money in most episodes') }}{{ check(EP('S00', '2020')['target'] < 0.30, 'S00 2020 episode target rate below 30%') }}

## 6. What the prompts' rules add, across all five

Everything in this section is exploratory (section 2).

### 6.1 The prescribed entries and exits

Each row applies one of a prompt's own rules, or a reading of a detail the prompts leave open (the stop taken on a
closing basis, and for S03 an exit on any close below the pivot), to the trades of the simple version, so the
comparison is between the same signals traded two ways.

{{ t_paired() }}

For the entry filters (rows that say "trades it keeps versus trades it rejects") the difference is measured on the
edge over the same-day universe, because kept and rejected trades are opened on different days; it therefore need
not equal the gap between the two means shown. The S04 row trades the same signals with and without its wait. The
second table splits each "as written" result into what the entry selects and what the exit rule adds or removes.

{{ t_decomp() }}

* S02's moving-average exit lowered the average trade by about half a point on either set of entries:
  {{ est(P('S02', '200-day')['diff'], P('S02', '200-day').diff_lo, P('S02', '200-day').diff_hi) }} on the simple version's trades (first table) and
  {{ est(H('S02', 'Bx').exit_diff, H('S02', 'Bx').exit_lo, H('S02', 'Bx').exit_hi) }} on its own (second table), a borderline result. S04's gap-floor exit lowered
  it by {{ pp(abs(P('S04', 'gap floor')['diff'])) }} points, with a range that reaches zero. S01's higher-low exit rarely triggers and changes nothing. S03's failed-breakout exit triggers in most trades and replaces stop-outs with earlier, smaller
  gains and losses, which leaves the average where it was.
* None of the entry refinements (S00's stabilisation wait, S02's turn signal, S03's buy zone, S04's consolidation
  wait) improves the result. S01's limit order gets a better price on the trades that fill and misses the stronger
  half.{{ check(all(P(k, r).diff_lo < 0 < P(k, r).diff_hi for k, r in (('S00', 'wait for 5 sessions'), ('S02', 'turn-signal'), ('S03', 'buy zone'), ('S04', 'entry not before'))), 'entry refinements: none confirmed') }}
* Taking the stop on a closing basis instead of intraday was slightly better in all five screens
  ({{ spct(min(P(k, 'closing basis')['diff'] for k in KEYS)) }} to {{ spct(max(P(k, 'closing basis')['diff'] for k in KEYS)) }} per trade), never by a margin distinguishable from zero. The prompts do not say which is
  meant.
{{ check(all(P(k, 'closing basis')['diff'] > 0 for k in KEYS) and all(P(k, 'closing basis').diff_lo < 0 for k in KEYS), 'closing-basis stop: positive everywhere, never confirmed') }}

### 6.2 Other exit rules

Each exit rule below was run as a strategy of its own: every signal of the screen in its own regime, bought at the
next open, with at most one position per stock at a time under that rule. A longer exit therefore takes fewer
trades. Each rule was also applied to five stocks drawn at random and bought at the same open, and to five drawn
from the stocks whose volatility was similar to the pick's that day (the same fifth of the universe by 60-session
volatility). This describes what happened in the sample. It is exploration, not an optimised rule: with twelve exit
rules and five screens, a few ranges exclude zero by chance alone. Five comparison stocks per trade also make this
comparison noisier than the one against the whole universe in section 6.6, so the two do not match exactly (S04 held
six months, the same {{ num(X('S04', 'hold 126 sessions').n) }} positions: {{ spct(X('S04', 'hold 126 sessions').excess, 1) }} here, {{ spct(F('S04', 126).excess_vs_universe, 1) }} there).
{{ check(int(X('S04', 'hold 126 sessions').n) == int(F('S04', 126).n), 'exit study and forward returns: same S04 positions') }}

{{ t_exit_summary() }}

{{ t_exit_edges() }}

* **The stop ends most trades, for picks and for random stocks alike.** With a +12% target and no stop,
  {{ pct(min(X(k, 'target +12 % only (no stop)').target for k in KEYS), 0) }} to {{ pct(max(X(k, 'target +12 % only (no stop)').target for k in KEYS), 0) }} of the picks reached +12% within six months, against {{ pct(min(X(k, '+12 % / -8 %').target for k in KEYS), 0) }} to {{ pct(max(X(k, '+12 % / -8 %').target for k in KEYS), 0) }} with the −8% stop
  in place. The price of having no stop: {{ pct(min(X(k, 'target +12 % only (no stop)').mae_worse_than_20pct for k in KEYS), 0) }} to {{ pct(max(X(k, 'target +12 % only (no stop)').mae_worse_than_20pct for k in KEYS), 0) }} of those trades were at some point down 20% or more.
* **Wider brackets raise the average trade for picks and random stocks alike.** At +30% / −20% the oversold picks
  averaged {{ spct(X('S00', '+30 % / -20 %')['mean'], 1) }} and random stocks {{ spct(X('S00', '+30 % / -20 %').control_mean, 1) }}. The gain comes from being invested {{ dec(X('S00', '+30 % / -20 %').hold / X('S00', '+12 % / -8 %').hold, 1) }} times longer in a
  market that rose, not from the exit rule.
* **No bracket rescues the breakout screen in the calm uptrend.** Its average trade stays between
  {{ spct(min(X('S03', e)['mean'] for e in BRACKETS), 1) }} and {{ spct(max(X('S03', e)['mean'] for e in BRACKETS), 1) }} for every bracket tried, and held for six months it was
  {{ esti(X('S03', 'hold 126 sessions')['mean'], X('S03', 'hold 126 sessions').mean_lo, X('S03', 'hold 126 sessions').mean_hi, 1) }}, a range that includes zero. What does show is an advantage over other
  stocks that grows with the time held: {{ est(X('S03', 'hold 63 sessions').excess, X('S03', 'hold 63 sessions').ex_lo, X('S03', 'hold 63 sessions').ex_hi) }} after 63 sessions and
  {{ est(X('S03', 'hold 126 sessions').excess, X('S03', 'hold 126 sessions').ex_lo, X('S03', 'hold 126 sessions').ex_hi) }} after 126, and about the same against stocks of similar volatility. The
  breakout picks were better than the average stock bought on those days; the average stock bought on those days
  did poorly ({{ spct(X('S03', 'hold 63 sessions').control_mean, 1) }} over 63 sessions).
* **Earnings-drift picks gain from more time.** Held for six months they averaged
  {{ esti(X('S04', 'hold 126 sessions')['mean'], X('S04', 'hold 126 sessions').mean_lo, X('S04', 'hold 126 sessions').mean_hi, 1) }}, which is {{ est(X('S04', 'hold 126 sessions').excess, X('S04', 'hold 126 sessions').ex_lo, X('S04', 'hold 126 sessions').ex_hi, 1) }} more than random stocks. With
  the −8% stop and no target they averaged {{ esti(X('S04', 'stop -8 % only (no target)')['mean'], X('S04', 'stop -8 % only (no target)').mean_lo, X('S04', 'stop -8 % only (no target)').mean_hi, 1) }}; the advantage over random stocks under that
  rule, {{ est(X('S04', 'stop -8 % only (no target)').excess, X('S04', 'stop -8 % only (no target)').ex_lo, X('S04', 'stop -8 % only (no target)').ex_hi, 1) }}, is not confirmed.
* **The pullback picks were ahead of random stocks under every exit rule tried**, by {{ pp(min(X('S02', e).excess for e in EXITS), 1) }} to {{ pp(max(X('S02', e).excess for e in EXITS), 1) }} percentage
  points. The range excludes zero for the wider volatility-scaled bracket, for the 21-session hold and for the target
  without a stop ({{ esti(X('S02', 'target +12 % only (no stop)').excess, X('S02', 'target +12 % only (no stop)').ex_lo, X('S02', 'target +12 % only (no stop)').ex_hi) }}), where {{ pct(X('S02', 'target +12 % only (no stop)').mae_worse_than_20pct, 0) }} of the trades were at some point down 20% or more.
  These trades come from the same signals under twelve exits, so the rows are one piece of evidence, not twelve,
  and a range that ends within a few tenths of a point of zero can flip with another random draw of comparison
  stocks. The lead over random stocks is that of uptrend stocks in general: against other stocks in an uptrend the
  picks were level (section 4.2).
* **No exit rule put the early-recovery picks measurably ahead.** Under the fixed brackets they were within
  {{ pp(max(abs(X('S01', e).excess) for e in BRACKETS), 1) }} points of random stocks (every range includes zero). The longer they were held, the further they fell behind
  random stocks bought on the same panic days: {{ est(X('S01', 'hold 126 sessions').excess, X('S01', 'hold 126 sessions').ex_lo, X('S01', 'hold 126 sessions').ex_hi, 1) }} after six months, and
  {{ est(X('S01', 'hold 126 sessions').excess_vq, X('S01', 'hold 126 sessions').vq_lo, X('S01', 'hold 126 sessions').vq_hi, 1) }} against stocks of similar volatility.
* **A bracket scaled to each stock's own volatility helped the oversold screen.** With the stop at twice the 14-day
  average true range (kept between 4% and 30%) and the target at one and a half times the stop, the oversold picks
  averaged
  {{ esti(X('S00', 'stop 2 x ATR, target 3 x ATR')['mean'], X('S00', 'stop 2 x ATR, target 3 x ATR').mean_lo, X('S00', 'stop 2 x ATR, target 3 x ATR').mean_hi, 1) }} per trade over {{ dec(X('S00', 'stop 2 x ATR, target 3 x ATR').hold, 0) }} sessions, against {{ spct(X('S00', '+12 % / -8 %')['mean'], 1) }} over {{ dec(X('S00', '+12 % / -8 %').hold, 0) }} sessions with the fixed
  bracket. Most of that gain is not specific to the picks: random stocks under the same rule averaged {{ spct(X('S00', 'stop 2 x ATR, target 3 x ATR').control_mean, 1) }}.
  The picks' advantage under this rule is {{ est(X('S00', 'stop 2 x ATR, target 3 x ATR').excess, X('S00', 'stop 2 x ATR, target 3 x ATR').ex_lo, X('S00', 'stop 2 x ATR, target 3 x ATR').ex_hi) }}, or {{ est(X('S00', 'stop 2 x ATR, target 3 x ATR').excess_vq, X('S00', 'stop 2 x ATR, target 3 x ATR').vq_lo, X('S00', 'stop 2 x ATR, target 3 x ATR').vq_hi) }} against stocks of similar
  volatility. For the four new screens this bracket changed the average trade by less than half a percentage point. It is one
  in-sample observation among many and would need to be tested forward before it is relied on.
{{ check(all(X(k, 'target +12 % only (no stop)').target > X(k, '+12 % / -8 %').target + 0.15 for k in KEYS), 'no-stop variant reaches target far more often') }}{{ check(X('S00', 'stop 2 x ATR, target 3 x ATR').mean_lo > 0 and X('S00', '+12 % / -8 %').mean_lo < 0, 'S00 ATR bracket reliably positive, fixed bracket not') }}{{ check(X('S00', 'stop 2 x ATR, target 3 x ATR').ex_lo > 0 and X('S00', 'stop 2 x ATR, target 3 x ATR').vq_lo > 0, 'S00 ATR bracket ahead of both control sets') }}{{ check(X('S03', 'hold 126 sessions').ex_lo > 0 and X('S03', 'hold 63 sessions').ex_lo > 0 and X('S03', 'hold 126 sessions').vq_lo > 0 and X('S03', 'hold 126 sessions').mean_lo < 0, 'S03 held: ahead of random stocks, mean not reliably positive') }}{{ check(X('S04', 'hold 126 sessions').ex_lo > 0 and X('S04', 'hold 126 sessions').mean_lo > 0 and X('S04', 'stop -8 % only (no target)').ex_lo < 0 < X('S04', 'stop -8 % only (no target)').mean_lo, 'S04: hold 126 ahead, stop-only unconfirmed') }}{{ check(all(X('S02', e).excess > 0 for e in EXITS) and X('S02', 'stop 3 x ATR, target 4.5 x ATR').ex_lo > 0 and X('S02', 'hold 21 sessions').ex_lo > 0 and X('S02', 'target +12 % only (no stop)').ex_lo > 0, 'S02 ahead under every exit') }}{{ check(all(X('S01', e).ex_lo < 0 for e in EXITS) and X('S01', 'hold 126 sessions').excess < X('S01', 'hold 63 sessions').excess < X('S01', 'hold 21 sessions').excess < 0 and X('S01', 'hold 126 sessions').vq_hi < 0, 'S01: no exit ahead; further behind the longer held') }}{{ check(all(abs(X(k, 'stop 2 x ATR, target 3 x ATR')['mean'] - X(k, BASE_EXIT[k])['mean']) < 0.005 for k in NEW), 'ATR bracket changes the new screens by under half a point') }}

Holding the entries fixed instead (the simple version's trades, with each exit rule applied to those same trades)
is not used here, because it stacks several positions in one stock under the longer exits: a stock that is stopped
out is often bought again a few days later, and {{ pct(H('S00').reentry5, 0) }} of the oversold screen's trades are such re-entries. Held fixed,
the same entries show {{ spct(XF('S00', 'stop 2 x ATR, target 3 x ATR')['mean'], 1) }} instead of {{ spct(X('S00', 'stop 2 x ATR, target 3 x ATR')['mean'], 1) }} for the volatility-scaled bracket and {{ spct(XF('S00', 'hold 63 sessions')['mean'], 1) }} instead of
{{ spct(X('S00', 'hold 63 sessions')['mean'], 1) }} for a 63-session hold. That table is kept as `results/tables/exit_study_fixed.csv`.
{{ check(XF('S00', 'hold 63 sessions')['mean'] > 2 * X('S00', 'hold 63 sessions')['mean'] and XF('S00', 'stop 2 x ATR, target 3 x ATR')['mean'] > 2 * X('S00', 'stop 2 x ATR, target 3 x ATR')['mean'], 'fixed entries roughly double the S00 long-exit gains') }}

The full table for each screen is in appendix E.

### 6.3 Scorecards and ranking

Every prompt adds a 0 to 6 point technical scorecard and uses it, with the fundamental score, to rank the final
picks. If the scorecards worked, trades with more points would have done better.

{{ t_score_slopes() }}

In none of the five did a higher score go with a measurably better result: the change per point ranged from
{{ spct(min(SB(k).slope_per_point for k in KEYS)) }} to {{ spct(max(SB(k).slope_per_point for k in KEYS)) }} and every range includes zero. Of the {{ items_count()[2] }} individual items, {{ items_count()[0] }} had a one-sided p
below 0.05 in their favour and {{ items_count()[1] }} against, and only {{ items_range_count()[1] }} (both against) have a 95% range that excludes zero: about
what chance alone produces. Several items are awarded to nearly every pick and cannot rank anything.
{{ check(all(SB(k).slope_lo < 0 < SB(k).slope_hi for k in KEYS) and items_range_count()[0] == 0 and items_range_count()[1] == items_count()[1], 'scorecards: no slope confirmed, only items against exclude zero') }}

Each prompt then ranks the passers with a weighted composite and writes its report on the first-ranked stock. An
approximation of that composite was rebuilt from the inputs that exist in the data (the technical scorecard, five
quality items, EV/EBITDA against its own history, Zacks Rank and estimate revisions, days to the next earnings date,
momentum, and for S04 the size and age of the surprise); the analyst-target component, 10% to 20% of the weight, is
missing. Buying only the first-ranked passer of each session did not measurably beat buying one passer at random
(for S00 and S03 it was ahead on the point estimate, within the noise), and for S01 and S02 the first-ranked stock did
worse than the day's average passer:{{ check(all(TN(k, 'composite', 1).vs_pool_lo < 0 < TN(k, 'composite', 1).vs_pool < TN(k, 'composite', 1).vs_pool_hi for k in ('S00', 'S03')) and all(TN(k, 'composite', 1).vs_pool < 0 for k in ('S01', 'S02', 'S04')), 'first-ranked: S00 and S03 ahead on the point estimate only') }}

{{ t_topn(1) }}

The first three by the same ranking:

{{ t_topn(3) }}

These rows rest on {{ num(min(TN(k, r, n).n_trades for k in KEYS for r in ('composite', 'tech') for n in (1, 3))) }} to {{ num(max(TN(k, r, n).n_trades for k in KEYS for r in ('composite', 'tech') for n in (1, 3))) }} trades each. They say that the rebuilt part of the ranking does not find the best
of the passers; they cannot say what the missing analyst-target component or the model's own judgment would add.
{{ check(all(TN(k, 'composite', 1).vs_pool_lo < 0 for k in KEYS), 'first-ranked passer never confirmed better than the average passer') }}

The closest emulation of the stock a complete prompt writes up is the first-ranked name among the passers that also
clear the rebuilt fundamental gates (a value that cannot be rebuilt counts as a pass). Only sessions with at least
one such name count, so these rows hold {{ num(min(TN(k, 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades for k in KEYS)) }} to {{ num(max(TN(k, 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades for k in KEYS)) }} trades each:

{{ t_topn(1, 'technical + modelled Tier 1 (unknown = pass)') }}

In S02 most of the shortfall comes from the gates themselves: a full passer picked at random trailed any stock by
{{ pp(-TN('S02', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').excess, 1) }} points (section 6.4). In S01 it comes from the ranking: a full passer picked at random was ahead of any
stock, the first-ranked one behind. S04's first-ranked full passer made {{ spct(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean']) }} per trade over {{ num(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades) }} trades, but a
full passer picked at random did at least as well ({{ spct(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean']) }}).{{ check(TN('S02', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').excess < -0.01 and TN('S02', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi < 0 and TN('S01', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').excess > 0 > TN('S01', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess and TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'] >= TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'], 'full-gate first pick: S02 gates, S01 ranking, S04 random as good') }}{{ check(TN('S01', 'composite', 1).vs_pool_hi < 0 and TN('S02', 'composite', 1).vs_pool_hi < 0, 'S01 and S02 first-ranked worse than the average passer') }}

### 6.4 The funnel and the "Soft Pass" fallback

{{ t_funnel() }}

![Share of sessions on which no stock passes the technical module and the fundamental hard gates](results/figures/fig7_empty_screen.png)

The technical modules alone find plenty of candidates (except S04, which depends on the earnings calendar). The
fundamental hard gates then remove {{ pct(min(1 - FU(k, 'unknown = pass')['mean'] / FU(k, 'technical module')['mean'] for k in KEYS), 0) }} to {{ pct(max(1 - FU(k, 'unknown = fail')['mean'] / FU(k, 'technical module')['mean'] for k in KEYS), 0) }} of them ({{ pct(min(1 - FU(k, 'unknown = pass')['mean'] / FU(k, 'technical module')['mean'] for k in KEYS), 0) }} to {{ pct(max(1 - FU(k, 'unknown = pass')['mean'] / FU(k, 'technical module')['mean'] for k in KEYS), 0) }} if a value that cannot be
rebuilt counts as a pass). The analyst-target and broker-rating gates, which could not be rebuilt, would remove more.
Two consequences:

* For S02 and S04 the complete prompt has nothing to show on most days. The prompts say that an empty table is
  information, and in the next sentence tell the model to list the three nearest misses and write the full report,
  with entry, target and stop, on the nearest one (a "Soft Pass"). In practice the model will be writing flagged
  Soft Pass reports most of the time, so the hard gates decide the label, not whether a report with an entry and a
  stop is written.
* Whether the names that do pass everything are better is not consistent:

{{ t_tier1() }}

  The full passers' edge over any stock has a range above zero in S04 and below zero in S02. In S03 and S00 they did
  somewhat better than the technical module alone and in S01 somewhat worse, none of these three confirmed. The rows
  rest on {{ num(min(T1(k, 'unknown = fail').n_trades for k in KEYS)) }} to {{ num(max(T1(k, 'unknown = pass').n_trades for k in KEYS)) }} trades each.{{ check(all(T1('S04', s).ex_lo > 0 and T1('S02', s).ex_hi < 0 for s in ('unknown = pass', 'unknown = fail')) and all(T1(k, s).excess > H(k).excess for k in ('S00', 'S03') for s in ('unknown = pass', 'unknown = fail')) and all(T1('S01', s).excess < H('S01').excess for s in ('unknown = pass', 'unknown = fail')) and all(not (T1(k, s).ex_lo > 0) and not (T1(k, s).ex_hi < 0) for k in ('S00', 'S01', 'S03') for s in ('unknown = pass', 'unknown = fail')), 'full passers: S04 above, S02 below, S00/S03 better and S01 worse unconfirmed') }}

### 6.5 The fundamental rules one at a time

For each trade of the technical module the fundamental rules were evaluated from the financial statements and
estimates known at the time, and the trades that pass a rule were compared with those that fail it (tables per
screen in appendix C).

* Of the {{ overlay_count('T1')[2] }} hard-gate and screen combinations, the passers were ahead with a one-sided p below 0.05 in
  {{ overlay_count('T1')[0] }} and behind in {{ overlay_count('T1')[1] }}; about {{ dec(overlay_count('T1')[2] * 0.05, 0) }} of each would be expected by chance. No hard gate points the same way in all
  five screens.
* The scored (Tier 2) items do slightly better: {{ overlay_count('T2')[0] }} of {{ overlay_count('T2')[2] }} ahead, {{ overlay_count('T2')[1] }} behind. Two of them point the same way in
  every screen: a positive three-year price return ({{ spct(overlay_range('T2 3-yr price return')[0]) }} to {{ spct(overlay_range('T2 3-yr price return')[1]) }}) and an FY1 consensus revised up
  over the last 13 weeks ({{ spct(overlay_range('FY1 consensus revised up')[0]) }} to {{ spct(overlay_range('FY1 consensus revised up')[1]) }}). Both are momentum measures.
* So the fundamental data carries a little information, mostly of the momentum kind, and none of it justifies a hard
  gate that empties the list.
{{ check(overlay_all_positive() == ['T2 3-yr price return > 0', 'T2 FY1 consensus revised up (13 weeks)', 'T2 at least half of the modelled scored items'], 'fundamental rules positive in all five screens') }}

### 6.6 Holding the picks without a bracket

If the bracket is dropped and each pick is simply held, the picture changes for two of the screens.

![Return of the picks minus all stocks bought the same day, by holding period](results/figures/fig6_drift.png)

{{ t_forward() }}

Positions here are one per stock for the whole holding period; at three and six months there are fewer of them than
bracket trades. Returns in this table, like the "Held 126 sessions" column in section 3, are before the 0.10%
round-trip cost; the exit study in section 6.2 and appendix E deducts it, which is why the same {{ num(F('S04', 126).n) }} S04 positions
show {{ spct(X('S04', 'hold 126 sessions')['mean'], 1) }} there and {{ spct(F('S04', 126)['mean'], 1) }} here. Against the index, which bears no cost, the net figures are 0.1 point lower
than shown.{{ check(all(abs(F(k, 126)['mean'] - X(k, 'hold 126 sessions')['mean'] - 0.001) < 1e-4 for k in KEYS), 'forward returns before costs, exit study after') }} The last two columns compare like with like. A few very large winners lift any set of stocks, so
the best 1% of the picks and the other 99% are each set against the same statistic for random stocks bought on the
same days (200 random draws): the average edge over any stock of the best 1%, and of the other 99%.

* **Breakout and earnings-drift picks keep drifting ahead** of the average stock for at least six months. This is
  the well-documented momentum and post-earnings drift, and it shows up here even in liquid large caps. It is not
  carried by a few outliers: random stocks bought on the same days have best 1% just as large, and without them they
  trail the average stock by {{ pp(abs(F('S03', 126).rand_without_top1), 1) }} and {{ pp(abs(F('S04', 126).rand_without_top1), 1) }} points, while the picks without theirs are {{ spct(F('S03', 126).without_top1, 1) }} and
  {{ spct(F('S04', 126).without_top1, 1) }} against it. The like-for-like advantage stays at about {{ pp(F('S03', 126).without_top1 - F('S03', 126).rand_without_top1, 1) }} and {{ pp(F('S04', 126).without_top1 - F('S04', 126).rand_without_top1, 1) }} points.{{ check(all(F(k, 126).rand_wo_hi < 0 < F(k, 126).without_top1 for k in ('S03', 'S04')), 'S03 and S04: other 99% of picks ahead, of random stocks behind') }}
* **The bracket gives most of that up, through its stop as well as its target.** In the exit study (section 6.2),
  held six months the breakout picks were {{ est(X('S03', 'hold 126 sessions').excess, X('S03', 'hold 126 sessions').ex_lo, X('S03', 'hold 126 sessions').ex_hi) }} ahead of random stocks bought the same
  day; with a +12% target and no stop {{ spct(X('S03', 'target +12 % only (no stop)').excess) }}, with a −8% stop and no target {{ spct(X('S03', 'stop -8 % only (no target)').excess) }}, and with the
  prompt's +15% / −10% bracket {{ spct(X('S03', '+15 % / -10 %').excess) }}. For the earnings-drift picks the same four figures are {{ spct(X('S04', 'hold 126 sessions').excess) }},
  {{ spct(X('S04', 'target +12 % only (no stop)').excess) }}, {{ spct(X('S04', 'stop -8 % only (no target)').excess) }} and {{ spct(X('S04', '+12 % / -8 %').excess) }}. Neither exit alone keeps the whole advantage, and the ranges of
  these rows overlap.{{ check(all(X(k, 'hold 126 sessions').excess > max(X(k, 'target +12 % only (no stop)').excess, X(k, 'stop -8 % only (no target)').excess) > min(X(k, 'target +12 % only (no stop)').excess, X(k, 'stop -8 % only (no target)').excess) > X(k, BASE_EXIT[k]).excess for k in ('S03', 'S04')), 'S03 and S04: hold > one-sided exits > bracket') }}
* **Pullback picks were ahead of the average stock after a month** ({{ esti(F('S02', 21).excess_vs_universe, F('S02', 21).ex_lo, F('S02', 21).ex_hi, 1) }}; exploratory). The estimate stays positive and is larger after six months ({{ esti(F('S02', 126).excess_vs_universe, F('S02', 126).ex_lo, F('S02', 126).ex_hi, 1) }}), but the
  ranges widen and include zero, so the data do not say whether a bracket or a longer hold suits this screen better.
* **Oversold picks are slightly ahead at every horizon** ({{ spct(min(F('S00', h).excess_vs_universe for h in (21, 63, 126)), 1) }} to {{ spct(max(F('S00', h).excess_vs_universe for h in (21, 63, 126)), 1) }}), not by a margin the data confirm, **and
  early-recovery picks fall behind** ({{ spct(max(F('S01', h).excess_vs_universe for h in (21, 63, 126)), 1) }} to {{ spct(min(F('S01', h).excess_vs_universe for h in (21, 63, 126)), 1) }}), also not confirmed against any stock.{{ check(all(F('S00', h).ex_lo < 0 < F('S00', h).excess_vs_universe for h in (21, 63, 126)) and all(F('S01', h).excess_vs_universe < 0 < F('S01', h).ex_hi for h in (21, 63, 126)), 'S00 forward: positive, unconfirmed; S01 behind, unconfirmed') }}{{ check(F('S02', 126).excess_vs_universe > F('S02', 21).excess_vs_universe > 0 and F('S02', 63).ex_lo < 0, 'S02 forward: positive at every horizon, larger at six months') }}
* None of the five beat the S&P 500 over the same holding periods by a margin the data can confirm. A market-cap
  weighted index did better than the average stock in these years, and that works against any equal-weighted
  selection.
{{ check(F('S02', 21).ex_lo > 0 and F('S02', 126).ex_lo < 0, 'S02 ahead at one month, not confirmed at six') }}{{ check(all(F(k, 126).ix_lo < 0 for k in KEYS), 'no screen beat the index at six months') }}{{ check(F('S00', 126).ex_lo < 0 and F('S00', 63).ex_lo < 0, 'S00 not ahead at 3 or 6 months') }}

## 7. How robust is this?

**Weighting.** A few busy days can dominate a per-trade average, so the selection edge was recomputed giving each
signal day, each signal month, and each trade with a cap of 100 per month the same weight.

{{ t_weightings() }}

No weighting turns any screen's advantage into a confirmed one. One estimate turns negative: S01's when each signal
month counts once ({{ spct(H('S01').mo_excess) }}).
{{ check(H('S01').mo_excess < 0 and all(H(k).mo_excess > 0 for k in KEYS if k != 'S01') and all(min(H(k).excess, H(k).day_excess, H(k).cap_excess) > 0 for k in KEYS), 'only S01 per-month edge negative') }}

**Concentration.**

{{ t_concentration() }}

**Year by year.** The picks beat the same-day universe in {{ years_beat('S01')[0] }} of {{ years_beat('S01')[1] }} years for S01, {{ years_beat('S02')[0] }} of {{ years_beat('S02')[1] }} for S02,
{{ years_beat('S03')[0] }} of {{ years_beat('S03')[1] }} for S03, {{ years_beat('S04')[0] }} of {{ years_beat('S04')[1] }} for S04 and {{ years_beat('S00')[0] }} of {{ years_beat('S00')[1] }} for S00 (tables in appendix B).

**The last 18 months.** A separate look at the most recent period, which is closest to what you will have seen
live:

{{ t_recent() }}

For S00 and S01 the last 18 months contain two panic episodes (March to April 2025 and March to April 2026). They
behave like about two independent months, so no range is given, and these two rows say little either way.
{{ check(R('S00').eff_months < MIN_EFF_MONTHS and R('S01').eff_months < MIN_EFF_MONTHS, 'S00 and S01 recent: too few months for a range') }}

**Is each prompt better in its own regime than elsewhere?**

{{ t_regime_fit() }}

In absolute terms S01 and S02 did better in their own regimes than outside them and S04 better in earnings season,
none by a confirmed margin. S03 is the exception: its advantage over any stock is in its own regime, and its absolute
results are better outside it taken together (though not in the quiet downtrend, section 4.3).{{ check(RF('S03', 'mean return per trade').elsewhere > RF('S03', 'mean return per trade').own and RF('S03', 'excess over the same-day universe').own > RF('S03', 'excess over the same-day universe').elsewhere and H('S03', 'A', 'R2')['mean'] < H('S03')['mean'], 'S03 regime fit: edge in R4, absolute better elsewhere except R2') }}

**The four new prompts taken together** (their signals resampled jointly):

{{ t_family() }}

**Dividends.** Signals and trades use prices with dividends reinvested. With plain prices the trades change a little.
The edges of S02 to S04 rise by about 0.1 point, probably because their picks pay less dividend than the average
stock, so the price-only run flatters them (S03 reaches p = {{ pval(PT('S03', px=True).ex_p) }}, {{ pval(PT('S03', px=True).ex_p_holm) }} after adjusting for the four
planned tests of the new prompts). The conclusions do not change:

{{ t_price_only() }}
{{ check(all(0 < PT(k, px=True).excess - PT(k).excess < 0.0015 for k in ('S02', 'S03', 'S04')) and all(PT(k, px=True).ex_lo < 0 for k in KEYS) and PT('S03', px=True).ex_p_holm > 0.05, 'price-only: S02-S04 edges up about 0.1 point, nothing confirmed') }}

Special and liquidating distributions are included only where the vendor's dividend table records them. At least one
is missing: a large cash distribution in January 2026 shows up as a loss of {{ pct(-TD('S03').worst, 0) }} in one S03 trade (the worst trade of
all five screens) and in the baseline trades open in that stock on that day. It is one trade of {{ num(TD('S03').n_trades) }}: had it simply
been stopped out at −10%, S03's overall average would be less than 0.01 point higher, the S03 own-regime row of the
last-18-months table above about {{ dec((-TD('S03').worst - 0.10) / R('S03').n_trades * 100, 2) }} point higher, and its signal year ({{ int(TD('S03').worst_year) }}) in appendix B about
{{ dec((-TD('S03').worst - 0.10) / Y('S03', int(TD('S03').worst_year)).n_trades * 100, 2) }} point higher.{{ check(TD('S03').worst < -0.8 and TD('S03').worst == min(TD(k).worst for k in KEYS) and abs((TD('S03').worst + 0.10) / TD('S03').n_trades) < 0.0001 and (-TD('S03').worst - 0.10) / Y('S03', int(TD('S03').worst_year)).n_trades < 0.0006, 'one missing distribution: S03 worst trade, under 0.01 point overall, a few hundredths in its year') }}

**Other checks**, all in appendix A: counting every signal day instead of one position per stock; a five-session
cooling-off after a stop; signals from October 2019 only, the period for which stocks that were later delisted are
fully represented; costs of 0.30% instead of 0.10%; resolving same-day stop-and-target bars in favour of the
target; a baseline of stocks with the same volatility; the other reading of the regime table. None changes a
conclusion about the selection edge. The largest effects: S02's edge falls to {{ spct(S('S02', 'every signal day').excess) }} when every signal day is
counted, and to {{ spct(X2('A', 'uptrend stocks').excess) }} against a baseline of uptrend stocks (section 4.2). Measured against stocks of the same
volatility, S03's edge rises to {{ est(S('S03', 'same volatility').excess, S('S03', 'same volatility').ex_lo, S('S03', 'same volatility').ex_hi) }} (p {{ pval(S('S03', 'same volatility').ex_p) }}), the nearest any check comes to
confirming an advantage, but it is one check among many and its range still includes zero. The control's average
trade turns slightly negative for signals from October 2019 ({{ spct(S('S00', '2019-10')['mean']) }}) and under the other reading of the regime
table ({{ spct(S('S00', 'flat 200-day slope')['mean']) }}).
{{ check(S('S03', 'same volatility').ex_lo < 0 and all(S(k, 'every signal day').ex_lo < 0 and S(k, 'same volatility').ex_lo < 0 and S(k, '2019-10').ex_lo < 0 for k in KEYS) and S('S00', '2019-10')['mean'] < 0 and S('S00', 'flat 200-day slope')['mean'] < 0, 'other checks: no edge confirmed; S00 mean negative from 2019-10 and under the flat-slope reading') }}

**The years before the main window.** The years 2014 to February 2018 give a check outside the main window, though
only for stocks still listed around 2020, which flatters picks and universe alike; S04 cannot be run before 2020.
There the selection edges were {{ spct(S('S00', 'extended window').excess) }} (S00), {{ spct(S('S01', 'extended window').excess) }} (S01), {{ spct(S('S02', 'extended window').excess) }} (S02) and {{ spct(S('S03', 'extended window').excess) }} (S03), none
confirmed: the ranges of S02 and S03 include zero, and S00 and S01 rest on too few independent months for a range
(appendix A). Held six months, the breakout picks were {{ est(F('S03', 126, 'PRIMARY_EXT').excess_vs_universe, F('S03', 126, 'PRIMARY_EXT').ex_lo, F('S03', 126, 'PRIMARY_EXT').ex_hi, 1) }} ahead of any stock there,
against {{ spct(F('S03', 126).excess_vs_universe, 1) }} in the main window, so the drift behind recommendation 5 in section 1 was weaker there and not
confirmed.{{ check(all(S(k, 'extended window').eff_months < MIN_EFF_MONTHS for k in ('S00', 'S01')) and all(S(k, 'extended window').ex_lo < 0 < S(k, 'extended window').ex_hi for k in ('S02', 'S03')) and F('S03', 126, 'PRIMARY_EXT').ex_lo < 0 < F('S03', 126, 'PRIMARY_EXT').excess_vs_universe < F('S03', 126).excess_vs_universe, 'earlier years: nothing confirmed, S03 drift weaker') }}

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
* **Eight years is a short history.** It contains about six separate panic events ({{ episodes_up('S00')[1] }} episodes as counted here)
  and one long calm bull market. A different decade could rank the regimes differently.
* **Execution is idealised.** Every signal is filled at the next open; there is no slippage beyond the 0.10%
  cost, no position sizing and no portfolio limit. When {{ dec(FU('S03', 'technical module')['median'], 0) }} stocks pass on one day, nobody buys them all.
* **Survivorship.** Stocks that were later delisted are fully represented from October 2019. Before that some are
  missing, which may flatter both the universe and the picks. Restricting S00 to S03 to signals from October 2019
  (S04 starts in 2020 anyway) leaves every selection edge between {{ spct(min(S(k, '2019-10').excess for k in ('S00', 'S01', 'S02', 'S03'))) }} and {{ spct(max(S(k, '2019-10').excess for k in ('S00', 'S01', 'S02', 'S03'))) }} and unconfirmed,
  though the control's average trade turns slightly negative ({{ spct(S('S00', '2019-10')['mean']) }}; appendix A).{{ check(all(0 < S(k, '2019-10').excess and S(k, '2019-10').ex_lo < 0 for k in KEYS) and S('S04', '2019-10').n_trades == H('S04').n_trades, 'from 2019-10: edges positive, unconfirmed; S04 unchanged') }}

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
     changed {{ num(PF('ALL', 'regime label changes').value) }} times in {{ num(PF('ALL', 'sessions in the window').value) }} sessions and {{ num(PF('ALL', 'R1 runs of one').value) }} of the {{ num(PF('ALL', 'R1 runs').value) }} panic stretches lasted one or two
     sessions, so the same prompt run on consecutive days can switch itself on and off. A rule such as "a new
     regime counts after three consecutive closes" would fix this; it was not tested here.
   * **[text, exploratory]** The prompts tell the model to run the screen even when it is off-regime and only to
     note the mismatch. For S01 that should become "no trade": in the uptrend regimes its picks lost {{ pp(abs(H('S01', 'A', 'OFF')['mean'])) }}% per trade and
     trailed any stock by {{ pp(abs(H('S01', 'A', 'OFF').excess)) }} points (range {{ pp(abs(H('S01', 'A', 'OFF').ex_hi)) }} to {{ pp(abs(H('S01', 'A', 'OFF').ex_lo)) }}).
   * **[exploratory]** Four of the five screens had their worst or second-worst regime in the calm uptrend (R4).
     The exception is S04, whose picks lost money in the two downtrend regimes instead. Sections 9.5 and 9.6 take
     this up for S04 and S00.
2. **Decide whether the hard gates are gates.** **[measured, text; exploratory for S01 and S04]** With the fundamental hard gates
   that can be rebuilt, nothing passes on {{ pct(FU('S02', 'unknown = pass').share_zero, 0) }} of sessions for S02, {{ pct(FU('S04', 'unknown = pass').share_zero, 0) }} for S04 and {{ pct(min(FU(k, 'unknown = pass').share_zero for k in ('S00', 'S01', 'S03')), 0) }} to {{ pct(max(FU(k, 'unknown = pass').share_zero for k in ('S00', 'S01', 'S03')), 0) }} for the others;
   the gates that could not be rebuilt would raise these shares. The prompts already call an empty table
   information and keep the closest misses as a watchlist, but they then write the full Stage 2 report, with an
   entry, a target and a stop, on the closest match, flagged as a "Soft Pass". The hard gates therefore decide the
   label of the report, not whether a trade is proposed. There are two consistent ways out, and the data points to
   a different one for different prompts (section 6.4):
   * (a) keep the gates, the empty-table rule and the watchlist, but drop the Stage 2 report on the closest match
     (no entry, target or stop). This suits S04, where the stocks that passed every rebuilt gate did better than the
     technical module alone
     ({{ spct(T1('S04', 'unknown = pass').excess) }} against {{ spct(H('S04').excess) }} relative to any stock, on {{ num(T1('S04', 'unknown = pass').n_trades) }} trades);
   * (b) keep as hard gates only the ones meant to exclude distress (free cash flow, leverage) and turn the growth
     and valuation gates into scored items, so that the table is rarely empty. This costs nothing in S01, where the
     stocks that passed everything did no better ({{ esti(T1('S01', 'unknown = pass').excess, T1('S01', 'unknown = pass').ex_lo, T1('S01', 'unknown = pass').ex_hi) }}, against {{ spct(H('S01').excess) }}), though keeping
     the distress gates was not tested as a set. For S02 go further and drop the hard gates: the stocks that passed
     everything did worse ({{ esti(T1('S02', 'unknown = pass').excess, T1('S02', 'unknown = pass').ex_lo, T1('S02', 'unknown = pass').ex_hi) }}, against {{ spct(H('S02').excess) }}), and not even the leverage gate helped:
     its passers did no better than any stock ({{ spct(FO('S02', 'leverage').excess_pass) }}), and the stocks it removed did {{ pp(-FO('S02', 'leverage')['diff']) }} points better (range
     {{ pp(-FO('S02', 'leverage').diff_hi) }} to {{ pp(-FO('S02', 'leverage').diff_lo) }}, which only just clears zero; appendix C). Section 6.5 finds about as many results
     like this as chance gives, so read it as "did not help", not as harm. The S02 results in this report are those of
     the technical module with no fundamental gate.
     S00 and S03 lie in between: their full passers did somewhat better, without a confirmed difference.

   No single hard gate went with better results in all five screens (section 6.5), and only in S04 did the stocks
   that passed every rebuilt gate do measurably better, on few trades; so the gates are better argued for as risk
   control than as a source of return.{{ check(T1('S02', 'unknown = pass').ex_hi < 0 and T1('S01', 'unknown = pass').ex_lo < H('S01').excess < T1('S01', 'unknown = pass').ex_hi, 'S02 full passers measurably worse; S01 no different') }}{{ check(T1('S00', 'unknown = pass').excess > H('S00').excess and T1('S03', 'unknown = pass').excess > H('S03').excess and T1('S00', 'unknown = pass').ex_lo < 0 and T1('S03', 'unknown = pass').ex_lo < 0, 'S00 and S03 full passers better, unconfirmed') }}
3. **Do not let the scorecards or the weighted ranking choose the stock.** **[exploratory]** No scorecard total and
   almost no single item went with better results. The first-ranked passer of the rebuilt weighted ranking was not
   measurably better than a random one, and in S01, S02 and S04 it trailed the day's average passer, clearly so only
   in S02 (section 6.3). Present the passers unranked and buy all of them or a random choice. A ranking rebuilt
   around the two inputs that pointed the same way in every screen (an FY1 consensus revised up, a positive
   three-year price return; section 6.5) would need testing before use. Drop items that nearly every pick receives.{{ check(all(TN(k, 'composite', 1).vs_pool < 0 for k in ('S01', 'S02', 'S04')) and TN('S02', 'composite', 1).vs_pool_hi < -0.002 and -0.002 < TN('S01', 'composite', 1).vs_pool_hi < 0 and TN('S04', 'composite', 1).vs_pool_hi > 0, 'first-ranked behind the average passer in S01, S02, S04; clearly only S02') }}
4. **Say how the stop is executed.** **[text]** The prompts do not say whether −8% is an intraday level or a closing
   one, nor what happens when a stock opens below it. On a closing basis the result was slightly better in all five
   screens ({{ spct(min(P(k, 'closing basis')['diff'] for k in KEYS)) }} to {{ spct(max(P(k, 'closing basis')['diff'] for k in KEYS)) }} per trade), never by a confirmed margin. Either is defensible; it has to be stated.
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
   sessions with nothing left from {{ pct(FU('S02', 'unknown = pass').share_zero, 0) }} to {{ pct(FU('S02', 'unknown = fail').share_zero, 0) }}, and for S04 the number of trades that pass everything from
   {{ num(T1('S04', 'unknown = pass').n_trades) }} to {{ num(T1('S04', 'unknown = fail').n_trades) }}. Financial companies need their own substitutes for the free-cash-flow and EV/EBITDA gates.
8. **Say whether a stock that has just been sold may be picked again.** **[text, measured]** None of the prompts
   does, and a daily run will otherwise re-buy a name days after it was stopped out without saying so. In the
   oversold screen {{ pct(H('S00').reentry5, 0) }} of trades were opened within five sessions of the same stock's previous exit, in the
   breakout screen {{ pct(H('S03').reentry5, 0) }}. Pausing five sessions after a stop removed {{ pct(1 - S('S00', 'after a stop').n_trades / H('S00').n_trades, 0) }} of the oversold screen's trades and
   changed its edge from {{ spct(H('S00').excess) }} to {{ spct(S('S00', 'after a stop').excess) }}, not a measurable difference; the rule matters for clarity more than for return.
9. **Clean up the text the five prompts share.** **[text]** Several shared clauses disagree with each other or
   cannot do anything:
   * three upside numbers: the screening floor on the consensus target (15% in S00 and S01, 12% in S02, 10% in
     S03 and S04), the trade target (+12%, +15% in S03) and the Stage 2 base case (at least +15% in all five).
     S03 and S04 admit stocks whose consensus upside is below their own trade target. One number per prompt is
     enough;
   * the Stage 2 pair "worst case down at most 8% (10% in S03), base case up at least 15%" passes only when the
     downside value is at least 80% of the base value, and how the model writes the downside scenario decides
     that. Tie the downside scenario to stated inputs, or let the stop, not the valuation model, limit the loss;
   * the six-month horizon is nominal: under the bracket fewer than {{ pct(max(H(k).time for k in KEYS) + 0.005, 0) }} of trades reach it. The average
     trade lasts {{ dec(min(H(k).hold for k in KEYS), 0) }} to {{ dec(max(H(k).hold for k in KEYS), 0) }} sessions and the median one {{ dec(min(TD(k).hold_median for k in KEYS), 0) }} to {{ dec(max(TD(k).hold_median for k in KEYS), 0) }}; more than half of the oversold
     trades end within five sessions. Say so, so that the report is not written as a six-month thesis;{{ check(TD('S00').share_hold_le5 > 0.5 and all(abs(TD(k).hold_mean - H(k).hold) < 0.01 for k in KEYS), 'median holds; half of S00 trades within five sessions') }}
   * the exclusion for withdrawn full-year guidance applies in every regime, including the panic regime in which
     many companies withdraw guidance at once; say whether it is meant for company-specific withdrawals;
   * a stock that looks cheap but fails the distress gates is to be excluded "unless exceptional justification",
     which lets a failed hard gate be argued back in;
   * leftover editing notes ("Recommended fix: …", "(Removed …)") in S02 to S04, which a model may read as
     instructions; a liquidity flag (traded value below $10 million) that the universe filter makes impossible; a
     broker-rating substitute that asks for "Strong Buy or better"; and in S02 two valuation options that are the
     same test.{{ check(max(H(k).time for k in KEYS) < 0.05, 'fewer than 5% of trades reach the time limit') }}

### 9.2 S01 Early-Stage Recovery

1. **Prefer panic sessions; leaving out the quiet downtrend is a precaution.** **[exploratory]** Per trade the picks made
   {{ spct(H('S01')['mean']) }} in R1 and {{ spct(H('S01', 'A', 'SECONDARY')['mean']) }} in R2, ahead of any stock in both ({{ pp(H('S01').excess) }} and {{ pp(H('S01', 'A', 'SECONDARY').excess) }} points), neither difference
   confirmed. Per session they made {{ spct(H('S01').day_mean) }} in R1 (range {{ rng(H('S01').day_mean_lo, H('S01').day_mean_hi) }}) and {{ spct(H('S01', 'A', 'SECONDARY').day_mean) }} in R2 (range
   {{ rng(H('S01', 'A', 'SECONDARY').day_mean_lo, H('S01', 'A', 'SECONDARY').day_mean_hi) }});
   counted once per signal month the order reverses ({{ spct(H('S01').mo_mean) }} in R1, {{ spct(H('S01', 'A', 'SECONDARY').mo_mean) }} in R2). No count confirms either
   regime or a difference between them, so leaving out R2 is a precaution, not a measured gain. In the weeks after a
   panic the picks made {{ spct(S('S01', 'split: index still below')['mean']) }} per trade while the index was still below its 200-day average and lost
   {{ pp(abs(S('S01', 'split: index back above')['mean'])) }}% once it was back above, where the prompt's own table already marks the screen off-regime; per
   session the two were about level ({{ spct(S('S01', 'split: index still below').day_mean) }} and {{ spct(S('S01', 'split: index back above').day_mean) }}, both ranges including zero). One passer picked at
   random each session was tried only on panic sessions, where it made {{ spct(TN('S01', 'random', 1)['mean'], 1) }} (section 6.3), more than the per-session
   figure, because it draws from all of the day's passers, including stocks that buying every passer already held
   and did not buy again.{{ check(H('S01').day_mean_lo < 0 and H('S01', 'A', 'SECONDARY').day_mean_lo < 0 and H('S01', 'A', 'SECONDARY').mo_mean > H('S01').mo_mean and TN('S01', 'random', 1)['mean'] > H('S01').day_mean and abs(S('S01', 'every signal day').day_mean - TN('S01', 'random', 1)['mean']) < 0.003 and S('S01', 'split: index still below').day_mean < 0 and S('S01', 'split: index back above').day_mean < 0, 'S01 per session and per month: no confirmed order; random pick near the every-signal-day count') }}{{ check(H('S01')['mean'] > H('S01', 'A', 'SECONDARY')['mean'] > 0 and min(H('S01').excess, H('S01', 'A', 'SECONDARY').excess) > 0 and max(H('S01').ex_lo, H('S01', 'A', 'SECONDARY').ex_lo) < 0 and H('S01').n_trades < H('S01', 'A', 'SECONDARY').n_trades, 'S01: R1 and R2 both positive, unconfirmed; R2 has more trades') }}
2. **Buy at the next open; make the limit order optional and say what happens when it does not fill.**
   **[measured]** The limit would have filled on {{ pct(P('S01', 'day-limit').share_taken, 0) }} of the trades, and the ones it missed were the stronger half
   ({{ spct(P('S01', 'day-limit').a_mean_not_taken) }} against {{ spct(P('S01', 'day-limit').a_mean_taken) }} when both are bought at the open). **[text]** The entry rule gives no order validity and no
   rule for a stock that never comes back.
3. **Say how the pullback low and the capitulation low are found, and take weight off "higher low".**
   **[text, exploratory]** The scorecard's 2-point item is defined only as the most recent pullback low lying above
   the capitulation low, and under the reading used here (a swing low above the 30-session low) it made no difference ({{ esti(SI('S01', 'higher_low')['diff'], SI('S01', 'higher_low').diff_lo, SI('S01', 'higher_low').diff_hi) }}). "20-day
   average rising" went with worse results ({{ esti(SI('S01', 'ma20_rising')['diff'], SI('S01', 'ma20_rising').diff_lo, SI('S01', 'ma20_rising').diff_hi) }}) and should not earn a point.
4. **Keep the chase guard; the other two exclusions can go.** **[exploratory]** The trades the chase guard removes
   did worse than the ones kept ({{ spct(EX('S01', 'chase').removed_excess) }} against {{ spct(EX('S01', 'chase').kept_excess) }} relative to any stock; the difference is not
   confirmed). The relapse guard made no difference, and the stock-days that only the carry-over rule removes gave
   {{ num(EX('S01', 'carryover').removed_trades) }} trades in eight years, too few to judge.
5. **Treat it as a bracket trade, not a holding.** **[exploratory]** On the bracket's own {{ num(H('S01').n_trades) }} entries the edge over
   any stock was {{ spct(H('S01').excess) }} per trade; the same entries held six months (a stock bought again counted again) ended
   {{ pp(abs(F('S01', 126, basis='bracket').excess_vs_universe), 1) }} points behind any stock (range {{ rng(F('S01', 126, basis='bracket').ex_lo, F('S01', 126, basis='bracket').ex_hi, 1, pts) }}) and {{ pp(abs(F('S01', 126, basis='bracket').excess_vs_index), 1) }} points behind the index (with one
   position per stock, section 6.6: {{ pp(abs(F('S01', 126).excess_vs_universe), 1) }} and {{ pp(abs(F('S01', 126).excess_vs_index), 1) }} points). The bracket trades also trailed the index
   over their own holding days, by {{ pp(abs(H('S01').vs_mkt), 1) }} points per trade.{{ check(H('S01').excess > 0 > F('S01', 126, basis='bracket').excess_vs_universe and H('S01').vs_mkt < 0 and F('S01', 126, basis='bracket').excess_vs_index < 0 and EX('S01', 'chase').diff_lo < 0, 'S01: bracket edge positive, held behind; both behind the index; chase unconfirmed') }}

### 9.3 S02 Pullback in an Uptrend

1. **Trade it simply: next open, +12% / −8%, nothing else.** **[exploratory]** This is the version whose average
   trade had a range above zero, with the same amount in every trade (per session it reaches zero; section 4.2). Any
   stock bought on the same days had one too, so expect the regime's result, not more.
2. **Remove the moving-average exit.** **[exploratory]** It ended {{ pct(H('S02', 'Bx').invalid, 0) }} of trades early and lowered the average by
   {{ pp(abs(P('S02', '200-day')['diff'])) }} points (range {{ pp(abs(P('S02', '200-day').diff_hi)) }} to {{ pp(abs(P('S02', '200-day').diff_lo)) }}). **[text]** The prompt puts the stop below the 100-day average (or a prior
   breakout level) and also exits on a close below that level or below the 200-day average. For a stock 3% to 10%
   below its 50-day average that level is usually close by, or already above the price, so this exit, not the
   +12% / −8% bracket, decides most trades.{{ check(H('S02', 'Bx').invalid > 0.5, 'S02: the moving-average exit ends most trades') }}
3. **Do not wait for the turn signal.** **[exploratory]** Trades on turn-signal days did no better
   ({{ esti(P('S02', 'turn-signal')['diff'], P('S02', 'turn-signal').diff_lo, P('S02', 'turn-signal').diff_hi) }}) and waiting discards {{ pct(1 - H('S02', 'Be').n_signals / H('S02').n_signals, 0) }} of the signals.
4. **Define "the pullback", then narrow or drop the distribution guard.** **[text, measured]** As read here it
   flags {{ pct(EX('S02', 'distribution').share_of_gate_passers, 0) }} of the candidates, and the trades it removes did about as well as the ones kept. A definition that
   can be computed, and tested in section 4.2: the sessions since the highest high of the last 50.
5. **Keep the trend-break and depth guards.** **[exploratory]** Both removed weaker trades
   ({{ spct(EX('S02', 'trend_break').removed_excess) }} and {{ spct(EX('S02', 'depth').removed_excess) }} relative to any stock).
6. **Drop the fundamental hard gates for this prompt.** **[measured]** They empty the screen on about two sessions in
   three, and the {{ num(T1('S02', 'unknown = fail').n_trades) }} to {{ num(T1('S02', 'unknown = pass').n_trades) }} trades that passed everything did worse than the rest, not better; not
   even the leverage gate helped (section 9.1, item 2).
7. **Expect more from the nervous uptrend than from the calm one.** **[exploratory]** {{ spct(H('S02', 'A', 'R3')['mean']) }} per trade in R3 against
   {{ spct(H('S02', 'A', 'R4')['mean']) }} in R4, the same split as for any stock, though for any stock most of that gap came before 2023.{{ check(RD('R3', 'R4').a_early - RD('R3', 'R4').b_early > 2 * (RD('R3', 'R4').a_late - RD('R3', 'R4').b_late), 'R3-R4 gap mostly before 2023') }}
8. **Fix two definitions.** **[text]** Write the relative-strength test as the stock's close over its close six
   months earlier, divided by the same ratio for the index (the reading used here); read as a ratio of the two
   returns, as the wording allows, it gives the opposite answer whenever the index fell over six months, which was
   so on {{ pct(PF('S02', 'own regime').value, 0) }} of this prompt's sessions. And set the stop at 8% below entry instead of below the 100-day
   average, which the price was already below on {{ pct(PF('S02', 'closing below their 100-day').value, 0) }} of the signal days.

### 9.4 S03 Momentum Breakout

1. **Do not rely on it as a bracket trade in the calm uptrend.** **[measured]** That is what the prompt prescribes,
   and over eight years it broke even: negative in every year from 2018 to 2022, positive from 2023 on. No bracket
   that was tried changed this (section 6.2).
2. **If you keep it, test a version that lets winners run.** **[exploratory]** Held for six months the picks beat
   the average stock by {{ pp(F('S03', 126).excess_vs_universe, 1) }} points (range {{ pp(F('S03', 126).ex_lo, 1) }} to {{ pp(F('S03', 126).ex_hi, 1) }}). In absolute terms they made {{ spct(X('S03', 'hold 126 sessions')['mean'], 1) }} per six-month
   position (range {{ rng(X('S03', 'hold 126 sessions').mean_lo, X('S03', 'hold 126 sessions').mean_hi, 1) }}) and trailed the S&P 500 over the same months by {{ pp(-F('S03', 126).excess_vs_index, 1) }} points (range
   {{ rng(F('S03', 126).ix_lo, F('S03', 126).ix_hi, 1, pts) }}): the average stock they beat did poorly on these calm-uptrend days. In the years 2014 to
   February 2018 (survivors only) the held advantage was {{ est(F('S03', 126, 'PRIMARY_EXT').excess_vs_universe, F('S03', 126, 'PRIMARY_EXT').ex_lo, F('S03', 126, 'PRIMARY_EXT').ex_hi, 1) }}, not confirmed (section 7).{{ check(X('S03', 'hold 126 sessions').mean_lo < 0 and F('S03', 126).excess_vs_index < 0 < F('S03', 126).ix_hi, 'S03 held: absolute range includes zero, behind the index unconfirmed') }} That advantage is broad, not a few outliers (section 6.6),
   and the +15% / −10% bracket gives most of it up through its stop as well as its target: in the exit study, which
   sets each rule against random stocks under the same rule, the picks' advantage shrinks from {{ spct(X('S03', 'hold 126 sessions').excess) }} held to
   {{ spct(X('S03', '+15 % / -10 %').excess) }} per trade with the bracket. The price of holding is drawdown: {{ pct(X('S03', 'hold 126 sessions').mae_worse_than_20pct, 0) }} of those positions were down 20% or more at some
   point. This needs a forward test at small size before it is trusted.
3. **Prefer plain new 52-week highs; drop the base breakouts below the 52-week high.** **[exploratory]** The small
   advantage sat in new highs made within days of the previous one ({{ spct(K3('at most 5 sessions old').excess) }}; continuation highs as a whole
   {{ spct(K3('previous high less than 8 weeks old').excess) }}); base breakouts below the 52-week high showed
   {{ spct(K3('below the 52-week high').excess) }}.
4. **Define the base, the breakout day and the retest.** **[text]** The prompt equates the pivot with the base
   high, but it does not say how a base is delimited, what the pivot is for a plain new 52-week high, or which of
   several breakouts inside the ten-session window counts. The "late-stage base" exclusion cannot be applied until a
   base count and the start of the trend are defined. The screen admits stocks up to 10% above the pivot, while the
   entry rule buys only within 5% of it or on a low-volume retest that it does not define: define the retest, or
   write the Stage 2 report only on names that can be bought on the day.{{ check(X('S03', '+15 % / -10 %').excess < X('S03', 'hold 126 sessions').excess / 2, 'S03: the bracket gives up most of the held advantage') }}
5. **Reconsider the two exclusions.** **[exploratory]** Stocks with RSI above 80 and stocks more than 10% above the
   pivot did no worse than the ones kept ({{ spct(EX('S03', 'rsi_gt80').removed_excess) }} and {{ spct(EX('S03', 'extended').removed_excess) }} against {{ spct(EX('S03', 'extended').kept_excess) }}).
6. **Do not rank by the FY1 revision until it has been tested.** **[exploratory]** It was the one scorecard item
   with a hint of value ({{ esti(SI('S03', 'est_revision')['diff'], SI('S03', 'est_revision').diff_lo, SI('S03', 'est_revision').diff_hi) }}), which is not enough to rank on; until a forward test
   supports it, buy every passer or a random choice (section 9.1, item 3).{{ check(SI('S03', 'est_revision').diff_lo < 0 < SI('S03', 'est_revision')['diff'], 'S03 FY1 revision item: range includes zero') }}

### 9.5 S04 Earnings-Surprise Drift

1. **Remove the gap-floor exit.** **[exploratory]** It ended {{ pct(H('S04', 'Bx').invalid, 0) }} of trades and lowered the average by {{ pp(abs(P('S04', 'gap floor')['diff'])) }}
   points (range {{ pp(abs(P('S04', 'gap floor').diff_hi)) }} to {{ pp(abs(P('S04', 'gap floor').diff_lo)) }}).
2. **Turn the estimate-revision gate into a scored item.** **[measured]** Without it the screen finds {{ num(G4('no revision test)').n_trades) }}
   trades instead of {{ num(H('S04').n_trades) }} with the same average ({{ spct(G4('no revision test)')['mean']) }} against {{ spct(H('S04')['mean']) }}), and the entry no longer waits for the next
   consensus snapshot.
3. **Consider leaving out the downtrend regimes.** **[exploratory]** The picks made
   {{ spct(H('S04', 'A', 'R3')['mean']) }} and {{ spct(H('S04', 'A', 'R4')['mean']) }} per trade in R3 and R4 and lost {{ pp(abs(H('S04', 'A', 'R1')['mean'])) }}% and {{ pp(abs(H('S04', 'A', 'R2')['mean'])) }}% in R1 and R2. The downtrend
   sample is small ({{ num(H('S04', 'A', 'R1').n_trades + H('S04', 'A', 'R2').n_trades) }} trades, most of them in 2022): the panic-session range includes zero, and the
   quiet-downtrend result rests on too few independent months for a range. So this is a precaution, not a measured
   gain.
4. **Reconsider the "exhausted reaction" exclusion.** **[exploratory]** The trades it removes did no worse
   ({{ spct(EX('S04', 'exhausted').removed_excess) }} against {{ spct(EX('S04', 'exhausted').kept_excess) }}).
5. **Test a longer holding period, or no target.** **[exploratory]** The picks' advantage over random stocks grew
   with the time held: {{ pp(X('S04', 'hold 21 sessions').excess, 1) }} points after 21 sessions, {{ pp(X('S04', 'hold 63 sessions').excess, 1) }} after 63 and {{ pp(X('S04', 'hold 126 sessions').excess, 1) }} after 126 (range {{ pp(X('S04', 'hold 126 sessions').ex_lo, 1) }} to {{ pp(X('S04', 'hold 126 sessions').ex_hi, 1) }}; {{ pp(F('S04', 126).excess_vs_universe, 1) }} against the whole universe, section 6.6).
   A +12% target sells the stocks that drift furthest. With the −8% stop and no target the average trade was
   {{ spct(X('S04', 'stop -8 % only (no target)')['mean'], 1) }} (range {{ spct(X('S04', 'stop -8 % only (no target)').mean_lo, 1) }} to {{ spct(X('S04', 'stop -8 % only (no target)').mean_hi, 1) }}); its advantage over random stocks under the same rule ({{ pp(X('S04', 'stop -8 % only (no target)').excess, 1) }} points)
   is not confirmed.
6. **Keep the fundamental gates here, and accept "no trade".** **[exploratory]** This is the one screen where the
   stocks that passed every rebuilt gate beat any stock bought the same day with a range above zero
   ({{ num(T1('S04', 'unknown = fail').n_trades) }} to {{ num(T1('S04', 'unknown = pass').n_trades) }} trades, so a thin result). It argues for dropping the Stage 2 report on a Soft Pass in this
   prompt, not for loosening the gates.
7. **Re-test the EV/EBITDA cap with post-report EBITDA before keeping or dropping it.** **[exploratory]** As tested
   here, with the previous quarter's EBITDA for {{ pct(PF('S04', 'not yet usable on the signal day').value, 0) }} of the signals, stocks above the 75th percentile of their
   own five-year range did better: the trades that passed the cap trailed those that failed it by {{ pp(abs(FO('S04', 'P75')['diff'])) }} points
   (range {{ pp(abs(FO('S04', 'P75').diff_hi)) }} to {{ pp(abs(FO('S04', 'P75').diff_lo)) }}). The prompt's cap uses the post-report figure, which the statement data here does not
   supply in time.
8. **Do not reward the size of the surprise.** **[exploratory]** Beats of more than 50% did worse than beats of 5%
   to 10% ({{ spct(K4('> 50%').excess) }} against {{ spct(K4('5%..10%').excess) }} relative to any stock).
9. **Define the event.** **[text]** Say what "guidance raised" means (which guidance, against what, by how much),
   that the "report day" on which the gap, the volume and the day count are measured is the first session after
   the release (only the stop rule glosses it as the gap day), and whether a stock with zero or negative
   earnings passes the three-year growth gate ({{ pct(PF('S04', 'undefined').value, 0) }} of the technical passers).

### 9.6 The oversold prompt

You did not ask for changes to this one. Three observations from the control run, in case they are useful:

1. **Give it the regime step.** **[exploratory]** It has none. In the calm uptrend its picks lost {{ pp(abs(H('S00', 'A', 'R4')['mean'])) }}% per
   trade; in the other regimes they made money on average. Its own note that calm markets may leave few or no
   large caps below RSI 30 does not hold at the technical gate: in the calm uptrend a median of
   {{ dec(FU('S00', 'technical module', 'R4')['median'], 0) }} stocks passed it each session; only after the rebuilt fundamental gates did the median fall to {{ dec(FU('S00', 'unknown = pass', 'R4')['median'], 0) }}.{{ check(FU('S00', 'technical module', 'R4')['median'] >= 10 and FU('S00', 'unknown = pass', 'R4')['median'] <= 3, 'S00 R4 funnel: tens at the gate, few after Tier 1') }}
2. **The fixed −8% stop is tight for a deeply oversold stock in a panic.** **[exploratory]** In the 2020 episode
   only {{ pct(EP('S00', '2020')['target'], 0) }} of trades reached the target. A bracket scaled to each stock's own volatility (stop at twice the 14-day
   average true range, kept between 4% and 30%, target at one and a half times the stop) averaged {{ spct(X('S00', 'stop 2 x ATR, target 3 x ATR')['mean'], 1) }} per trade in this sample against {{ spct(X('S00', '+12 % / -8 %')['mean'], 1) }}
   for the fixed bracket. Most of that difference is shared by random stocks under the same rule ({{ spct(X('S00', 'stop 2 x ATR, target 3 x ATR').control_mean, 1) }}); the
   picks' own advantage under it is {{ pp(X('S00', 'stop 2 x ATR, target 3 x ATR').excess, 1) }} points (range {{ pp(X('S00', 'stop 2 x ATR, target 3 x ATR').ex_lo, 1) }} to {{ pp(X('S00', 'stop 2 x ATR, target 3 x ATR').ex_hi, 1) }}). It is one of twelve exit rules tried on
   each screen and it is in-sample: worth a forward test, not yet a rule.
3. **Two of its rules do no visible work on average.** **[exploratory]** On the days it applies, the exclusion of
   stocks more than 25% below their 50-day average removes trades that did no worse (and on the panic days when the
   index itself is more than 10%
   below its 50-day average, the stocks let back in only by that exception did somewhat worse than the other picks,
   {{ spct(X0('kept only because of the switch').excess) }} against {{ spct(X0('other picks on the same panic days').excess) }} relative to any stock, without a confirmed difference), and waiting for stabilisation before entry made no difference
   to the average trade ({{ esti(X0('waiting minus')['mean'], X0('waiting minus').mean_lo, X0('waiting minus').mean_hi) }}); after the wait the picks were no longer ahead of other
   stocks bought on the later entry day (section 5).

### 9.7 Where this leaves the four prompts

| Prompt | Use it now? | In what form |
| :-- | :-- | :-- |
| S01 Early-Stage Recovery | Only at small size, as a second way to buy the regime the oversold prompt buys, preferably on panic sessions (in the quiet downtrend it made {{ spct(H('S01', 'A', 'SECONDARY')['mean']) }} per trade but {{ spct(H('S01', 'A', 'SECONDARY').day_mean) }} per session; leaving it out is a precaution); its average trade ({{ esti(H('S01')['mean'], H('S01').mean_lo, H('S01').mean_hi) }}) cannot be told from zero | Next open, +12% / −8%; no trades off-regime; growth and valuation gates as scored items; buy every passer or a random choice among them, not the first-ranked |
| S02 Pullback in an Uptrend | Yes, with the most support of the four; expect little in calm uptrends (R4) | Next open, +12% / −8%; the technical module without the fundamental hard gates, as tested; without the moving-average exit and the turn-signal wait; buy every passer or a random choice among them, not the first-ranked |
| S03 Momentum Breakout | Not yet, neither as written nor in the simple form | Needs a redesign of the exit and a forward test at small size |
| S04 Earnings-Surprise Drift | Only at small size, as a forward test, preferably in uptrend regimes; its average trade ({{ esti(H('S04')['mean'], H('S04').mean_lo, H('S04').mean_hi) }}) cannot be told from zero, nor can that of any stock bought in the same weeks, and the gated form recommended here did better, but on only {{ num(T1('S04', 'unknown = fail').n_trades) }} to {{ num(T1('S04', 'unknown = pass').n_trades) }} trades | Next open, +12% / −8% or wider; without the gap-floor exit; keep the fundamental gates and accept "no trade"; buy every passer or a random choice among them, not the first-ranked |

{{ check(H('S01').mean_lo < 0 and H('S04').mean_lo < 0 and H('S04').base_lo < 0 and H('S02').mean_lo > 0 and all(T1('S04', s)['mean'] > H('S04')['mean'] for s in ('unknown = pass', 'unknown = fail')), '9.7: S01 and S04 averages include zero, S02 above; gated S04 better') }}"Use" here means "expect results in line with the regime, as with the oversold prompt", not "expect to beat the
market or an index fund". Of the technical modules, only S02's average trade has a range above zero, and only with
the same amount in every trade; S01's and S04's do not. S04's gated form had one too ({{ esti(T1('S04', 'unknown = pass')['mean'], T1('S04', 'unknown = pass').mean_lo, T1('S04', 'unknown = pass').mean_hi) }}), on only
{{ num(T1('S04', 'unknown = pass').n_trades) }} trades. In this sample the bracket trades of every technical module made less than holding the S&P 500
over the same days, by {{ pp(-max(H(k).vs_mkt for k in KEYS), 1) }} to {{ pp(-min(H(k).vs_mkt for k in KEYS), 1) }} points per trade. S04's gated form is the exception: {{ pp(T1('S04', 'unknown = pass').vs_mkt, 1) }} points ahead
(range {{ rng(T1('S04', 'unknown = pass').vs_mkt_lo, T1('S04', 'unknown = pass').vs_mkt_hi, 1, pts) }}), or {{ pp(T1('S04', 'unknown = fail').vs_mkt, 1) }} (range {{ rng(T1('S04', 'unknown = fail').vs_mkt_lo, T1('S04', 'unknown = fail').vs_mkt_hi, 1, pts) }}) if a gate that cannot be evaluated counts as
failed, on {{ num(T1('S04', 'unknown = pass').n_trades) }} and {{ num(T1('S04', 'unknown = fail').n_trades) }} trades; exploratory.{{ check(all(H(k).vs_mkt < 0 for k in KEYS), 'every screen behind the S&P 500 per bracket trade') }}{{ check(T1('S04', 'unknown = pass').mean_lo > 0 and T1('S04', 'unknown = pass').vs_mkt_lo < 0 < T1('S04', 'unknown = pass').vs_mkt, 'gated S04: mean range above zero, ahead of the index unconfirmed') }}

The S01 form in the table was not tested as a whole: its results are those of the technical module with no
fundamental gate, and keeping the distress gates (free cash flow, leverage) as hard gates, as section 9.1 suggests
for risk control, was not tested as a set. The S02 form is the one tested, with no fundamental gate; in S02 not even
the leverage gate helped (section 9.1, item 2).

These answers describe buying every stock that passes. The prompts write their report on the first-ranked stock. As
far as their ranking could be rebuilt (without the analyst targets), that stock trailed the day's average passer in
S01, S02 and S04, by {{ pp(-TN('S01', 'composite', 1).vs_pool) }}, {{ pp(-TN('S02', 'composite', 1).vs_pool) }} and {{ pp(-TN('S04', 'composite', 1).vs_pool) }} points; only S02's range is clearly below zero (exploratory,
section 6.3). With S04's fundamental gates kept, the first-ranked full passer still beat any stock
({{ esti(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').excess, TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_lo, TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').ex_hi) }}) but trailed the average full passer
({{ esti(TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').vs_pool, TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').vs_pool_lo, TN('S04', 'composite', 1, 'technical + modelled Tier 1 (unknown = pass)').vs_pool_hi) }}). A passer drawn at random kept the passers' edge over any
stock, but with one stock a session every session counts once, so its average trade is lower than the per-trade
averages of section 1: about {{ spct(TN('S02', 'random', 1)['mean'], 1) }} in S02 (against {{ spct(H('S02')['mean']) }}) and {{ spct(TN('S01', 'random', 1)['mean'], 1) }} in S01 on panic sessions. In S04, with the
fundamental gates kept as recommended, a random full passer made {{ spct(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'], 1) }} per trade, but on only about
{{ num(round(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades)) }} trades: {{ pct(1 - FU('S04', 'unknown = pass').share_zero, 0) }} of season sessions had a full passer, and on most of them it was a stock
already held, so a new trade came on only {{ pct(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').n_days / FU('S04', 'unknown = pass').sessions, 0) }} of season sessions ({{ spct(TN('S04', 'random', 1)['mean'], 1) }} among the technical
passers without the gates). Expect about these figures from one pick a session (for S04, the gated one), but not as
a confirmed gain: per session
S02 made {{ est(H('S02').day_mean, H('S02').day_mean_lo, H('S02').day_mean_hi) }}, clearly positive only in the nervous uptrend
({{ esti(H('S02', 'A', 'R3').day_mean, H('S02', 'A', 'R3').day_mean_lo, H('S02', 'A', 'R3').day_mean_hi) }}; calm uptrend {{ esti(H('S02', 'A', 'R4').day_mean, H('S02', 'A', 'R4').day_mean_lo, H('S02', 'A', 'R4').day_mean_hi) }}, about what any stock
made there).{{ check(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').n_days < TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').pool_days / 2 and abs(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').pool_days - (1 - FU('S04', 'unknown = pass').share_zero) * FU('S04', 'unknown = pass').sessions) < 1 and abs(H('S02', 'A', 'R4').day_mean - H('S02', 'A', 'R4').day_base) < 0.003, 'gated S04: new trade on under half the sessions with a passer; S02 R4 per session near any stock') }}
{{ check(TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)')['mean'] > 2 * TN('S04', 'random', 1)['mean'] and TN('S04', 'random', 1, 'technical + modelled Tier 1 (unknown = pass)').n_trades < 110 and H('S02').day_mean_lo < 0 < H('S02', 'A', 'R3').day_mean_lo and H('S02', 'A', 'R4').day_mean_lo < 0, '9.7: gated S04 random pick, S02 per session') }}{{ check(all(TN(k, 'random', 1)['mean'] < H(k)['mean'] and TN(k, 'random', 1).excess > 0 for k in ('S01', 'S02', 'S04')) and all(0.009 < TN(k, 'random', 1)['mean'] < 0.012 for k in ('S02', 'S04')), 'random passer: positive edge, lower mean, about +1% in S02 and S04') }}

Expect losing stretches. S02's picks lost {{ pp(-Y('S02', 2022)['mean'], 1) }}% per trade in 2022 ({{ num(Y('S02', 2022).n_trades) }} trades, {{ pct(Y('S02', 2022).target, 0) }} reaching the target) and
{{ pp(-Y('S02', 2023)['mean'], 1) }}% in 2023. S04's lost {{ pp(-Y('S04', 2022)['mean'], 1) }}% in 2022 and {{ pp(-Y('S04', 2026)['mean'], 1) }}% in its 2026 signals. S01's lost {{ pp(-EP('S01', '2022-01')['mean'], 1) }}% and {{ pp(-EP('S01', '2022-04')['mean'], 1) }}% per
trade in the first two panic episodes of 2022 (appendix B). No portfolio drawdown was computed, because the test
buys every passer without position sizing.{{ check(all(Y(k, y)['mean'] < 0 for k, y in (('S02', 2022), ('S02', 2023), ('S04', 2022), ('S04', 2026))) and EP('S01', '2022-01')['mean'] < 0 and EP('S01', '2022-04')['mean'] < 0, 'losing stretches are losses') }}
{{ check(H('S01', 'A', 'OFF').ex_hi < 0, 'S01 off-regime edge below zero') }}{{ check(all(H(k, 'A', 'R4')['mean'] <= sorted(H(k, 'A', g)['mean'] for g in ('R1', 'R2', 'R3', 'R4'))[1] for k in ('S00', 'S01', 'S02', 'S03')), 'R4 worst or second worst for S00 to S03') }}{{ check(H('S04', 'A', 'R1')['mean'] < 0 and H('S04', 'A', 'R2')['mean'] < 0, 'S04 lost in R1 and R2') }}{{ check(P('S01', 'day-limit').a_mean_not_taken > P('S01', 'day-limit').a_mean_taken, 'S01 limit misses the stronger half') }}{{ check(EX('S01', 'chase').removed_excess < EX('S01', 'chase').kept_excess, 'S01 chase guard removes weaker trades') }}{{ check(F('S01', 126).ix_hi < 0, 'S01 held trails index') }}{{ check(H('S02').mean_lo > 0, 'S02 mean reliably above zero') }}{{ check(EX('S02', 'trend_break').removed_excess < 0 and EX('S02', 'depth').removed_excess < 0, 'S02 guards remove weaker trades') }}{{ check(T1('S02', 'unknown = pass').ex_hi < 0 and T1('S02', 'unknown = fail').ex_hi < 0, 'S02 tier-1 passers worse') }}{{ check(all(Y('S03', y)['mean'] < 0 for y in (2018, 2019, 2020, 2021, 2022)) and all(Y('S03', y)['mean'] > 0 for y in (2023, 2024, 2025, 2026)), 'S03 by year') }}{{ check(F('S03', 126).ex_lo > 0, 'S03 held beats any stock') }}{{ check(EX('S03', 'rsi_gt80').removed_excess >= EX('S03', 'rsi_gt80').kept_excess and EX('S03', 'extended').removed_excess >= EX('S03', 'extended').kept_excess, 'S03 exclusions remove trades that did no worse') }}{{ check(abs(G4('no revision test)')['mean'] - H('S04')['mean']) < 0.001, 'S04 without revision gate: same mean') }}{{ check(EX('S04', 'exhausted').removed_excess >= EX('S04', 'exhausted').kept_excess, 'S04 exhausted exclusion') }}{{ check(T1('S04', 'unknown = pass').ex_lo > 0 and T1('S04', 'unknown = fail').ex_lo > 0, 'S04 tier-1 passers better') }}{{ check(all(H('S00', 'A', g)['mean'] > 0 for g in ('R1', 'R2', 'R3')) and H('S00', 'A', 'R4')['mean'] < 0, 'S00 by regime') }}{{ check(X('S00', 'stop 2 x ATR, target 3 x ATR').ex_lo > 0 and X('S00', 'stop 2 x ATR, target 3 x ATR').control_mean > 0.6 * X('S00', 'stop 2 x ATR, target 3 x ATR')['mean'], 'S00 ATR bracket: ahead of random stocks, most of the gain shared') }}{{ check(X('S04', 'hold 21 sessions').excess < X('S04', 'hold 63 sessions').excess < X('S04', 'hold 126 sessions').excess and X('S04', 'hold 126 sessions').ex_lo > 0 and X('S04', 'stop -8 % only (no target)').ex_lo < 0, 'S04 advantage grows with time held; stop-only unconfirmed') }}

## Appendix A. Sensitivity checks by screen

### S00 Deep-Oversold (control)

{{ t_sens('S00') }}

### S01 Early-Stage Recovery

{{ t_sens('S01') }}

{{ t_s01_entry() }}

### S02 Pullback in an Uptrend

{{ t_sens('S02') }}

{{ t_s02_baselines() }}

### S03 Momentum Breakout

{{ t_sens('S03') }}

{{ t_variants('S03') }}

### S04 Earnings-Surprise Drift

{{ t_sens('S04') }}

{{ t_variants('S04') }}

The second row of the last table treats the revision visible nine sessions after the reaction day as known on the
reaction day. It uses up to nine sessions of information that was not available and is an upper bound, not a
tradable rule.

## Appendix B. Year by year

### S00 Deep-Oversold (control)

{{ t_years('S00') }}

{{ t_s00_entry() }}

{{ t_s00_switch() }}

### S01 Early-Stage Recovery

{{ t_years('S01') }}

{{ t_episodes('S01') }}

### S02 Pullback in an Uptrend

{{ t_years('S02') }}

### S03 Momentum Breakout

{{ t_years('S03') }}

### S04 Earnings-Surprise Drift

{{ t_years('S04') }}

## Appendix C. Fundamental rules, trade by trade

Each table compares the trades of the technical module (own regime) that pass a fundamental rule with those that
fail it. "As modelled" matters: see `METHODOLOGY.md`, section 7, for how each rule was rebuilt.

### S00 Deep-Oversold (control)

{{ t_overlay('S00') }}

### S01 Early-Stage Recovery

{{ t_overlay('S01') }}

### S02 Pullback in an Uptrend

{{ t_overlay('S02') }}

### S03 Momentum Breakout

{{ t_overlay('S03') }}

### S04 Earnings-Surprise Drift

{{ t_overlay('S04') }}

## Appendix D. Results by scorecard total

### S00 Deep-Oversold (control)

{{ t_score_buckets('S00') }}

{{ t_score_items('S00') }}

{{ t_exclusions('S00') }}

### S01 Early-Stage Recovery

{{ t_score_buckets('S01') }}

### S02 Pullback in an Uptrend

{{ t_score_buckets('S02') }}

### S03 Momentum Breakout

{{ t_score_buckets('S03') }}

### S04 Earnings-Surprise Drift

{{ t_score_buckets('S04') }}

## Appendix E. Exit rules by screen

Every exit rule is run with one position per stock, so the number of trades differs from rule to rule. "Random
same-day stocks" are five stocks drawn from the universe for each trade and bought at the same open with the same
exit rule. "Of similar volatility" restricts the draw to the fifth of the universe in which the pick's 60-session
volatility falls that day. A volatility-scaled bracket uses each stock's own average true range, for picks and for
random stocks.

### S00 Deep-Oversold (control)

{{ t_exits('S00') }}

### S01 Early-Stage Recovery

{{ t_exits('S01') }}

### S02 Pullback in an Uptrend

{{ t_exits('S02') }}

### S03 Momentum Breakout

{{ t_exits('S03') }}

### S04 Earnings-Surprise Drift

{{ t_exits('S04') }}
