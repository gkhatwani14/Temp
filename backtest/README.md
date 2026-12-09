# Back-test of the stock-screening prompts

A mechanical back-test of five rule-based stock-screening prompts: the deep-oversold screen (S00, the
control) and the four newer ones, early-stage recovery (S01), pullback in an uptrend (S02), momentum
breakout (S03) and earnings-surprise drift (S04).

* **[REPORT.md](REPORT.md)**: what was found, screen by screen, with the recommended rule changes.
* **[METHODOLOGY.md](METHODOLOGY.md)**: data, conventions, every reading that goes beyond the prompt text,
  and the limits of the test.
* `results/tables/`: every number of the report as CSV. `results/tables_price_only/`: the same analysis on
  prices without reinvested dividends. `results/figures/`: the charts.

## Layout

| Path | Content |
| :-- | :-- |
| `screenbt/data/` | security master and adjusted price panel from two reconciled sources |
| `screenbt/fundamentals.py` | point-in-time statements, consensus estimates, ranks, earnings events |
| `screenbt/universe.py`, `market.py` | investable universe and the regime table |
| `screenbt/scenarios/` | the technical or event module of each prompt (one file each; the header lists the rules) |
| `screenbt/sim.py` | bracket-order simulation, limit entries, invalidation exits |
| `screenbt/run.py` | builds one event table per screen, with baselines |
| `screenbt/analysis.py`, `exits.py`, `stats.py` | result tables and the block bootstrap |
| `screenbt/calibration.py` | how often the bootstrap ranges exclude a true zero (`calibration.csv`) |
| `screenbt/prompt_facts.py` | the counts quoted in the report's lists of problems in the prompt text (`prompt_facts.csv`) |
| `screenbt/figures.py`, `report.py` | charts, and the report built from `report/template.md` |
| `tests/` | unit tests of indicators, simulator, look-ahead, scenario rules, statistics, the exit study, the prompt counts and the report's formats and checks |
| `scripts/` | downloads and `run_all.sh` |

## Reproducing

```bash
python -m venv .venv && . .venv/bin/activate && pip install -e "backtest[test]"
```

```bash
pytest backtest/tests
```

```bash
bash backtest/scripts/run_all.sh /path/to/an/empty/data/folder
```

The downloads need about 6 GB of disk and the files derived from them (price panel, fundamentals cache, two
sets of event tables) about 9 GB more, so allow about 15 GB in the data folder; the run needs about 12 GB of
memory. Run the script in the shell where the virtual environment above is active (or set
`PYTHON=/path/to/.venv/bin/python`): Python is started with `-I`, so `screenbt` is found only through the
editable install. The run rewrites `results/` and `REPORT.md` in place. The data sources are public and are
updated by their maintainers, so a rebuild at a later date extends the window and can change numbers
slightly.

## Reading the results

The test covers the part of each prompt that is a rule. It does not reproduce what a language model does
with the prompt, and it has no data for analyst targets, broker recommendations, news or guidance. None of
this is investment advice.
