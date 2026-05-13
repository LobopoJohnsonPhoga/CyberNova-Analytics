import requests
import pandas as pd
import time

from datetime import datetime


# ── Configuration ─────────────────────────────────────────────────────────────
API_BASE = "http://127.0.0.1:8000"

BATCH_SIZE = 200

POLL_INTERVAL = 5

MAX_POLLS = None   # Set to an integer to limit polling


# ── Ingestion state ──────────────────────────────────────────────────────────
all_logs = []

offset = 0

poll_count = 0


print(f"Starting real-time ingestion from {API_BASE}")

print(f"Polling every {POLL_INTERVAL} seconds")

print(f"Batch size: {BATCH_SIZE}")

print("─" * 60)


# ── API connection check ─────────────────────────────────────────────────────
def check_api_status():

    try:

        response = requests.get(
            f"{API_BASE}/status",
            timeout=5
        )

        response.raise_for_status()

        info = response.json()

        print(
            f"API online — "
            f"{info['total_records']} records available"
        )

        return True

    except Exception as e:

        print(f"Could not connect to API: {e}")

        print("Make sure api_server.py is running.")

        return False


# ── Fetch logs from API ──────────────────────────────────────────────────────
def fetch_logs(offset, limit):

    response = requests.get(
        f"{API_BASE}/logs",
        params={
            "limit": limit,
            "offset": offset
        },
        timeout=5
    )

    response.raise_for_status()

    return response.json()


# ── Live ingestion loop ──────────────────────────────────────────────────────
def ingest_logs():

    global offset
    global poll_count

    while True:

        try:

            data = fetch_logs(offset, BATCH_SIZE)

            logs = data.get("logs", [])

            # Restart if end reached
            if not logs:

                print(
                    "End of dataset reached — restarting from beginning."
                )

                offset = 0

                time.sleep(POLL_INTERVAL)

                continue

            # Append logs
            all_logs.extend(logs)

            offset += len(logs)

            poll_count += 1

            timestamp = datetime.now().strftime("%H:%M:%S")

            print(
                f"[{timestamp}] "
                f"Poll {poll_count}: "
                f"{len(logs)} records ingested "
                f"| Total: {len(all_logs)}"
            )

            # Live dataframe
            df_live = pd.DataFrame(all_logs)

            # Convert datetime safely
            if "datetime" in df_live.columns:

                df_live["datetime"] = pd.to_datetime(
                    df_live["datetime"],
                    errors="coerce"
                )

            # Stop if poll limit reached
            if MAX_POLLS is not None:

                if poll_count >= MAX_POLLS:

                    print(
                        f"\nReached maximum polls ({MAX_POLLS})."
                    )

                    break

            time.sleep(POLL_INTERVAL)

        except Exception as e:

            print(f"Error during ingestion: {e}")

            break


# ── Final processing ─────────────────────────────────────────────────────────
def finalise_dataset():

    if not all_logs:

        print("\nNo logs were ingested.")

        return

    df_final = pd.DataFrame(all_logs)

    # Standardise columns
    df_final.columns = (
        df_final.columns
        .str.strip()
        .str.lower()
    )

    # Datetime conversion
    if "datetime" in df_final.columns:

        df_final["datetime"] = pd.to_datetime(
            df_final["datetime"],
            errors="coerce"
        )

    # Sort chronologically
    df_final = (
        df_final
        .sort_values("datetime")
        .reset_index(drop=True)
    )

    print("\n── Ingestion Complete ───────────────────────────────")

    print(f"  Total records ingested: {len(df_final)}")

    if "datetime" in df_final.columns:

        print(
            f"  Date range: "
            f"{df_final['datetime'].min()} → "
            f"{df_final['datetime'].max()}"
        )

    if "country" in df_final.columns:

        print(
            f"  Unique countries: "
            f"{df_final['country'].nunique()}"
        )

    if "request_type" in df_final.columns:

        print("\n  Request type breakdown:")

        print(
            df_final["request_type"]
            .value_counts()
            .to_string()
        )

    # Save ingested dataset
    df_final.to_csv(
        "iis_logs_ingested.csv",
        index=False
    )

    print(
        "\nIngested dataset saved to "
        "iis_logs_ingested.csv"
    )


# ── Run pipeline ─────────────────────────────────────────────────────────────
if __name__ == "__main__":

    if check_api_status():

        ingest_logs()

        finalise_dataset()