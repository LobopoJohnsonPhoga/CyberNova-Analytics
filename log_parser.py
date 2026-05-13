import pandas as pd

# ── Load the log file ─────────────────────────────────────────────────────────
def load_logs(filepath="iis_web_logs.csv"):
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} records from {filepath}")
    return df


# ── Parse and validate logs ───────────────────────────────────────────────────
def parse_logs(df):

    # Standardise column names
    df.columns = df.columns.str.strip().str.lower()

    # Combine date and time into datetime column
    df["datetime"] = pd.to_datetime(
        df["date"] + " " + df["time"],
        errors="coerce"
    )

    # Remove invalid datetime rows
    invalid_dt = df["datetime"].isna().sum()
    if invalid_dt > 0:
        print(f"  Dropped {invalid_dt} rows with invalid datetime")

    df = df.dropna(subset=["datetime"])

    # Validate IP addresses
    ip_pattern = r"^\d{1,3}(\.\d{1,3}){3}$"

    invalid_ip = ~df["ip_address"].astype(str).str.match(ip_pattern)

    if invalid_ip.sum() > 0:
        print(f"  Dropped {invalid_ip.sum()} rows with invalid IP addresses")

    df = df[~invalid_ip]

    # Validate status codes
    df["status_code"] = pd.to_numeric(
        df["status_code"],
        errors="coerce"
    )

    invalid_status = df["status_code"].isna().sum()

    if invalid_status > 0:
        print(f"  Dropped {invalid_status} rows with invalid status codes")

    df = df.dropna(subset=["status_code"])

    df["status_code"] = df["status_code"].astype(int)

    # Standardise text fields
    df["method"] = df["method"].astype(str).str.upper().str.strip()

    df["url"] = df["url"].astype(str).str.lower().str.strip()

    df["request_type"] = (
        df["request_type"]
        .astype(str)
        .str.lower()
        .str.strip()
    )

    # Remove duplicate rows
    duplicates = df.duplicated().sum()

    if duplicates > 0:
        print(f"  Dropped {duplicates} duplicate rows")

    df = df.drop_duplicates()

    # Drop original date/time columns
    df = df.drop(columns=["date", "time"])

    # Reorder columns
    df = df[
        [
            "datetime",
            "ip_address",
            "method",
            "url",
            "request_type",
            "status_code"
        ]
    ]

    # Sort chronologically
    df = df.sort_values("datetime").reset_index(drop=True)

    print(
        f"  Date range: {df['datetime'].min()} → "
        f"{df['datetime'].max()}"
    )

    print(f"  Parsed successfully — {len(df)} clean records remaining")

    return df


# ── Summary report ────────────────────────────────────────────────────────────
def summarise_logs(df):

    print("\n── Log Summary ──────────────────────────────────────────")

    print(f"  Total records: {len(df)}")

    print(f"  Unique IPs: {df['ip_address'].nunique()}")

    # Request type breakdown
    print("\n  Request type breakdown:")

    rt_counts = df["request_type"].value_counts()

    for rt, count in rt_counts.items():

        pct = round((count / len(df)) * 100, 1)

        print(f"    {rt:<20} {count:>5} ({pct}%)")

    # Status code breakdown
    print("\n  Status code breakdown:")

    sc_counts = df["status_code"].value_counts().sort_index()

    for sc, count in sc_counts.items():

        pct = round((count / len(df)) * 100, 1)

        print(f"    {sc:<5} {count:>5} ({pct}%)")

    # Top URLs
    print("\n  Top 5 most requested URLs:")

    top_urls = df["url"].value_counts().head(5)

    for url, count in top_urls.items():

        pct = round((count / len(df)) * 100, 1)

        print(f"    {url:<35} {count:>5} ({pct}%)")


# ── Run pipeline ──────────────────────────────────────────────────────────────
if __name__ == "__main__":

    # Load raw IIS logs
    df_raw = load_logs("iis_web_logs.csv")

    # Clean and parse logs
    df_clean = parse_logs(df_raw)

    # Display summary statistics
    summarise_logs(df_clean)

    # Save cleaned dataset
    df_clean.to_csv("iis_logs_clean.csv", index=False)

    print("\nClean log file saved to iis_logs_clean.csv")