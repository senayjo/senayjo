"""Sample data analysis for synthetic New York City real estate transactions.

This script demonstrates a basic exploratory data analysis (EDA) workflow
using the sample dataset in `data/nyc_real_estate_sample.csv`. It can be used
as a starting point for a richer project or as reference material when
learning how to analyze real estate data with Python.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "nyc_real_estate_sample.csv"


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """Load the synthetic NYC real estate dataset."""
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at {path}")
    df = pd.read_csv(path, parse_dates=["sale_date"])
    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add helper columns that make analysis easier."""
    enriched = df.copy()
    enriched["sale_month"] = enriched["sale_date"].dt.to_period("M").astype(str)
    enriched["price_per_sqft"] = (enriched["sale_price"] / enriched["square_feet"]).round(2)
    enriched["sale_to_list_ratio"] = (enriched["sale_price"] / enriched["list_price"]).round(3)
    return enriched


def summarize_market(df: pd.DataFrame) -> None:
    """Print quick stats describing the sample market."""
    print("\n=== Overall Summary ===")
    numeric_summary = df.describe(include="number").T
    print(numeric_summary.loc[:, ["mean", "min", "max"]])

    print("\n=== Sale-to-List Ratio ===")
    print(df["sale_to_list_ratio"].describe(percentiles=[0.25, 0.5, 0.75]))


def analyze_by_borough(df: pd.DataFrame) -> pd.DataFrame:
    """Return aggregated metrics by borough."""
    borough_summary = (
        df.groupby("borough")
        .agg(
            avg_sale_price=("sale_price", "mean"),
            median_sale_price=("sale_price", "median"),
            avg_price_per_sqft=("price_per_sqft", "mean"),
            avg_days_on_market=("days_on_market", "mean"),
        )
        .sort_values("avg_sale_price", ascending=False)
        .round(2)
    )

    print("\n=== Borough Summary ===")
    print(borough_summary)
    return borough_summary


def highlight_top_neighborhoods(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Return the top N neighborhoods by median sale price."""
    top_neighborhoods = (
        df.groupby(["borough", "neighborhood"])
        .agg(
            median_sale_price=("sale_price", "median"),
            avg_price_per_sqft=("price_per_sqft", "mean"),
            avg_sale_to_list_ratio=("sale_to_list_ratio", "mean"),
        )
        .sort_values("median_sale_price", ascending=False)
        .head(n)
        .round(2)
    )

    print("\n=== Top Neighborhoods by Median Sale Price ===")
    print(top_neighborhoods)
    return top_neighborhoods


def compute_monthly_trends(df: pd.DataFrame) -> pd.DataFrame:
    """Summarize the trend of sale prices over time."""
    monthly = (
        df.groupby("sale_month")
        .agg(
            median_sale_price=("sale_price", "median"),
            avg_days_on_market=("days_on_market", "mean"),
        )
        .sort_index()
        .round(2)
    )

    print("\n=== Monthly Trend (Median Sale Price) ===")
    print(monthly)
    return monthly


def run() -> None:
    df_raw = load_data()
    df = engineer_features(df_raw)

    summarize_market(df)
    analyze_by_borough(df)
    highlight_top_neighborhoods(df)
    compute_monthly_trends(df)

    print("\nTip: For visual analysis, consider running the optional plotting routine.")


# Optional plotting example -------------------------------------------------
def plot_examples(df: pd.DataFrame, output_dir: Path | None = None) -> None:
    """Create example plots saved to disk (requires matplotlib)."""
    import matplotlib.pyplot as plt
    import seaborn as sns

    sns.set_theme(style="whitegrid")

    if output_dir is None:
        output_dir = Path.cwd() / "figures"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Average sale price by borough
    plt.figure(figsize=(8, 5))
    sns.barplot(
        data=df,
        x="borough",
        y="sale_price",
        errorbar=None,
        estimator="median",
        palette="viridis",
    )
    plt.title("Median Sale Price by Borough")
    plt.ylabel("Median Sale Price")
    plt.xlabel("Borough")
    plt.tight_layout()
    plt.savefig(output_dir / "median_sale_price_by_borough.png")
    plt.close()

    # Sale-to-list ratio distribution
    plt.figure(figsize=(8, 5))
    sns.histplot(df["sale_to_list_ratio"], bins=10, kde=True, color="#f97316")
    plt.title("Sale-to-List Ratio Distribution")
    plt.xlabel("Sale-to-List Ratio")
    plt.tight_layout()
    plt.savefig(output_dir / "sale_to_list_ratio_distribution.png")
    plt.close()

    # Sale price vs. square footage scatter
    plt.figure(figsize=(8, 5))
    sns.scatterplot(
        data=df,
        x="square_feet",
        y="sale_price",
        hue="borough",
        palette="deep",
    )
    plt.title("Sale Price vs. Square Footage")
    plt.xlabel("Square Feet")
    plt.ylabel("Sale Price")
    plt.tight_layout()
    plt.savefig(output_dir / "sale_price_vs_square_feet.png")
    plt.close()

    print(f"Saved plots to {output_dir}")


if __name__ == "__main__":
    df_engineered = engineer_features(load_data())
    run()

    # Uncomment the lines below to generate plots when running locally.
    # plot_examples(df_engineered)
