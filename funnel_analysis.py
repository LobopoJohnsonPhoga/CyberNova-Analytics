"""
CyberNova Analytics Ltd
Funnel Analysis — tracks the visitor journey from website visit
through product engagement to demo scheduling.
"""

import pandas as pd


# ── Funnel stage definitions ─────────────────────────────────────────────────
# Order matters
FUNNEL_STAGES = [

    ("Website Visit", ["general"]),

    ("Product Inquiry", [
        "prototype",
        "promo_event"
    ]),

    ("AI Assistant", [
        "ai_assistant"
    ]),

    ("Demo Scheduled", [
        "demo_schedule"
    ]),
]


# ── Funnel Analysis Function ────────────────────────────────────────────────
def run_funnel(df):

    results = {}

    # Standardise column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
    )

    # Fill missing countries
    if "country" in df.columns:

        df["country"] = (
            df["country"]
            .fillna("Unknown")
        )

    # ── Overall funnel ──────────────────────────────────────────────────────
    funnel_counts = []

    for stage_name, request_types in FUNNEL_STAGES:

        count = df[
            df["request_type"].isin(request_types)
        ].shape[0]

        funnel_counts.append({

            "stage": stage_name,

            "count": count
        })

    funnel_df = pd.DataFrame(funnel_counts)

    # Conversion rate relative to first stage
    funnel_df["conversion_rate_%"] = (

        funnel_df["count"]

        / funnel_df["count"].iloc[0]

        * 100

    ).round(2)

    # Drop-off rate between stages
    funnel_df["drop_off_%"] = (

        (
            1
            -
            funnel_df["count"]
            /
            funnel_df["count"].shift(1)
        )

        * 100

    ).round(2)

    funnel_df["drop_off_%"] = (
        funnel_df["drop_off_%"]
        .fillna(0)
    )

    results["overall_funnel"] = funnel_df

    # ── Funnel by country ───────────────────────────────────────────────────
    country_funnel = []

    for country in df["country"].unique():

        country_df = df[
            df["country"] == country
        ]

        row = {
            "country": country
        }

        for stage_name, request_types in FUNNEL_STAGES:

            count = country_df[
                country_df["request_type"]
                .isin(request_types)
            ].shape[0]

            row[stage_name] = count

        # Country conversion rate
        visits = row["Website Visit"]

        demos = row["Demo Scheduled"]

        if visits > 0:

            conversion = (
                demos / visits
            ) * 100

        else:

            conversion = 0

        row["conversion_rate_%"] = round(
            conversion,
            2
        )

        country_funnel.append(row)

    country_funnel_df = pd.DataFrame(
        country_funnel
    )

    country_funnel_df = (
        country_funnel_df
        .sort_values(
            "conversion_rate_%",
            ascending=False
        )
        .reset_index(drop=True)
    )

    results["funnel_by_country"] = (
        country_funnel_df
    )

    # ── High-intent users ───────────────────────────────────────────────────
    high_intent = df[
        df["request_type"] == "demo_schedule"
    ]["ip_address"].unique()

    results["high_intent_count"] = len(
        high_intent
    )

    # ── Console summary ─────────────────────────────────────────────────────
    print("\n✓ Funnel analysis complete")

    print("\n── Overall Funnel ─────────────────────────────")

    print(
        results["overall_funnel"]
        .to_string(index=False)
    )

    print(
        "\n── Funnel by Country (Top 5) ─────────────────"
    )

    print(
        results["funnel_by_country"]
        .head(5)
        .to_string(index=False)
    )

    print(
        "\n── High Intent Users ─────────────────────────"
    )

    print(
        f"  Unique IPs reaching demo stage: "
        f"{results['high_intent_count']}"
    )

    return results


# ── Run Pipeline ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    from geolocation import (
        load_clean_logs,
        enrich_with_geolocation
    )

    # Load cleaned IIS logs
    df = load_clean_logs(
        "iis_logs_clean.csv"
    )

    # Add country geolocation
    df = enrich_with_geolocation(df)

    # Run funnel analysis
    run_funnel(df)