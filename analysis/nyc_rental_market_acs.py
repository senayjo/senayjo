"""Fetch and analyze real NYC rental metrics using public data sources.

Current implementation pulls 2022/2023 American Community Survey (ACS) 1-year
estimates for the five NYC counties (boroughs). It computes borough-level rent
metrics and cost-burden indicators, then produces a year-over-year comparison.

Once HUD releases or you download FY2024 Fair Market Rent (FMR) data, you can
augment the analysis by calling ``augment_with_hud_fmr`` (see function stub at
the bottom of this file for integration guidance).
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable

import pandas as pd
import requests


# ---------------------------------------------------------------------------
# Configuration

NYC_COUNTIES = {
    "005": "Bronx",
    "047": "Brooklyn",  # Kings County
    "061": "Manhattan",  # New York County
    "081": "Queens",
    "085": "Staten Island",  # Richmond County
}

ACS_BASE_URL = "https://api.census.gov/data/{year}/acs/acs1"

ACS_METRICS = {
    "median_gross_rent": "B25064_001E",
    "median_contract_rent": "B25058_001E",
    "renters_total": "B25070_001E",
    "rent_burden_30_34": "B25070_007E",
    "rent_burden_35_39": "B25070_008E",
    "rent_burden_40_49": "B25070_009E",
    "rent_burden_50_plus": "B25070_010E",
}

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
PROCESSED_DIR = DATA_DIR / "processed"


# ---------------------------------------------------------------------------
# Data retrieval helpers


def fetch_acs_rental_metrics(year: int, *, session: requests.Session | None = None) -> pd.DataFrame:
    """Pull rental metrics for NYC counties from the ACS 1-year API."""

    session = session or requests.Session()

    variables = ["NAME", *ACS_METRICS.values()]
    params = {
        "get": ",".join(variables),
        "for": "county:*",
        "in": "state:36",  # New York state FIPS code
    }

    api_key = os.getenv("CENSUS_API_KEY")
    if api_key:
        params["key"] = api_key

    response = session.get(ACS_BASE_URL.format(year=year), params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    header, *rows = data
    df = pd.DataFrame(rows, columns=header)
    df = df[df["county"].isin(NYC_COUNTIES.keys())].copy()

    numeric_cols = list(ACS_METRICS.values())
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["borough"] = df["county"].map(NYC_COUNTIES)

    burden_cols = [
        ACS_METRICS["rent_burden_30_34"],
        ACS_METRICS["rent_burden_35_39"],
        ACS_METRICS["rent_burden_40_49"],
        ACS_METRICS["rent_burden_50_plus"],
    ]

    df["households_cost_burdened"] = df[burden_cols].sum(axis=1)
    df["cost_burden_share"] = df["households_cost_burdened"] / df[ACS_METRICS["renters_total"]]
    df["severe_cost_burden_share"] = df[ACS_METRICS["rent_burden_50_plus"]] / df[ACS_METRICS["renters_total"]]

    keep_cols = [
        "borough",
        ACS_METRICS["median_gross_rent"],
        ACS_METRICS["median_contract_rent"],
        ACS_METRICS["renters_total"],
        "households_cost_burdened",
        "cost_burden_share",
        "severe_cost_burden_share",
    ]

    tidy = df.loc[:, keep_cols].rename(
        columns={
            ACS_METRICS["median_gross_rent"]: "median_gross_rent",
            ACS_METRICS["median_contract_rent"]: "median_contract_rent",
            ACS_METRICS["renters_total"]: "renters_total",
        }
    )

    return tidy


def weighted_citywide_summary(df: pd.DataFrame, metrics: Iterable[str]) -> pd.Series:
    """Create a weighted citywide rollup using renter household counts as weights."""

    weights = df["renters_total"].clip(lower=0)
    weighted = {}
    for metric in metrics:
        if metric.endswith("share"):
            weighted[metric] = (df[metric] * weights).sum() / weights.sum()
        else:
            weighted[metric] = (df[metric] * weights).sum() / weights.sum()
    weighted["renters_total"] = weights.sum()
    weighted["borough"] = "NYC (weighted)"
    return pd.Series(weighted)


def format_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Return a nicely formatted summary table for display or export."""

    summary = df.copy()
    summary["median_gross_rent"] = summary["median_gross_rent"].round(0).astype("Int64")
    summary["median_contract_rent"] = summary["median_contract_rent"].round(0).astype("Int64")
    summary["renters_total"] = summary["renters_total"].round(0).astype("Int64")
    summary["cost_burden_share"] = (summary["cost_burden_share"] * 100).round(1)
    summary["severe_cost_burden_share"] = (summary["severe_cost_burden_share"] * 100).round(1)
    return summary


