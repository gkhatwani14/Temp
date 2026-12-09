"""Figures of the validation report.

    python -m screenbt.figures RES_DIR OUT_DIR

Every figure is drawn from the CSV tables written by `screenbt.analysis` (the tables are the "table view"
of each chart). One visual system throughout: one blue for what a screen picked, a lighter step of the
same blue for the comparison group, hairline grey grid, text in ink colours only.
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt                                    # noqa: E402
import numpy as np                                                 # noqa: E402
import pandas as pd                                                # noqa: E402
from matplotlib.lines import Line2D                                # noqa: E402
from matplotlib.patches import PathPatch                           # noqa: E402
from matplotlib.path import Path as MPath                          # noqa: E402
from matplotlib.ticker import MultipleLocator                      # noqa: E402

# ---- palette (reference palette of the charting guide; light surface) ---------------------------------
SURFACE, INK, INK2, GRID, AXIS = "#ffffff", "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, BLUE_LIGHT = "#257de0", "#84b9f3"                             # picks / comparison group (one hue, two steps)
REGIME_RAMP = {"R1": "#0e3d7e", "R2": "#1b64be", "R3": "#338ced", "R4": "#84b9f3"}   # ordinal: stress high -> low
DPI = 200
PX = 72.0 / 100.0                                                    # one layout pixel in points (figures are sized at 100 px / inch)

NAMES = {"S00": "S00 Deep-Oversold (control)", "S01": "S01 Early-Stage Recovery", "S02": "S02 Pullback in an Uptrend",
         "S03": "S03 Momentum Breakout", "S04": "S04 Earnings-Surprise Drift"}
REGIME_OF = {"S00": "panic (R1)", "S01": "panic (R1)", "S02": "uptrend (R3, R4)", "S03": "calm uptrend (R4)",
             "S04": "earnings season, any regime"}
ONE_POSITION = "one position per stock"
REGIME_TEXT = {"R1": "R1  below 200-day MA, VIX > 25", "R2": "R2  below 200-day MA, VIX ≤ 25",
               "R3": "R3  above, VIX ≥ 18 or flat trend", "R4": "R4  above, VIX < 18, trend rising/falling"}


def setup() -> None:
    plt.rcParams.update({
        "font.family": ["Inter", "DejaVu Sans"], "font.size": 10, "text.color": INK,
        "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.linewidth": 0.8, "axes.facecolor": SURFACE,
        "xtick.color": INK2, "ytick.color": INK2, "xtick.labelsize": 9, "ytick.labelsize": 9.5,
        "xtick.major.size": 0, "ytick.major.size": 0, "xtick.major.pad": 6, "ytick.major.pad": 8,
        "grid.color": GRID, "grid.linewidth": 0.8, "grid.linestyle": "-",
        "figure.facecolor": SURFACE, "savefig.facecolor": SURFACE, "figure.dpi": 100, "savefig.dpi": DPI,
        "legend.frameon": False, "legend.fontsize": 9.5, "axes.titlesize": 10.5, "axes.titleweight": "regular",
        "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.unicode_minus": False,
    })


def frame(ax, value_axis: str = "x") -> None:
    """Recessive frame: no box, hairline grid on the value axis only."""
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(False)
    ax.grid(True, axis=value_axis)


def titles(fig, title: str, subtitle: str, left: float = 0.012, top: float = 0.972, gap: float = 0.052) -> None:
    fig.text(left, top, title, fontsize=13, fontweight="semibold", color=INK, ha="left", va="top")
    fig.text(left, top - gap, subtitle, fontsize=9.5, color=INK2, ha="left", va="top", linespacing=1.35)


def note(fig, text: str, left: float = 0.012, bottom: float = 0.014) -> None:
    fig.text(left, bottom, text, fontsize=8.2, color=INK2, ha="left", va="bottom", linespacing=1.35)


def dot(ax, x, y, color, size: float = 9.0, z: int = 4):
    """Marker of `size` px with a 2 px ring in the surface colour."""
    ax.plot([x], [y], marker="o", ms=(size + 4) * PX, mfc=color, mec=SURFACE, mew=2 * PX, ls="none", zorder=z, clip_on=False)


def hbar(ax, y: float, x0: float, x1: float, thick_px: float, color: str, radius_px: float = 4.0, z: int = 3) -> None:
    """Horizontal bar from the baseline x0 to x1: square at the baseline, rounded at the data end."""
    inv = ax.transData.inverted()
    (ax0, ay0), (ax1, ay1) = inv.transform([(0, 0), (1, 1)])
    ux, uy = abs(ax1 - ax0), abs(ay1 - ay0)                          # data units per pixel
    h = thick_px * uy / 2.0
    r_x = min(radius_px * ux, abs(x1 - x0))
    r_y = min(radius_px * uy, h)
    sgn = 1.0 if x1 >= x0 else -1.0
    xe = x1 - sgn * r_x
    verts = [(x0, y - h), (xe, y - h), (x1, y - h), (x1, y - h + r_y), (x1, y + h - r_y), (x1, y + h), (xe, y + h),
             (x0, y + h), (x0, y - h)]
    codes = [MPath.MOVETO, MPath.LINETO, MPath.CURVE3, MPath.CURVE3, MPath.LINETO, MPath.CURVE3, MPath.CURVE3,
             MPath.LINETO, MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), facecolor=color, edgecolor="none", zorder=z))


def vbar(ax, x: float, y0: float, y1: float, thick_px: float, color: str, radius_px: float = 4.0, z: int = 3) -> None:
    inv = ax.transData.inverted()
    (ax0, ay0), (ax1, ay1) = inv.transform([(0, 0), (1, 1)])
    ux, uy = abs(ax1 - ax0), abs(ay1 - ay0)
    w = thick_px * ux / 2.0
    r_y = min(radius_px * uy, abs(y1 - y0))
    r_x = min(radius_px * ux, w)
    sgn = 1.0 if y1 >= y0 else -1.0
    ye = y1 - sgn * r_y
    verts = [(x - w, y0), (x - w, ye), (x - w, y1), (x - w + r_x, y1), (x + w - r_x, y1), (x + w, y1), (x + w, ye),
             (x + w, y0), (x - w, y0)]
    codes = [MPath.MOVETO, MPath.LINETO, MPath.CURVE3, MPath.CURVE3, MPath.LINETO, MPath.CURVE3, MPath.CURVE3,
             MPath.LINETO, MPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MPath(verts, codes), facecolor=color, edgecolor="none", zorder=z))


def row_labels(ax, ys, primary, secondary=None, pad_px: float = 12.0) -> None:
    """Row names left of the plot: the name in ink, an optional second line in the secondary ink."""
    ax.set_yticks(list(ys))
    ax.set_yticklabels([])
    for i, y in enumerate(ys):
        sec = secondary[i] if secondary is not None else None
        ax.annotate(primary[i], (0, y), xycoords=("axes fraction", "data"), xytext=(-pad_px * PX, 7.5 * PX if sec else 0),
                    textcoords="offset points", ha="right", va="center", fontsize=9.5, color=INK, annotation_clip=False)
        if sec:
            ax.annotate(sec, (0, y), xycoords=("axes fraction", "data"), xytext=(-pad_px * PX, -8.0 * PX), textcoords="offset points",
                        ha="right", va="center", fontsize=8.6, color=INK2, annotation_clip=False)


def legend_row(fig, handles, x: float, y: float) -> None:
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(x, y), ncol=len(handles), handletextpad=0.35, columnspacing=1.8,
               borderaxespad=0.0, labelcolor=INK2, handlelength=1.0)


def h_dot(label: str, color: str) -> Line2D:
    return Line2D([0], [0], marker="o", ls="none", ms=9 * PX + 2, mfc=color, mec=SURFACE, mew=0, label=label)


def side_label(ax, text: str, x: float, y: float, other: float, avoid: float | None = None, est_px: float = 40.0) -> None:
    """Value label beside a dot, on the side away from `other`; flips when it would sit on the line at `avoid`."""
    right = x >= other
    if avoid is not None and not right:
        px = ax.transData.transform((x, y))[0]
        pa = ax.transData.transform((avoid, y))[0]
        if px - 12 - est_px <= pa + 3 <= px:
            right, x = True, max(x, other)
    elif avoid is not None and right:
        px = ax.transData.transform((x, y))[0]
        pa = ax.transData.transform((avoid, y))[0]
        if px <= pa - 3 <= px + 12 + est_px:
            right, x = False, min(x, other)
    ax.annotate(text, (x, y), xytext=(9 if right else -9, 0), textcoords="offset points", ha="left" if right else "right",
                va="center", fontsize=9.5, color=INK)


def minus(s: str) -> str:
    return s.replace("-", "\u2212")


def pct(v: float, d: int = 1, sign: bool = False) -> str:
    return f"{v * 100:+.{d}f} %" if sign else f"{v * 100:.{d}f} %"


def save(fig, out: Path, name: str) -> Path:
    f = out / f"{name}.png"
    fig.savefig(f)
    plt.close(fig)
    return f


# ---- figure 1: hit rate of the picks against everything bought the same day ---------------------------
def fig_hit_rates(h: pd.DataFrame, out: Path) -> Path:
    rows = [h[(h.scenario == k) & (h.arm == "A") & (h.group == "PRIMARY")].iloc[0] for k in NAMES]
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    fig.subplots_adjust(left=0.335, right=0.955, top=0.70, bottom=0.205)
    ys = np.arange(len(rows))[::-1]
    lo = min(min(r["target"], r["base_target"], r["breakeven"]) for r in rows)
    hi = max(max(r["target"], r["base_target"], r["breakeven"]) for r in rows)
    ax.set_xlim(np.floor(lo * 20 - 0.2) / 20, np.ceil(hi * 20 + 0.2) / 20)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    frame(ax, "x")
    for y, r in zip(ys, rows):
        be = float(r["breakeven"])
        ax.plot([be, be], [y - 0.36, y + 0.36], color=INK, lw=1.0, zorder=2)
        ax.plot([r["base_target"], r["target"]], [y, y], color=AXIS, lw=2 * PX * 1.4, zorder=2, solid_capstyle="round")
        dot(ax, r["base_target"], y, BLUE_LIGHT)
        dot(ax, r["target"], y, BLUE)
        side_label(ax, pct(r["target"]), r["target"], y, r["base_target"], avoid=be, est_px=46)
    row_labels(ax, ys, [NAMES[k] for k in NAMES], [f"{REGIME_OF[k]} · {int(r['n_trades']):,} trades" for k, r in zip(NAMES, rows)])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f} %")
    ax.set_xlabel("Share of trades that reached the profit target before the stop", labelpad=8)
    above = sum(1 for r in rows if r["target"] > r["base_target"])
    head = ("Every screen's picks hit the target a little more often than any stock bought the same day" if above == len(rows)
            else f"The picks of {above} of {len(rows)} screens hit the target more often than any stock bought the same day")
    titles(fig, head,
           "Each screen in the market regime it is assigned to, bought at the next open with the prompt's bracket\n"
           "(+12 % / −8 %; S03 +15 % / −10 %), signals from March 2018 (S04: February 2020) to May 2026.", gap=0.06)
    legend_row(fig, [h_dot("the screen's picks", BLUE), h_dot("all liquid large-caps bought at the same open", BLUE_LIGHT),
                     Line2D([0], [0], color=INK, lw=1.0, marker="|", ms=9, mew=1.0, ls="none", label="target rate at which these trades break even")],
               0.012, 0.795)
    note(fig, "Technical / event module of each prompt only. Rates are not comparable between rows: each regime has its own base rate. Table: headline.csv")
    return save(fig, out, "fig1_hit_rates")


# ---- figure 2: do the picks make money per trade? --------------------------------------------------------
def fig_mean_per_trade(h: pd.DataFrame, out: Path) -> Path:
    rows = [h[(h.scenario == k) & (h.arm == "A") & (h.group == "PRIMARY")].iloc[0] for k in NAMES]
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    fig.subplots_adjust(left=0.335, right=0.955, top=0.70, bottom=0.2)
    ys = np.arange(len(rows))[::-1]
    lo = min(min(r["mean_lo"], r["base"]) for r in rows)
    hi = max(max(r["mean_hi"], r["base"]) for r in rows)
    ax.set_xlim(np.floor(lo * 100 - 0.5) / 100, np.ceil(hi * 100 + 0.5) / 100)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    frame(ax, "x")
    ax.axvline(0, color=AXIS, lw=1.0, zorder=1)
    for y, r in zip(ys, rows):
        ax.plot([r["mean_lo"], r["mean_hi"]], [y, y], color=BLUE, lw=2 * PX * 1.4, zorder=3, solid_capstyle="round")
        ax.plot([r["base"], r["base"]], [y - 0.22, y + 0.22], color=INK, lw=1.0, zorder=4)
        dot(ax, r["mean"], y, BLUE)
        ax.annotate(minus(f"{r['mean'] * 100:+.2f} %"), (r["mean"], y), xytext=(0, 11), textcoords="offset points", ha="center",
                    va="bottom", fontsize=9.5, color=INK)
    row_labels(ax, ys, [NAMES[k] for k in NAMES], [f"{REGIME_OF[k]} · {int(r['n_trades']):,} trades" for k, r in zip(NAMES, rows)])
    ax.xaxis.set_major_formatter(lambda v, _: minus(f"{v * 100:+.0f} %") if abs(v) > 1e-9 else "0")
    ax.set_xlabel("Mean return per trade after costs", labelpad=8)
    sure = [k for k, r in zip(NAMES, rows) if r["mean_lo"] > 0]
    short = {"S00": "oversold", "S01": "early-recovery", "S02": "pullback", "S03": "breakout", "S04": "earnings-drift"}
    if len(sure) == 0:
        head = "No screen's average trade has a 95 % range above zero"
    elif len(sure) == 1:
        head = f"Only the {short[sure[0]]} screen's average trade has a 95 % range above zero"
    elif len(sure) == len(rows):
        head = "Every screen's average trade has a 95 % range above zero"
    else:
        head = f"The average trade has a 95 % range above zero for {len(sure)} of {len(rows)} screens: " + ", ".join(short[k] for k in sure)
    titles(fig, head,
           "Dot = mean of the screen's trades; line = its 95 % range from resampling six-month blocks of signal months;\n"
           "tick = mean of all liquid large-caps bought at the same open with the same bracket.", gap=0.06)
    legend_row(fig, [h_dot("the screen's picks, with 95 % range", BLUE),
                     Line2D([0], [0], color=INK, lw=1.0, marker="|", ms=9, mew=1.0, ls="none", label="any stock bought the same day")],
               0.012, 0.795)
    note(fig, "Same trades as figure 1. A range that crosses zero means the data cannot tell a gain from a loss. Table: headline.csv")
    return save(fig, out, "fig2_mean_per_trade")


# ---- figure 3: selection edge with its uncertainty -----------------------------------------------------
def fig_edge(h: pd.DataFrame, out: Path) -> Path:
    rows = [h[(h.scenario == k) & (h.arm == "A") & (h.group == "PRIMARY")].iloc[0] for k in NAMES]
    fig, ax = plt.subplots(figsize=(8.6, 4.1))
    fig.subplots_adjust(left=0.335, right=0.955, top=0.76, bottom=0.215)
    ys = np.arange(len(rows))[::-1]
    lo, hi = min(r["ex_lo"] for r in rows), max(r["ex_hi"] for r in rows)
    ax.set_xlim(np.floor(lo * 200 - 0.3) / 200, np.ceil(hi * 200 + 0.5) / 200)
    ax.set_ylim(-0.6, len(rows) - 0.4)
    frame(ax, "x")
    ax.axvline(0, color=AXIS, lw=1.0, zorder=1)
    for y, r in zip(ys, rows):
        ax.plot([r["ex_lo"], r["ex_hi"]], [y, y], color=BLUE, lw=2 * PX * 1.4, zorder=3, solid_capstyle="round")
        dot(ax, r["excess"], y, BLUE)
        ax.annotate(minus(f"{r['excess'] * 100:+.2f} %"), (r["excess"], y), xytext=(0, 10), textcoords="offset points", ha="center",
                    va="bottom", fontsize=9.5, color=INK)
    row_labels(ax, ys, [NAMES[k] for k in NAMES], [REGIME_OF[k] for k in NAMES])
    ax.xaxis.set_major_formatter(lambda v, _: minus(f"{v * 100:+.1f} %") if abs(v) > 1e-9 else "0")
    ax.set_xlabel("Mean return per trade minus the mean of all liquid large-caps bought at the same open", labelpad=8)
    lo_all = min(r["ex_lo"] for r in rows)
    head = ("Stock selection adds a fraction of a percent per trade, and zero is inside every range" if lo_all < 0
            else "Stock selection adds a fraction of a percent per trade")
    titles(fig, head,
           "Dot = estimate; line = 95 % range from resampling whole six-month blocks of signal months. Same trades as figures 1 and 2.",
           gap=0.062)
    note(fig, "A range that crosses zero means the data cannot tell the edge from no edge at all. Table: headline.csv")
    return save(fig, out, "fig3_selection_edge")


# ---- figure 4: what the regime alone does ----------------------------------------------------------------
def fig_regime_baseline(b: pd.DataFrame, out: Path, d: pd.DataFrame | None = None) -> Path:
    """`d` (regime_differences.csv), when given, says which gaps between two regimes have a 95 % range that excludes zero."""
    w = b[b["window"].str.startswith("2018")].set_index("group")
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    fig.subplots_adjust(left=0.335, right=0.955, top=0.735, bottom=0.215)
    regs = list(REGIME_TEXT)
    ys = np.arange(len(regs))[::-1]
    ref = float(w.loc["ALL", "target_12_8"])
    vals = [float(w.loc[g, "target_12_8"]) for g in regs]
    ax.set_xlim(np.floor(min(vals) * 50 - 1.5) / 50, np.ceil(max(vals) * 50 + 1.5) / 50)
    ax.set_ylim(-0.6, len(regs) - 0.4)
    frame(ax, "x")
    ax.axvline(ref, color=INK, lw=1.0, zorder=1)
    for y, v in zip(ys, vals):
        ax.plot([ref, v], [y, y], color=AXIS, lw=2 * PX * 1.4, zorder=2, solid_capstyle="round")
        dot(ax, v, y, BLUE_LIGHT)
        side_label(ax, pct(v), v, y, ref)
    ax.annotate(f"all sessions {ref * 100:.1f} %", (ref, len(regs) - 0.45), xytext=(5, 0), textcoords="offset points", ha="left", va="top",
                fontsize=8.8, color=INK2)
    row_labels(ax, ys, [REGIME_TEXT[g] for g in regs], [f"{int(w.loc[g, 'sessions']):,} sessions" for g in regs])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f} %")
    ax.set_xlabel("Share of all liquid large-caps that reached +12 % before −8 %", labelpad=8)
    spread = (max(vals) - min(vals)) * 100
    head = f"Any stock's hit rate differed by up to {spread:.0f} points between regimes"
    if d is not None:
        t = d[d["window"].str.startswith("2018") & d["measure"].str.startswith("target rate, +12")]
        sure = [f"{r.a} vs {r.b}" for r in t.itertuples() if r.diff_lo > 0 or r.diff_hi < 0]
        head += ("; no gap is confirmed" if not sure else f"; only {sure[0]} is confirmed" if len(sure) == 1
                 else f"; {len(sure)} gaps are confirmed")
    titles(fig, head,
           "Every stock of the universe bought at every open with the +12 % / −8 % bracket, March 2018 to May 2026, by the\n"
           "regime of the day before the purchase.", gap=0.062)
    note(fig, "Regimes as in the prompts' Step 0 table (S&P 500 proxy vs its 200-day average, VIX). Tables: baseline_by_regime.csv, "
              "regime_differences.csv")
    return save(fig, out, "fig4_regime_baseline")


# ---- figure 5: the control screen, episode by episode ------------------------------------------------------
def fig_s00_episodes(e: pd.DataFrame, out: Path) -> Path:
    d = e[(e.scenario == "S00") & (e.n_trades > 0)].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.6, 6.5))
    fig.subplots_adjust(left=0.335, right=0.955, top=0.75, bottom=0.135)
    ys = np.arange(len(d))[::-1]
    lo = min(d["target"].min(), d["base_target"].min())
    hi = max(d["target"].max(), d["base_target"].max())
    ax.set_xlim(np.floor(lo * 10 - 0.6) / 10, np.ceil(hi * 10 + 0.6) / 10)
    ax.set_ylim(-0.6, len(d) - 0.4)
    frame(ax, "x")
    names, subs = [], []
    for y, (_, r) in zip(ys, d.iterrows()):
        ax.plot([r["base_target"], r["target"]], [y, y], color=AXIS, lw=2 * PX * 1.4, zorder=2, solid_capstyle="round")
        dot(ax, r["base_target"], y, BLUE_LIGHT)
        dot(ax, r["target"], y, BLUE)
        side_label(ax, pct(r["target"], 0), r["target"], y, r["base_target"], est_px=34)
        s, t = pd.Timestamp(r["start"]), pd.Timestamp(r["end"])
        if (s.year, s.month) == (t.year, t.month):
            span = s.strftime("%b %Y")
        elif s.year == t.year:
            span = f"{s.strftime('%b')}–{t.strftime('%b %Y')}"
        else:
            span = f"{s.strftime('%b %Y')}–{t.strftime('%b %Y')}"
        n = int(r["regime_sessions"])
        names.append(span)
        subs.append(f"{n} panic session{'s' if n != 1 else ''} · {int(r['n_trades']):,} trades")
    row_labels(ax, ys, names, subs)
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f} %")
    ax.set_xlabel("Share of trades that reached +12 % before −8 %", labelpad=8)
    up = int((d["mean"] > 0).sum())
    gap_pts = float((d["target"] - d["base_target"]).abs().median() * 100)
    spread = float((d["target"].max() - d["target"].min()) * 100)
    titles(fig, "How the oversold picks do depends far more on the panic episode than on the selection",
           f"S00 picks in each panic episode since 2018 (panic sessions closer than 20 sessions apart form one episode). The picks\n"
           f"made money on average in {up} of {len(d)} episodes; between episodes their hit rate ranges over {spread:.0f} points, while the\n"
           f"median gap to any stock bought the same day is {gap_pts:.0f} points.", gap=0.045)
    legend_row(fig, [h_dot("S00 picks", BLUE), h_dot("all liquid large-caps bought at the same open", BLUE_LIGHT)], 0.012, 0.822)
    note(fig, "Table: by_episode.csv")
    return save(fig, out, "fig5_s00_episodes")


# ---- figure 6: how the picks drift when simply held ---------------------------------------------------------
def fig_drift(f: pd.DataFrame, out: Path) -> Path:
    f = f[(f.group == "PRIMARY") & f.basis.str.startswith(ONE_POSITION)] if "basis" in f else f[f.group == "PRIMARY"]
    col, lo, hi = "excess_vs_universe", "ex_lo", "ex_hi"
    fig, axes = plt.subplots(1, 5, figsize=(11.2, 3.9), sharey=True)
    fig.subplots_adjust(left=0.065, right=0.985, top=0.655, bottom=0.215, wspace=0.14)
    ymin = np.floor(min(-0.04, float(f[lo].min()) - 0.004) * 50) / 50
    ymax = np.ceil(max(0.04, float(f[hi].max()) + 0.006) * 50) / 50
    clear = []
    for ax, k in zip(axes, NAMES):
        d = f[f.scenario == k].sort_values("sessions_ahead")
        x = np.arange(len(d))
        frame(ax, "y")
        ax.axhline(0, color=AXIS, lw=1.0, zorder=1)
        ax.fill_between(x, d[lo], d[hi], color=BLUE, alpha=0.10, lw=0, zorder=2)
        ax.plot(x, d[col], color=BLUE, lw=2 * PX * 1.4, zorder=3, solid_capstyle="round", solid_joinstyle="round")
        for xi, v in zip(x, d[col]):
            dot(ax, xi, v, BLUE, size=7)
        last = float(d[col].iloc[-1])
        if float(d[lo].iloc[-1]) > 0:
            clear.append(k)
        ax.annotate(minus(f"{last * 100:+.1f} %"), (x[-1], last), xytext=(0, 9 if last >= 0 else -9), textcoords="offset points",
                    ha="center", va="bottom" if last >= 0 else "top", fontsize=9.5, color=INK)
        ax.set_xticks(x)
        ax.set_xticklabels(["1 wk", "1 mo", "3 mo", "6 mo"])
        ax.set_xlim(-0.35, len(d) - 0.65 + 0.3)
        ax.set_ylim(ymin, ymax)
        ax.yaxis.set_major_locator(MultipleLocator(0.02))
        ax.set_title(f"{NAMES[k].split(' ', 1)[0]}  {NAMES[k].split(' ', 1)[1]}\n{REGIME_OF[k]}", fontsize=9.6, color=INK, pad=9,
                     linespacing=1.3)
    axes[0].yaxis.set_major_formatter(lambda v, _: minus(f"{v * 100:+.0f} %") if abs(v) > 1e-9 else "0")
    short = {"S00": "oversold", "S01": "early-recovery", "S02": "pullback", "S03": "breakout", "S04": "earnings-drift"}
    if clear:
        head = "Held six months without a bracket, only the " + " and ".join(short[k] for k in clear) + \
               (" picks" if len(clear) > 1 else " picks") + " end clearly ahead of the average stock"
    else:
        head = "Held six months without a bracket, no screen's picks end clearly ahead of the average stock"
    titles(fig, head,
           "Return of the picks minus the return of all liquid large-caps bought the same day, by time held. No target, no stop;\n"
           "a stock is not bought again while it is held. Line = estimate; band = 95 % range. Each screen in its own regime.",
           top=0.965, gap=0.066)
    note(fig, "Table: forward_returns.csv (basis: one position per stock)")
    return save(fig, out, "fig6_drift")


# ---- figure 7: how often the screen is empty -------------------------------------------------------------------
def fig_empty(fu: pd.DataFrame, out: Path) -> Path:
    d = fu[(fu.group == "PRIMARY") & (fu.set == "+ modelled Tier 1 (unknown = pass)")].set_index("scenario")
    tech = fu[(fu.group == "PRIMARY") & (fu.set == "technical module")].set_index("scenario")
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    fig.subplots_adjust(left=0.335, right=0.955, top=0.755, bottom=0.2)
    ys = np.arange(len(NAMES))[::-1]
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-0.6, len(NAMES) - 0.4)
    frame(ax, "x")
    fig.canvas.draw()
    for y, k in zip(ys, NAMES):
        v = float(d.loc[k, "share_zero"])
        hbar(ax, y, 0.0, v, 20, BLUE)
        ax.annotate(pct(v, 0), (v, y), xytext=(7, 0), textcoords="offset points", ha="left", va="center", fontsize=9.5, color=INK)
    ax.axvline(0, color=AXIS, lw=1.0, zorder=5)
    row_labels(ax, ys, [NAMES[k] for k in NAMES],
               [f"median {d.loc[k, 'median']:.0f} of {tech.loc[k, 'median']:.0f} technical passers survive" for k in NAMES])
    ax.xaxis.set_major_formatter(lambda v, _: f"{v * 100:.0f} %")
    ax.set_xlabel("Share of sessions in the screen's own regime on which no stock passes", labelpad=8)
    titles(fig, "On many days nothing passes the hard gates, so the prompt falls back to a stock that failed one",
           "Technical module plus the fundamental hard gates that can be rebuilt from history (free cash flow, Altman Z, leverage,\n"
           "EPS growth, PEG, EV/EBITDA vs own history). Analyst-target and broker-rating gates would remove more.", gap=0.058)
    note(fig, "Unknown fundamentals counted as a pass (the generous reading). Table: funnel.csv")
    return save(fig, out, "fig7_empty_screen")


# ---- figure 8: regime calendar ---------------------------------------------------------------------------------------
def fig_regime_calendar(c: pd.DataFrame, out: Path) -> Path:
    d = c[c.year >= 2018].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    fig.subplots_adjust(left=0.085, right=0.975, top=0.74, bottom=0.085)
    ys = np.arange(len(d))[::-1]
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-0.6, len(d) - 0.4)
    frame(ax, "x")
    ax.grid(False)
    fig.canvas.draw()
    inv = ax.transData.inverted()
    gap = abs(inv.transform((2, 0))[0] - inv.transform((0, 0))[0])            # 2 px surface gap
    hpx = abs(inv.transform((0, 22))[1] - inv.transform((0, 0))[1]) / 2
    on_dark = {"R1": True, "R2": True, "R3": False, "R4": False}             # label ink with >= 4.5:1 contrast on each step
    for y, (_, r) in zip(ys, d.iterrows()):
        left = 0.0
        for g in REGIME_RAMP:
            w = float(r[g]) / float(r["sessions"])
            if w <= 0:
                continue
            ax.add_patch(plt.Rectangle((left + gap / 2, y - hpx), max(w - gap, 0), 2 * hpx, facecolor=REGIME_RAMP[g], edgecolor="none", zorder=3))
            if w > 0.06:
                ax.text(left + w / 2, y, f"{int(r[g])}", ha="center", va="center", fontsize=8.6,
                        color="#ffffff" if on_dark[g] else "#0b0b0b", zorder=4)
            left += w
    ax.set_yticks(ys)
    ax.set_yticklabels([f"{int(y)}{'*' if int(y) == int(d.year.max()) else ''}" for y in d.year])
    for lab in ax.get_yticklabels():
        lab.set_color(INK)
    ax.set_xticks([])
    handles = [plt.Rectangle((0, 0), 1, 1, facecolor=REGIME_RAMP[g], edgecolor="none", label=REGIME_TEXT[g]) for g in REGIME_RAMP]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.085, 0.845), ncol=2, handlelength=1.0, handleheight=1.0,
               columnspacing=2.0, borderaxespad=0.0, labelcolor=INK2, handletextpad=0.5)
    tot = {g: int(d[g].sum()) for g in REGIME_RAMP}
    share_up = (tot["R3"] + tot["R4"]) / float(sum(tot.values()))
    titles(fig, f"Panic sessions are rare and bunched in 2020 and 2022; {share_up * 100:.0f} % of sessions are uptrend regimes",
           "Number of trading sessions per year in each regime of the prompts' Step 0 table. Segments too narrow for a label are left blank.",
           gap=0.05)
    note(fig, f"* {int(d.year.max())}: sessions up to the last one that can host a complete trade. Table: regime_calendar.csv")
    return save(fig, out, "fig8_regime_calendar")


def main(res_dir: Path, out_dir: Path) -> list[Path]:
    setup()
    res, out = Path(res_dir), Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    h = pd.read_csv(res / "headline.csv")
    made = [fig_hit_rates(h, out), fig_mean_per_trade(h, out), fig_edge(h, out),
            fig_regime_baseline(pd.read_csv(res / "baseline_by_regime.csv"), out, pd.read_csv(res / "regime_differences.csv")),
            fig_s00_episodes(pd.read_csv(res / "by_episode.csv"), out), fig_drift(pd.read_csv(res / "forward_returns.csv"), out),
            fig_empty(pd.read_csv(res / "funnel.csv"), out), fig_regime_calendar(pd.read_csv(res / "regime_calendar.csv"), out)]
    for f in made:
        print(f)
    return made


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
