"""
CyberNova Analytics Ltd
FastAPI Server — serves logs and analytics to the dashboard.
"""

import pandas as pd
import uvicorn

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from descriptive_analytics import run_descriptive
from predictive_analytics import run_predictive
from prescriptive_analytics import run_prescriptive
from funnel_analysis import run_funnel
from roi_analysis import run_roi
from kpi import run_kpi


# ── FASTAPI APP ──────────────────────────────────────────────────────────────
app = FastAPI(
    title="CyberNova Analytics API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── GLOBAL STATE ─────────────────────────────────────────────────────────────
analytics = {}

df = pd.DataFrame()


# ── LOAD DATA ────────────────────────────────────────────────────────────────
def load_data():

    global df

    try:

        df = pd.read_csv(
            "iis_logs_geo.csv"
        )

        # Standardise columns
        df.columns = (
            df.columns
            .str.strip()
            .str.lower()
        )

        # Ensure datetime exists
        if "datetime" not in df.columns:
            raise KeyError(
                "datetime column missing"
            )

        df["datetime"] = pd.to_datetime(
            df["datetime"],
            errors="coerce"
        )

        df = (
            df
            .sort_values("datetime")
            .reset_index(drop=True)
        )

        print(
            f"✓ Loaded {len(df)} records"
        )

    except Exception as e:

        print(
            f"✗ Error loading dataset: {e}"
        )

        df = pd.DataFrame()


# ── RUN ANALYTICS ───────────────────────────────────────────────────────────
def run_analytics():

    global analytics

    if df.empty:

        print(
            "✗ No data available for analytics"
        )

        analytics = {}

        return

    print("Running analytics...")

    analytics = {

        "kpi":
            run_kpi(df),

        "descriptive":
            run_descriptive(df),

        "predictive":
            run_predictive(df),

        "prescriptive":
            run_prescriptive(df),

        "funnel":
            run_funnel(df),

        "roi":
            run_roi(df),

    }

    print("✓ Analytics ready")


# ── DATAFRAME SERIALISER ────────────────────────────────────────────────────
def df_to_json(obj):

    if isinstance(obj, pd.DataFrame):

        return obj.to_dict(
            orient="records"
        )

    elif isinstance(obj, dict):

        return {
            k: df_to_json(v)
            for k, v in obj.items()
        }

    elif isinstance(
        obj,
        (
            int,
            float,
            str,
            bool
        )
    ) or obj is None:

        return obj

    else:

        return str(obj)


# ── STARTUP PIPELINE ────────────────────────────────────────────────────────
load_data()

run_analytics()


# ── STATUS ENDPOINT ─────────────────────────────────────────────────────────
@app.get("/status")
def status():

    return {

        "status":
            "online",

        "total_records":
            len(df),

        "last_refreshed":
            str(df["datetime"].max())
            if not df.empty
            else "N/A"

    }


# ── LOG ENDPOINTS ───────────────────────────────────────────────────────────
@app.get("/logs")
def get_logs(

    limit: int = Query(default=20),

    offset: int = Query(default=0)

):

    batch = df.iloc[
        offset:offset + limit
    ]

    return {

        "total_records":
            len(df),

        "offset":
            offset,

        "limit":
            limit,

        "logs":
            batch.to_dict(
                orient="records"
            )

    }


@app.get("/logs/latest")
def get_latest(

    n: int = Query(default=10)

):

    latest = df.tail(n)

    return {

        "count":
            len(latest),

        "logs":
            latest.to_dict(
                orient="records"
            )

    }


# ── REFRESH ENDPOINT ────────────────────────────────────────────────────────
@app.post("/refresh")
def refresh():

    try:

        load_data()

        run_analytics()

        return {

            "status":
                "refreshed",

            "total_records":
                len(df)

        }

    except Exception as e:

        return {

            "status":
                "error",

            "detail":
                str(e)

        }


# ── ANALYTICS ENDPOINTS ─────────────────────────────────────────────────────
@app.get("/analytics/kpi")
def get_kpi():

    return df_to_json(
        analytics.get("kpi", {})
    )


@app.get("/analytics/descriptive")
def get_descriptive():

    return df_to_json(
        analytics.get("descriptive", {})
    )


@app.get("/analytics/predictive")
def get_predictive():

    return df_to_json(
        analytics.get("predictive", {})
    )


@app.get("/analytics/prescriptive")
def get_prescriptive():

    return df_to_json(
        analytics.get("prescriptive", {})
    )


@app.get("/analytics/funnel")
def get_funnel():

    return df_to_json(
        analytics.get("funnel", {})
    )


@app.get("/analytics/roi")
def get_roi():

    return df_to_json(
        analytics.get("roi", {})
    )


# ── RUN SERVER ──────────────────────────────────────────────────────────────
if __name__ == "__main__":

    uvicorn.run(
        "api_server:app",
        host="127.0.0.1",
        port=8000,
        reload=False
    )