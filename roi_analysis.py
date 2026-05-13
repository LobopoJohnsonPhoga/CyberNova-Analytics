"""
CyberNova Analytics Ltd
ROI Analysis — calculates campaign ROI based on engagement,
conversion activity, and marketing interactions.
"""

import pandas as pd
import numpy as np


# ── Engagement weights ───────────────────────────────────────────────────────
ENGAGEMENT_WEIGHTS = {
    "promo_event": 1.0,
    "ai_assistant": 2.0,
    "demo_schedule": 5.0,
    "prototype": 3.0,
    "job_placement": 1.5,
    "general": 0.5,
}


# ── ROI Analysis Function ────────────────────────────────────────────────────
def run_roi(df):

    results = {}

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower()

    # Ensure country exists
    df["country"] = df["country"].fillna("Unknown")

    # ── Engagement value ─────────────────────────────────────────────────────
    df["engagement_value"] = (
        df["request_type"]
        .map(ENGAGEMENT_WEIGHTS)
        .fillna(0.5)
    )

    # ── Country ROI aggregation ──────────────────────────────────────────────
    country_roi = df.groupby("country").agg(

        total_requests=("request_type", "count"),

        engagement_score=("engagement_value", "sum"),

        promo_touchpoints=(
            "request_type",
            lambda x: (x == "promo_event").sum()
        ),

        demo_conversions=(
            "request_type",
            lambda x: (x == "demo_schedule").sum()
        ),

        ai_interactions=(
            "request_type",
            lambda x: (x == "ai_assistant").sum()
        ),

    ).reset_index()

    # ── ROI normalisation ────────────────────────────────────────────────────
    max_score = country_roi["engagement_score"].max()

    country_roi["roi_score"] = (
        country_roi["engagement_score"]
        / max_score
        * 100
    ).round(2)

    # Efficiency metric
    country_roi["efficiency"] = (
        country_roi["roi_score"]
        / country_roi["total_requests"]
    ).round(4)

    country_roi = (
        country_roi
        .sort_values("roi_score", ascending=False)
        .reset_index(drop=True)
    )

    results["country_roi"] = country_roi

    # ── Campaign trend (FIXED: uses datetime instead of date) ───────────────
    if "datetime" not in df.columns:
        raise KeyError("datetime column missing — check preprocessing pipeline")

    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")

    campaign_trend = df.groupby(df["datetime"].dt.date).agg(

        total_requests=("request_type", "count"),

        engagement_score=("engagement_value", "sum"),

        promo_events=(
            "request_type",
            lambda x: (x == "promo_event").sum()
        ),

        demo_conversions=(
            "request_type",
            lambda x: (x == "demo_schedule").sum()
        ),

    ).reset_index()

    campaign_trend["daily_roi_score"] = (
        campaign_trend["engagement_score"]
        / campaign_trend["engagement_score"].max()
        * 100
    ).round(2)

    results["campaign_trend"] = campaign_trend

    # ── Best / worst markets ────────────────────────────────────────────────
    results["best_market"] = country_roi.iloc[0]["country"]

    results["worst_market"] = country_roi.iloc[-1]["country"]

    # ── Returning users ─────────────────────────────────────────────────────
    ip_counts = df["ip_address"].value_counts()

    returning = ip_counts[ip_counts > 1]

    results["returning_users"] = len(returning)

    results["returning_users_rate_%"] = round(
        len(returning)
        / df["ip_address"].nunique()
        * 100,
        2
    )

    # ── Output ──────────────────────────────────────────────────────────────
    print("\n✓ ROI analysis complete")

    print("\n── Country ROI Scores (Top 5) ───────────────")

    print(
        country_roi[
            [
                "country",
                "total_requests",
                "demo_conversions",
                "roi_score",
                "efficiency"
            ]
        ]
        .head(5)
        .to_string(index=False)
    )

    print(
        f"\nBest Market  : {results['best_market']}"
    )

    print(
        f"Worst Market : {results['worst_market']}"
    )

    print("\nReturning Users")

    print(
        f"Count: {results['returning_users']}"
    )

    print(
        f"Rate : {results['returning_users_rate_%']}%"
    )

    return results


# ── Run pipeline ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    from geolocation import load_clean_logs

    # Load CLEAN + GEO pipeline output
    df = load_clean_logs("iis_logs_geo.csv")

    run_roi(df)