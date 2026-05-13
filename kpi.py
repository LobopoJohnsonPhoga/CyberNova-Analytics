"""
CyberNova Analytics Ltd
KPI — computes all key performance indicators for the dashboard cards.
"""

import pandas as pd
import numpy as np


# ── KPI FUNCTION ──────────────────────────────────────────────────────────────
def run_kpi(df):

    results = {}

    # Standardise columns
    df.columns = df.columns.str.strip().str.lower()

    # Ensure datetime exists
    if "datetime" not in df.columns:
        raise KeyError("Missing 'datetime' column. Run log_parser first.")

    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")

    # ── Total requests ────────────────────────────────────────────────────────
    total_requests = len(df)
    results["total_requests"] = total_requests

    # ── Traffic growth % ──────────────────────────────────────────────────────
    daily_counts = df.groupby(df["datetime"].dt.date).size()

    if len(daily_counts) >= 2:

        midpoint = len(daily_counts) // 2

        first_half = daily_counts.iloc[:midpoint].mean()

        second_half = daily_counts.iloc[midpoint:].mean()

        traffic_growth = (
            (second_half - first_half)
            / first_half
            * 100
        )

        results["traffic_growth_%"] = round(
            float(traffic_growth),
            2
        )

    else:

        results["traffic_growth_%"] = 0.0

    # ── Active users ─────────────────────────────────────────────────────────
    results["active_users"] = df["ip_address"].nunique()

    # ── Returning users ──────────────────────────────────────────────────────
    ip_counts = df["ip_address"].value_counts()

    returning = ip_counts[ip_counts > 1]

    results["returning_users"] = len(returning)

    results["returning_users_rate_%"] = round(
        len(returning)
        / results["active_users"]
        * 100,
        2
    )

    # ── Demo metrics ─────────────────────────────────────────────────────────
    demo_df = df[
        df["request_type"] == "demo_schedule"
    ]

    results["total_demo_requests"] = len(demo_df)

    results["demo_conversion_rate_%"] = round(
        len(demo_df)
        / total_requests
        * 100,
        2
    )

    # ── AI engagement ────────────────────────────────────────────────────────
    ai_df = df[
        df["request_type"] == "ai_assistant"
    ]

    results["total_ai_interactions"] = len(ai_df)

    results["ai_engagement_rate_%"] = round(
        len(ai_df)
        / total_requests
        * 100,
        2
    )

    # ── Top country ──────────────────────────────────────────────────────────
    country_counts = df["country"].value_counts()

    results["top_country"] = country_counts.index[0]

    results["top_country_requests"] = int(
        country_counts.iloc[0]
    )

    # ── Top converting country ───────────────────────────────────────────────
    if not demo_df.empty:

        top_conv = demo_df["country"].value_counts()

        results["top_converting_country"] = top_conv.index[0]

        results["top_converting_demos"] = int(top_conv.iloc[0])

    else:

        results["top_converting_country"] = "N/A"

        results["top_converting_demos"] = 0

    # ── Campaign engagement ──────────────────────────────────────────────────
    promo_df = df[
        df["request_type"] == "promo_event"
    ]

    results["total_campaign_traffic"] = len(promo_df)

    results["campaign_engagement_rate_%"] = round(
        len(promo_df)
        / total_requests
        * 100,
        2
    )

    # ── High intent users ────────────────────────────────────────────────────
    high_intent = demo_df["ip_address"].unique()

    results["high_intent_users"] = len(high_intent)

    # ── Expansion market scoring ─────────────────────────────────────────────
    market_scores = df.groupby("country").apply(
        lambda x:
        (x["request_type"] == "demo_schedule").sum() * 5 +
        (x["request_type"] == "ai_assistant").sum() * 2 +
        (x["request_type"] == "promo_event").sum() * 1
    ).sort_values(ascending=False)

    results["top_expansion_market"] = market_scores.index[0]

    results["top_expansion_market_score"] = round(
        float(market_scores.iloc[0]),
        2
    )

    # ── Forecast growth (trend slope) ────────────────────────────────────────
    if len(daily_counts) >= 2:

        x = np.arange(len(daily_counts))

        y = daily_counts.values

        slope = np.polyfit(x, y, 1)[0]

        results["forecast_growth_rate"] = round(
            float(slope),
            4
        )

    else:

        results["forecast_growth_rate"] = 0.0

    # ── Output ───────────────────────────────────────────────────────────────
    print("\n✓ KPI computation complete")

    print("\n── KPI SUMMARY ───────────────────────────────")

    for k, v in results.items():

        print(f"{k:<35} {v}")

    return results


# ── RUN PIPELINE (FIXED) ─────────────────────────────────────────────────────
if __name__ == "__main__":

    from geolocation import load_clean_logs

    # IMPORTANT: use cleaned + geo dataset
    df = load_clean_logs("iis_logs_geo.csv")

    run_kpi(df)