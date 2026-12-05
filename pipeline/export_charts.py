"""Export matplotlib charts as PNG to use in a portfolio README or reports."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from api.database import session_factory
from api.analytics import orders_frame, overview, trends, ranked


def render(folder: Path):
    folder.mkdir(parents=True, exist_ok=True)
    with session_factory()() as db:
        df = orders_frame(db)
    if df.empty:
        raise ValueError("No orders to visualize. Run python -m pipeline.bootstrap")
    monthly = pd.DataFrame(trends(df, "month"))
    categories = pd.DataFrame(ranked(df, "category", 15))
    summary = overview(df)
    fig, ax = plt.subplots(figsize=(11, 4.6), dpi=155)
    ax.plot(monthly["period"], monthly["revenue"], marker="o", linewidth=2.5, markersize=4,
            color="#2176ae")
    ax.set_title("Synthetic Retail Sales — Recognized Revenue by Month", fontsize=14, fontweight="bold", pad=16)
    ax.set_ylabel("CAD")
    ax.tick_params(axis="x", labelrotation=55, labelsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=.18)
    fig.text(.11, .01, "DEMO DATA ONLY • Completed/shipped orders • Not actual sales", fontsize=8, color="gray")
    fig.tight_layout(rect=(0, .04, 1, 1))
    trend_path = folder / "revenue_trend.png"
    fig.savefig(trend_path, bbox_inches="tight")
    plt.close(fig)

    categories = categories.sort_values("revenue")
    fig, ax = plt.subplots(figsize=(8.5, 4.4), dpi=155)
    ax.barh(categories["category"], categories["revenue"], color="#278b9c")
    ax.set_title("Revenue by Category — Synthetic Sample", fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel("CAD")
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="x", alpha=.15)
    fig.text(.1, .01, f"DEMO DATA ONLY • {summary['orders']:,} recognized orders", fontsize=8, color="gray")
    fig.tight_layout(rect=(0, .04, 1, 1))
    category_path = folder / "category_revenue.png"
    fig.savefig(category_path, bbox_inches="tight")
    plt.close(fig)
    return [trend_path, category_path]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render portfolio charts from synthetic SQL records")
    parser.add_argument("--out", type=Path, default=Path("docs/assets"))
    args = parser.parse_args()
    print("Generated:", *map(str, render(args.out)), sep="\n - ")
