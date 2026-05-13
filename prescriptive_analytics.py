"""
CyberNova Analytics Ltd
Prescriptive Analytics — recommends high-potential expansion markets
based on traffic, engagement, conversion, and growth indicators.
"""

import pandas as pd
import numpy as np


# ── Prescriptive Analytics Function ──────────────────────────────────────────
def run_prescriptive(df):

    results = {}

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower()

    # Fill missing countries
    df["country"] = df["country"].fillna("Unknown")

    # ── Market scoring ───────────────────────────────────────────────────────
    total_requests = (
        df.groupby("country")
        .size()
        .rename("total_requests")
    )

    demo_requests = (
        df[df["request_type"] == "demo_schedule"]
        .groupby("country")
        .size()
        .rename("demo_requests")
    )

    ai_engagement = (
        df[df["request_type"] == "ai_assistant"]
        .groupby("country")
        .size()
        .rename("ai_engagement")
    )

    promo_engagement = (
        df[df["request_type"] == "promo_event"]
        .groupby("country")
        .size()
        .rename("promo_engagement")
    )

    # Combine metrics
    market_df = pd.concat(
        [
            total_requests,
            demo_requests,
            ai_engagement,
            promo_engagement
        ],
        axis=1
    ).fillna(0)

    # ── Normalisation ────────────────────────────────────────────────────────
    for col in market_df.columns:

        min_val = market_df[col].min()

        max_val = market_df[col].max()

        if max_val > min_val:

            market_df[col + "_score"] = (
                (market_df[col] - min_val)
                / (max_val - min_val)
            )

        else:

            market_df[col + "_score"] = 0

    # ── Weighted opportunity score ──────────────────────────────────────────
    market_df["opportunity_score"] = (

        market_df["total_requests_score"] * 0.20 +

        market_df["demo_requests_score"] * 0.35 +

        market_df["ai_engagement_score"] * 0.25 +

        market_df["promo_engagement_score"] * 0.20

    ).round(3)

    # Sort highest opportunity first
    market_df = (
        market_df
        .sort_values(
            "opportunity_score",
            ascending=False
        )
        .reset_index()
    )

    # Store results
    results["market_scores"] = market_df[
        [
            "country",
            "total_requests",
            "demo_requests",
            "ai_engagement",
            "promo_engagement",
            "opportunity_score"
        ]
    ]

    # ── Strategic recommendations ───────────────────────────────────────────
    recommendations = []

    for _, row in market_df.iterrows():

        country = row["country"]

        score = row["opportunity_score"]

        demos = row["demo_requests"]

        ai = row["ai_engagement"]

        if score >= 0.75:

            recommendations.append({

                "country": country,

                "priority": "High",

                "recommendation":
                    f"Prioritise immediate sales outreach in "
                    f"{country}. Strong conversion signals with "
                    f"{int(demos)} demo requests."

            })

        elif score >= 0.50:

            recommendations.append({

                "country": country,

                "priority": "Medium",

                "recommendation":
                    f"Increase marketing campaigns in "
                    f"{country}. Growing engagement with "
                    f"{int(ai)} AI assistant interactions."

            })

        elif score >= 0.25:

            recommendations.append({

                "country": country,

                "priority": "Low",

                "recommendation":
                    f"Monitor {country} for emerging opportunities. "
                    f"Early-stage interest detected."

            })

    # Prevent empty dataframe issues
    if recommendations:

        results["recommendations"] = pd.DataFrame(
            recommendations
        )

    else:

        results["recommendations"] = pd.DataFrame(
            columns=[
                "country",
                "priority",
                "recommendation"
            ]
        )

    # ── Console summary ─────────────────────────────────────────────────────
    print("\n✓ Prescriptive analytics complete")

    print("\n── Market Opportunity Scores ─────────────────────")

    print(
        results["market_scores"]
        .to_string(index=False)
    )

    print("\n── Strategic Recommendations ─────────────────────")

    print(
        results["recommendations"]
        .to_string(index=False)
    )

    return results


# ── Run Pipeline ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    from geolocation import (
        load_clean_logs,
        enrich_with_geolocation
    )

    # Load cleaned dataset
    df = load_clean_logs("iis_logs_clean.csv")

    # Enrich with country geolocation
    df = enrich_with_geolocation(df)

    # Run prescriptive analytics
    run_prescriptive(df)