"""
CyberNova Analytics Ltd
Predictive Analytics — forecasts traffic, engagement, and conversions
using time-series regression.
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression


# ── BUILD TIME SERIES ────────────────────────────────────────────────────────
def _build_daily_series(df, filter_type=None, filter_country=None):

    data = df.copy()

    # Standardise columns
    data.columns = data.columns.str.lower()

    # Ensure datetime exists
    data["datetime"] = pd.to_datetime(
        data["datetime"],
        errors="coerce"
    )

    # Filters
    if filter_type:
        data = data[
            data["request_type"] == filter_type
        ]

    if filter_country:
        data = data[
            data["country"] == filter_country
        ]

    # Build daily aggregation
    daily = (
        data.groupby(data["datetime"].dt.date)
        .size()
        .reset_index(name="count")
        .rename(columns={"datetime": "date"})
    )

    daily["date"] = pd.to_datetime(daily["date"])

    daily["day_index"] = (
        daily["date"] - daily["date"].min()
    ).dt.days

    return daily


# ── FORECAST FUNCTION ───────────────────────────────────────────────────────
def _forecast(daily, days_ahead=30):

    if daily is None or len(daily) < 2:
        return None

    model = LinearRegression()

    model.fit(
        daily[["day_index"]],
        daily["count"]
    )

    last_day = daily["day_index"].max()

    future_idx = np.arange(
        last_day + 1,
        last_day + days_ahead + 1
    ).reshape(-1, 1)

    future_dates = pd.date_range(
        start=daily["date"].max() + pd.Timedelta(days=1),
        periods=days_ahead
    )

    predictions = model.predict(future_idx)

    predictions = np.maximum(predictions, 0)

    return pd.DataFrame({

        "date": future_dates,

        "predicted": np.round(
            predictions
        ).astype(int)

    })


# ── MAIN FUNCTION ───────────────────────────────────────────────────────────
def run_predictive(df, days_ahead=30):

    results = {}

    # ── Traffic forecast ────────────────────────────────────────────────────
    traffic = _build_daily_series(df)

    results["traffic_forecast"] = _forecast(
        traffic,
        days_ahead
    )

    # ── AI forecast ─────────────────────────────────────────────────────────
    ai = _build_daily_series(
        df,
        filter_type="ai_assistant"
    )

    results["ai_forecast"] = _forecast(
        ai,
        days_ahead
    )

    # ── Demo forecast ───────────────────────────────────────────────────────
    demo = _build_daily_series(
        df,
        filter_type="demo_schedule"
    )

    results["demo_forecast"] = _forecast(
        demo,
        days_ahead
    )

    # ── Market forecasts ────────────────────────────────────────────────────
    market_forecasts = {}

    for country in df["country"].unique():

        series = _build_daily_series(
            df,
            filter_type="demo_schedule",
            filter_country=country
        )

        forecast = _forecast(
            series,
            days_ahead
        )

        if forecast is not None:

            market_forecasts[country] = forecast

    results["market_forecasts"] = market_forecasts

    # ── Output ──────────────────────────────────────────────────────────────
    print("\n✓ Predictive analytics complete")

    print("\n── Traffic Forecast (7 days) ─────────────")

    if results["traffic_forecast"] is not None:

        print(
            results["traffic_forecast"]
            .head(7)
            .to_string(index=False)
        )

    print("\n── Demo Forecast (7 days) ────────────────")

    if results["demo_forecast"] is not None:

        print(
            results["demo_forecast"]
            .head(7)
            .to_string(index=False)
        )

    print(
        f"\n── Market forecasts generated: "
        f"{len(market_forecasts)} countries"
    )

    return results


# ── RUN PIPELINE ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    from geolocation import load_clean_logs

    df = load_clean_logs("iis_logs_geo.csv")

    run_predictive(df)