import pandas as pd
import geoip2.database


# ── Load cleaned logs ─────────────────────────────────────────────────────────
def load_clean_logs(filepath="iis_logs_clean.csv"):
    df = pd.read_csv(filepath)
    print(f"Loaded {len(df)} clean records from {filepath}")
    return df


# ── Resolve IP address to country ────────────────────────────────────────────
def resolve_country(ip, reader):
    try:
        response = reader.country(ip)
        return response.country.name or "Unknown"
    except Exception:
        return "Unknown"


# ── Enrich dataset with geolocation ──────────────────────────────────────────
def enrich_with_geolocation(df, mmdb_path="GeoLite2-Country.mmdb"):
    print("\nResolving IP addresses using GeoLite2...")

    df.columns = df.columns.str.strip().str.lower()

    if "ip_address" not in df.columns:
        raise KeyError("'ip_address' column not found in dataframe")

    with geoip2.database.Reader(mmdb_path) as reader:
        df["country"] = df["ip_address"].apply(
            lambda ip: resolve_country(ip, reader)
        )

    resolved   = (df["country"] != "Unknown").sum()
    unresolved = (df["country"] == "Unknown").sum()

    print(f"  Resolved:   {resolved} IP addresses")
    print(f"  Unresolved: {unresolved} IP addresses")

    # Remove unresolved rows
    df = df[df["country"] != "Unknown"].reset_index(drop=True)
    print(f"  Removed unresolved rows. Remaining records: {len(df)}")

    print("\nTop resolved countries:")
    print(df["country"].value_counts().head(10).to_string())

    return df


# ── Save geo-enriched dataset ────────────────────────────────────────────────
def save_geo_logs(df, filepath="iis_logs_geo.csv"):
    df.to_csv(filepath, index=False)
    print(f"\nGeo-enriched dataset saved to {filepath}")


# ── Run pipeline ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    df = load_clean_logs("iis_logs_clean.csv")
    df_geo = enrich_with_geolocation(df)
    save_geo_logs(df_geo)