def compare_years(current: pd.DataFrame, prior: pd.DataFrame, *, metric_cols: Iterable[str]) -> pd.DataFrame:
    """Compute year-over-year changes for selected metrics."""

    merged = current.merge(prior, on="borough", suffixes=("_current", "_prior"))
    for metric in metric_cols:
        cur = f"{metric}_current"
        prev = f"{metric}_prior"
        merged[f"{metric}_abs_change"] = merged[cur] - merged[prev]
        merged[f"{metric}_pct_change"] = merged[f"{metric}_abs_change"] / merged[prev]
    return merged[[col for col in merged.columns if "_change" in col or col.endswith("_current")]]


# ---------------------------------------------------------------------------
# CLI entry point


def run_analysis(target_year: int = 2023, *, compare_with: int | None = 2022) -> None:
    """Fetch ACS data, summarize by borough, and optionally compute YoY trends."""

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Fetching ACS rental metrics for {target_year}...")
    current = fetch_acs_rental_metrics(target_year)

    citywide_row = weighted_citywide_summary(
        current,
        metrics=["median_gross_rent", "median_contract_rent", "cost_burden_share", "severe_cost_burden_share"],
    )
    current_with_city = pd.concat([current, citywide_row.to_frame().T], ignore_index=True)

    summary = format_summary(current_with_city)
    output_path = PROCESSED_DIR / f"nyc_rental_metrics_acs_{target_year}.csv"
    summary.to_csv(output_path, index=False)

    print("\n=== ACS NYC Rental Metrics ===")
    print(summary.to_string(index=False))
    print(f"\nSaved detailed table to {output_path}")

    if compare_with:
        print(f"\nFetching comparison year ({compare_with})...")
        prior = fetch_acs_rental_metrics(compare_with)
        prior_citywide = weighted_citywide_summary(
            prior,
            metrics=["median_gross_rent", "median_contract_rent", "cost_burden_share", "severe_cost_burden_share"],
        )
        prior_with_city = pd.concat([prior, prior_citywide.to_frame().T], ignore_index=True)

        yoy = compare_years(
            current_with_city,
            prior_with_city,
            metric_cols=["median_gross_rent", "cost_burden_share", "severe_cost_burden_share"],
        )

        yoy_path = PROCESSED_DIR / f"nyc_rental_metrics_yoy_{compare_with}_to_{target_year}.csv"
        yoy.to_csv(yoy_path, index=False)

        display_cols = [
            "borough_current",
            "median_gross_rent_current",
            "median_gross_rent_abs_change",
            "median_gross_rent_pct_change",
            "cost_burden_share_current",
            "cost_burden_share_pct_change",
            "severe_cost_burden_share_current",
            "severe_cost_burden_share_pct_change",
        ]

        print("\n=== Year-over-Year Change ===")
        print(yoy[display_cols].to_string(index=False, formatters={
            "median_gross_rent_pct_change": "{:.1%}".format,
            "cost_burden_share_pct_change": "{:.1%}".format,
            "severe_cost_burden_share_pct_change": "{:.1%}".format,
        }))
        print(f"\nSaved YoY table to {yoy_path}")


# ---------------------------------------------------------------------------
# HUD FMR integration stub


def augment_with_hud_fmr(_: pd.DataFrame, __: Path) -> pd.DataFrame:
    """Placeholder for integrating FY2024 HUD Fair Market Rent data.

    Download the latest FMR CSV from HUD User (typically linked under
    ``https://www.huduser.gov/portal/datasets/fmr.html``). Once downloaded,
    place the file under ``data/external/`` and implement parsing logic here to
    merge FMR rent levels with the ACS output.
    """

    raise NotImplementedError("Implement HUD FMR enrichment once the dataset is downloaded.")


if __name__ == "__main__":
    run_analysis()
