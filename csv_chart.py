#!/usr/bin/env python3
"""Aggregate a CSV by one or more columns and render the result as a PNG chart.

Examples:
    python csv_chart.py sales.csv --group-by region --value amount --agg sum
    python csv_chart.py sales.csv --group-by region product --value amount --agg mean --chart bar
    python csv_chart.py sales.csv --group-by date --value amount --agg sum --chart line
"""

import argparse
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

# Categorical palette, fixed order (from the shared dataviz palette).
SERIES_COLORS = [
    "#2a78d6",  # blue
    "#1baf7a",  # aqua
    "#eda100",  # yellow
    "#008300",  # green
    "#4a3aa7",  # violet
    "#e34948",  # red
    "#e87ba4",  # magenta
    "#eb6834",  # orange
]

CHART_SURFACE = "#fcfcfb"
PRIMARY_INK = "#0b0b0b"
MUTED_INK = "#898781"
GRIDLINE = "#e1e0d9"
BASELINE = "#c3c2b7"


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv_path", help="Path to the input CSV file")
    parser.add_argument("--group-by", nargs="+", required=True, help="Column(s) to group by (1 or 2 columns)")
    parser.add_argument("--value", required=True, help="Numeric column to aggregate")
    parser.add_argument(
        "--agg",
        default="sum",
        choices=["sum", "mean", "count", "min", "max", "median"],
        help="Aggregation function (default: sum)",
    )
    parser.add_argument(
        "--chart",
        default="bar",
        choices=["bar", "line", "barh"],
        help="Chart type (default: bar)",
    )
    parser.add_argument("--title", default=None, help="Chart title")
    parser.add_argument("--output", default="chart.png", help="Output PNG path (default: chart.png)")
    parser.add_argument("--top", type=int, default=None, help="Keep only the top N groups by aggregated value")
    parser.add_argument("--sort", action="store_true", help="Sort groups by aggregated value (bar charts only)")
    return parser.parse_args()


def aggregate(df, group_cols, value_col, agg_func):
    for col in group_cols + [value_col]:
        if col not in df.columns:
            sys.exit(f"Column '{col}' not found in CSV. Available columns: {list(df.columns)}")

    grouped = df.groupby(group_cols, dropna=False)[value_col].agg(agg_func).reset_index()
    return grouped


def plot(grouped, group_cols, value_col, agg_func, chart_type, title, top_n, sort_values):
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=150)
    fig.patch.set_facecolor(CHART_SURFACE)
    ax.set_facecolor(CHART_SURFACE)

    if len(group_cols) == 1:
        data = grouped.set_index(group_cols[0])[value_col]
        if sort_values or top_n:
            data = data.sort_values(ascending=False)
        if top_n:
            data = data.head(top_n)

        labels = data.index.astype(str)
        color = SERIES_COLORS[0]

        if chart_type == "line":
            ax.plot(labels, data.values, color=color, linewidth=2, marker="o", markersize=5)
        elif chart_type == "barh":
            ax.barh(labels, data.values, color=color, height=0.6)
            ax.invert_yaxis()
        else:
            ax.bar(labels, data.values, color=color, width=0.6)

    else:
        # Two group-by columns: pivot to a grouped bar chart, one series per
        # value of the second column, colored in fixed categorical order.
        pivot = grouped.pivot(index=group_cols[0], columns=group_cols[1], values=value_col)
        if top_n:
            pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).head(top_n).index]

        n_series = len(pivot.columns)
        x = range(len(pivot.index))
        width = 0.8 / max(n_series, 1)

        for i, series_name in enumerate(pivot.columns):
            offset = (i - (n_series - 1) / 2) * width
            positions = [xi + offset for xi in x]
            color = SERIES_COLORS[i % len(SERIES_COLORS)]
            ax.bar(positions, pivot[series_name].values, width=width, label=str(series_name), color=color)

        ax.set_xticks(list(x))
        ax.set_xticklabels([str(v) for v in pivot.index])
        ax.legend(frameon=False, labelcolor=PRIMARY_INK)

    # Clean chart chrome: no top/right spines, light gridlines, muted ticks.
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(BASELINE)

    ax.tick_params(colors=MUTED_INK, labelsize=9)
    ax.yaxis.grid(True, color=GRIDLINE, linewidth=0.8)
    ax.set_axisbelow(True)

    if chart_type != "barh":
        plt.setp(ax.get_xticklabels(), rotation=30, ha="right")

    ax.set_xlabel(group_cols[0] if chart_type != "barh" else f"{agg_func}({value_col})", color=PRIMARY_INK)
    ax.set_ylabel(f"{agg_func}({value_col})" if chart_type != "barh" else group_cols[0], color=PRIMARY_INK)

    chart_title = title or f"{agg_func}({value_col}) by {', '.join(group_cols)}"
    ax.set_title(chart_title, color=PRIMARY_INK, fontsize=13, fontweight="bold", pad=12)

    fig.tight_layout()
    return fig


def main():
    args = parse_args()

    try:
        df = pd.read_csv(args.csv_path)
    except FileNotFoundError:
        sys.exit(f"File not found: {args.csv_path}")

    if len(args.group_by) > 2:
        sys.exit("At most 2 --group-by columns are supported (use 1 for a simple chart, 2 for a grouped chart).")

    grouped = aggregate(df, args.group_by, args.value, args.agg)
    fig = plot(grouped, args.group_by, args.value, args.agg, args.chart, args.title, args.top, args.sort)

    fig.savefig(args.output, facecolor=fig.get_facecolor())
    print(f"Saved chart to {args.output}")
    print(grouped.to_string(index=False))


if __name__ == "__main__":
    main()
