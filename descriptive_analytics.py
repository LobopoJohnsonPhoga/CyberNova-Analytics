"""
CyberNova Analytics Ltd
Descriptive Analytics — traffic patterns, request distribution,
engagement summaries, and status analysis.
"""

import pandas as pd


# ── MAIN FUNCTION ─────────────────────────────────────────────────────────────
def run_descriptive(df):

    results = {}

    # Standardise columns
    df.columns = df.columns.str.strip().str.lower()

    # Ensure datetime exists
    if "datetime" not in df.columns:
        raise KeyError("Missing datetime column. Run preprocessing first.")

    df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")

    # Create derived time features
    df["date"] = df["datetime"].dt.date
    df["hour"] = df["datetime"].dt.hour

    # ── Traffic by date ───────────────────────────────────────────────────────
    results["traffic_by_date"] = (
        df.groupby("date")
        .size()
        .reset_index(name="count")
    )

    # ── Traffic by hour ───────────────────────────────────────────────────────
    results["traffic_by_hour"] = (
        df.groupby("hour")
        .size()
        .reset_index(name="count")
        .sort_values("hour")
    )

    # ── Requests by country ───────────────────────────────────────────────────
    results["requests_by_country"] = (
        df["country"]
        .value_counts()
        .rename_axis("country")
        .reset_index(name="count")
    )

    # ── Request type distribution ─────────────────────────────────────────────
    results["requests_by_type"] = (
        df["request_type"]
        .value_counts()
        .rename_axis("request_type")
        .reset_index(name="count")
    )

    # ── Product / engagement interest ─────────────────────────────────────────
    key_types = [
        "demo_schedule",
        "ai_assistant",
        "promo_event",
        "prototype",
        "job_placement"
    ]

    results["product_interest"] = (
        df[
            df["request_type"].isin(key_types)
        ]
        .groupby(["country", "request_type"])
        .size()
        .reset_index(name="count")
    )

    results["status_distribution"] = (
        df["status_code"]
        .value_counts()
        .rename_axis("status_code")
        .reset_index(name="count")
    )

    # ── Descriptive statistics ───────────────────────────────────────────────
    hourly_counts = df.groupby("hour").size()

    country_counts = df["country"].value_counts()

    type_counts = df["request_type"].value_counts()

    results["descriptive_stats"] = pd.DataFrame({

        "metric": [
            "Requests by Hour",
            "Requests by Country",
            "Requests by Type"
        ],

        "mean": [
            hourly_counts.mean(),
            country_counts.mean(),
            type_counts.mean()
        ],

        "std": [
            hourly_counts.std(),
            country_counts.std(),
            type_counts.std()
        ],

        "min": [
            hourly_counts.min(),
            country_counts.min(),
            type_counts.min()
        ],

        "max": [
            hourly_counts.max(),
            country_counts.max(),
            type_counts.max()
        ],

    }).round(2)

    # ── Output ───────────────────────────────────────────────────────────────
    print("\n✓ Descriptive analytics complete")

    print("\n── Traffic by Date (Sample) ───────────────")

    print(
        results["traffic_by_date"]
        .head(5)
        .to_string(index=False)
    )

    print("\n── Request Type Distribution ─────────────")

    print(
        results["requests_by_type"]
        .to_string(index=False)
    )

    print("\n── Descriptive Statistics ────────────────")

    print(
        results["descriptive_stats"]
        .to_string(index=False)
    )

    return results


# ── RUN PIPELINE ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    from geolocation import load_clean_logs

    df = load_clean_logs("iis_logs_geo.csv")

    run_descriptive(df)