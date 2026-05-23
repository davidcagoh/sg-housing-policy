"""Paired sankey — where the grant dollar goes.

Centerpiece figure for the substack article. Two stacked sankeys at
the same dollar scale:

  TOP    — current grant (s = 0.12, q_H = 0.10).
  BOTTOM — bigger grant   (s = 0.20, q_H = 0.47, endogenous per
                           writeup 08 calibration).

Sources on the left:
  - Government (direct subsidy bill, s * rho_total).
  - Future buyers (markup on the resale stock, dp_R * (H_bar - rho_total)).

Destinations on the right (by lifetime income):
  - Very-low (VL), Middle (M), High (H).

Flow widths are proportional to dollars per cohort. Same dollar scale
across both panels so the larger total in the bigger-grant scenario is
visible at a glance.

Run from project root:

    python3 projects/olg-pension-housing/notebooks/13_sankey_grant_flows.py
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, PathPatch
from matplotlib.path import Path as MplPath

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.stage3_v2_olg import Stage3V2Params, incidence_v2  # noqa: E402


# ---- flow computation ------------------------------------------------------


@dataclass(frozen=True)
class GrantFlows:
    """One scenario's worth of source -> destination dollar flows.

    All values are dollars per cohort. Sources sum to total; the three
    destinations also sum to total (up to numerical tolerance).
    """

    label: str
    s: float
    q_H: float
    gov: float
    future_buyers: float
    to_VL: float
    to_M: float
    to_H: float

    @property
    def total(self) -> float:
        return self.gov + self.future_buyers


def compute_flows(label: str, s: float, q_H: float) -> GrantFlows:
    par0 = Stage3V2Params(s=0.0, q_H=q_H)
    par1 = Stage3V2Params(s=s, q_H=q_H)
    inc = incidence_v2(par0, par1)
    gov = inc.subsidy_bill
    future_buyers = inc.dp_R * (par0.H_bar - par0.rho_total)
    to_VL = par0.omega_VL * inc.welfare_lifeVL
    to_M = par0.omega_M * inc.welfare_lifeM
    to_H = par0.omega_H * inc.welfare_lifeH
    return GrantFlows(
        label=label,
        s=s,
        q_H=q_H,
        gov=gov,
        future_buyers=future_buyers,
        to_VL=to_VL,
        to_M=to_M,
        to_H=to_H,
    )


# ---- drawing ---------------------------------------------------------------


PALETTE = {
    "gov": "#3b6ea5",         # steady blue
    "buyers": "#9aa0a6",      # neutral gray
    "VL": "#d97757",          # warm muted red
    "M": "#c9a86a",           # warm muted ochre
    "H": "#6b8f71",           # muted green
    "axis": "#222222",
    "muted_text": "#555555",
}

# panel layout in axis-data coords
SRC_X = 0.10
SRC_W = 0.025
DST_X = 0.90
DST_W = 0.025
FLOW_LEFT = SRC_X + SRC_W
FLOW_RIGHT = DST_X
PANEL_TOP = 0.92
PANEL_BOTTOM = 0.08
GAP = 0.012  # vertical gap between stacked rectangles


def _cubic_band(
    ax: plt.Axes,
    x0: float,
    y0_top: float,
    y0_bot: float,
    x1: float,
    y1_top: float,
    y1_bot: float,
    color: str,
    alpha: float = 0.45,
) -> None:
    """Draw a single sankey flow as a filled cubic-bezier band."""
    cx0 = x0 + 0.45 * (x1 - x0)
    cx1 = x0 + 0.55 * (x1 - x0)
    verts = [
        (x0, y0_top),
        (cx0, y0_top),
        (cx1, y1_top),
        (x1, y1_top),
        (x1, y1_bot),
        (cx1, y1_bot),
        (cx0, y0_bot),
        (x0, y0_bot),
        (x0, y0_top),
    ]
    codes = [
        MplPath.MOVETO,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.LINETO,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CURVE4,
        MplPath.CLOSEPOLY,
    ]
    patch = PathPatch(
        MplPath(verts, codes),
        facecolor=color,
        edgecolor="none",
        alpha=alpha,
        linewidth=0,
    )
    ax.add_patch(patch)


def _rect(ax: plt.Axes, x: float, y_bot: float, w: float, h: float, color: str) -> None:
    box = FancyBboxPatch(
        (x, y_bot),
        w,
        h,
        boxstyle="round,pad=0,rounding_size=0.004",
        facecolor=color,
        edgecolor="none",
    )
    ax.add_patch(box)


def draw_sankey(
    ax: plt.Axes,
    flows: GrantFlows,
    dollar_scale: float,
    *,
    title: str,
    subtitle: str,
) -> None:
    """Draw one scenario into a single Axes spanning [0,1] x [0,1]."""
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_axis_off()

    # vertical span available for stacked rectangles
    span = PANEL_TOP - PANEL_BOTTOM

    # heights proportional to dollars on a shared scale
    h_gov = flows.gov / dollar_scale * span
    h_buy = flows.future_buyers / dollar_scale * span
    h_VL = flows.to_VL / dollar_scale * span
    h_M = flows.to_M / dollar_scale * span
    h_H = flows.to_H / dollar_scale * span

    # SOURCE stack (top-down): gov above buyers, centred on PANEL_TOP/_BOTTOM
    src_total = h_gov + h_buy + GAP
    src_top = PANEL_BOTTOM + (span + src_total) / 2.0
    gov_top = src_top
    gov_bot = gov_top - h_gov
    buy_top = gov_bot - GAP
    buy_bot = buy_top - h_buy

    # DESTINATION stack (top-down): H above M above VL (so M dominates middle)
    dst_total = h_H + h_M + h_VL + 2 * GAP
    dst_top = PANEL_BOTTOM + (span + dst_total) / 2.0
    H_top = dst_top
    H_bot = H_top - h_H
    M_top = H_bot - GAP
    M_bot = M_top - h_M
    VL_top = M_bot - GAP
    VL_bot = VL_top - h_VL

    # draw source rectangles
    _rect(ax, SRC_X, gov_bot, SRC_W, h_gov, PALETTE["gov"])
    _rect(ax, SRC_X, buy_bot, SRC_W, h_buy, PALETTE["buyers"])

    # draw destination rectangles
    _rect(ax, DST_X, H_bot, DST_W, h_H, PALETTE["H"])
    _rect(ax, DST_X, M_bot, DST_W, h_M, PALETTE["M"])
    _rect(ax, DST_X, VL_bot, DST_W, h_VL, PALETTE["VL"])

    # ---- split each source by destination proportionally to dest size ----
    dest_sizes = {"VL": h_VL, "M": h_M, "H": h_H}
    dest_color = {"VL": PALETTE["VL"], "M": PALETTE["M"], "H": PALETTE["H"]}
    dest_top = {"VL": VL_top, "M": M_top, "H": H_top}

    # cursors for laying out bands on source and destination edges
    src_cursor = {"gov": gov_top, "buy": buy_top}
    dst_cursor = {k: dest_top[k] for k in dest_top}

    src_total_h = {"gov": h_gov, "buy": h_buy}
    sum_dst = h_VL + h_M + h_H
    if sum_dst <= 0:
        return

    # iterate destinations top-down so visual stacking matches rectangles
    for dst in ("H", "M", "VL"):
        dst_h = dest_sizes[dst]
        if dst_h <= 0:
            continue
        for src in ("gov", "buy"):
            share = src_total_h[src] / sum_dst
            band_h = share * dst_h
            if band_h <= 0:
                continue
            y0_top = src_cursor[src]
            y0_bot = y0_top - band_h
            y1_top = dst_cursor[dst]
            y1_bot = y1_top - band_h
            _cubic_band(
                ax,
                FLOW_LEFT,
                y0_top,
                y0_bot,
                FLOW_RIGHT,
                y1_top,
                y1_bot,
                dest_color[dst],
                alpha=0.50 if src == "gov" else 0.30,
            )
            src_cursor[src] = y0_bot
            dst_cursor[dst] = y1_bot

    # ---- labels ----
    def _money(v: float) -> str:
        return f"${v:.3f}"

    # source labels (left of rectangles)
    ax.text(
        SRC_X - 0.015,
        gov_bot + h_gov / 2,
        f"Government\n{_money(flows.gov)}",
        ha="right",
        va="center",
        fontsize=10,
        color=PALETTE["axis"],
    )
    ax.text(
        SRC_X - 0.015,
        buy_bot + h_buy / 2,
        f"Future buyers\n(higher resale)\n{_money(flows.future_buyers)}",
        ha="right",
        va="center",
        fontsize=10,
        color=PALETTE["axis"],
    )

    # destination labels (right of rectangles) with share of total flow
    def _share(v: float) -> str:
        return f"{100 * v / flows.total:.0f}%" if flows.total > 0 else "—"

    ax.text(
        DST_X + SRC_W + 0.015,
        H_bot + h_H / 2,
        f"High-income lifetime\n{_money(flows.to_H)}  ({_share(flows.to_H)})",
        ha="left",
        va="center",
        fontsize=10,
        color=PALETTE["axis"],
    )
    ax.text(
        DST_X + SRC_W + 0.015,
        M_bot + h_M / 2,
        f"Middle-income lifetime\n{_money(flows.to_M)}  ({_share(flows.to_M)})",
        ha="left",
        va="center",
        fontsize=10,
        color=PALETTE["axis"],
    )
    ax.text(
        DST_X + SRC_W + 0.015,
        VL_bot + h_VL / 2,
        f"Very-low-income lifetime\n{_money(flows.to_VL)}  ({_share(flows.to_VL)})",
        ha="left",
        va="center",
        fontsize=10,
        color=PALETTE["axis"],
    )

    # title + subtitle, lifted above the axes so they don't crowd
    # the top-row source rectangles / labels
    ax.text(
        0.5,
        1.10,
        title,
        ha="center",
        va="bottom",
        fontsize=13,
        weight="bold",
        color=PALETTE["axis"],
        transform=ax.transAxes,
    )
    ax.text(
        0.5,
        1.035,
        subtitle,
        ha="center",
        va="bottom",
        fontsize=10,
        color=PALETTE["muted_text"],
        transform=ax.transAxes,
    )


# ---- driver ----------------------------------------------------------------


def main() -> Path:
    flows_now = compute_flows("current", s=0.12, q_H=0.10)
    flows_bigger = compute_flows("bigger", s=0.20, q_H=0.47)

    dollar_scale = max(flows_now.total, flows_bigger.total) * 1.05

    fig = plt.figure(figsize=(11, 11.5), facecolor="white")
    gs = fig.add_gridspec(2, 1, hspace=0.50, top=0.86, bottom=0.06, left=0.04, right=0.96)
    ax_top = fig.add_subplot(gs[0, 0])
    ax_bot = fig.add_subplot(gs[1, 0])

    draw_sankey(
        ax_top,
        flows_now,
        dollar_scale,
        title="Where today's grant goes",
        subtitle=(
            f"s = {flows_now.s:.2f}, gaming rate q_H = {flows_now.q_H:.2f}.  "
            f"Total flow per cohort: ${flows_now.total:.3f}  "
            f"(government ${flows_now.gov:.3f} + future buyers ${flows_now.future_buyers:.3f})."
        ),
    )
    draw_sankey(
        ax_bot,
        flows_bigger,
        dollar_scale,
        title="Where a 67% bigger grant goes",
        subtitle=(
            f"s = {flows_bigger.s:.2f}, gaming endogenous → q_H = {flows_bigger.q_H:.2f}.  "
            f"Total flow per cohort: ${flows_bigger.total:.3f}  "
            f"(government ${flows_bigger.gov:.3f} + future buyers ${flows_bigger.future_buyers:.3f})."
        ),
    )

    fig.suptitle(
        "The grant dollar, traced from source to lifetime-income destination",
        fontsize=15,
        weight="bold",
        color=PALETTE["axis"],
        y=0.965,
    )
    fig.text(
        0.5,
        0.02,
        "Bars and bands are dollars per cohort, on a shared scale across both panels. "
        "Lifetime income measures permanent earnings — not whoever was eligible at application.",
        ha="center",
        va="bottom",
        fontsize=9,
        color=PALETTE["muted_text"],
    )

    out_dir = PROJECT_ROOT / "notebooks" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "13_sankey_grant_flows.png"
    fig.savefig(out_path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # text summary to stdout
    for f in (flows_now, flows_bigger):
        print(f"[{f.label}] s={f.s:.2f} q_H={f.q_H:.2f}  "
              f"gov={f.gov:.4f} buyers={f.future_buyers:.4f} total={f.total:.4f}  "
              f"VL={f.to_VL:.4f} M={f.to_M:.4f} H={f.to_H:.4f}  "
              f"shares={f.to_VL/f.total:.2f}/{f.to_M/f.total:.2f}/{f.to_H/f.total:.2f}")
    print(f"saved: {out_path}")
    return out_path


if __name__ == "__main__":
    main()
