import pandas as pd
import random
from datetime import datetime, timedelta

# ── Request type URL pools ────────────────────────────────────────────────────
urls = {
    "job_placement":   ["/jobs.php", "/job-listings.php", "/apply.php"],
    "demo_schedule":   ["/scheduledemo.php", "/book-demo.php", "/demo.php"],
    "ai_assistant":    ["/ai-assistant.php", "/virtual-assistant.php", "/chatbot.php"],
    "prototype":       ["/prototype.php", "/prototyping.php", "/rapid-prototype.php"],
    "promo_event":     ["/events.php", "/event.php", "/promotions.php"],
    "general":         ["/index.html", "/about.html", "/contact.php",
                        "/images/events.jpg", "/images/logo.png", "/services.php"]
}

# ── IP address pools by country ───────────────────────────────────────────────
SA_IP_PREFIXES = [
    # Botswana
    "197.188", "41.77", "196.50",
    # South Africa
    "196.25", "41.0", "41.84", "196.10", "154.0",
    # Zimbabwe
    "41.175", "41.204",
    # Zambia
    "41.72", "165.56", "196.32",
    # Namibia
    "41.63", "196.46",
    # Mozambique
    "41.221", "102.64",
    # Malawi
    "41.190", "196.192",
    # Lesotho
    "196.26", "41.215",
    # Eswatini
    "196.28", "41.242",
]

# ── Status code weights ───────────────────────────────────────────────────────
status_codes = [200, 200, 200, 200, 304, 304, 404, 500]

# ── Request type weights (realistic distribution) ─────────────────────────────
request_types = (
    ["job_placement"]  * 12 +
    ["demo_schedule"]  * 15 +
    ["ai_assistant"]   * 18 +
    ["prototype"]      * 10 +
    ["promo_event"]    * 10 +
    ["general"]        * 35
)

# ── Generate logs ─────────────────────────────────────────────────────────────
def generate_logs(n=10000):
    start_date = datetime(2026, 1, 1, 0, 0, 0)
    records = []

    for _ in range(n):
        # Random timestamp within Jan–Mar 2026
        offset = timedelta(
            days=random.randint(0, 89),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )
        timestamp = (start_date + offset).strftime("%H:%M:%S")
        date      = (start_date + offset).strftime("%Y-%m-%d")

        # IP
        prefix = random.choice(SA_IP_PREFIXES)
        ip = f"{prefix}.{random.randint(0, 254)}.{random.randint(1, 254)}"

        # Request
        req_type  = random.choice(request_types)
        url       = random.choice(urls[req_type])
        method    = "GET"
        status    = random.choice(status_codes)

        records.append({
            "date":         date,
            "time":         timestamp,
            "ip_address":   ip,
            "method":       method,
            "url":          url,
            "request_type": req_type,
            "status_code":  status
        })

    df = pd.DataFrame(records)
    df = df.sort_values(["date", "time"]).reset_index(drop=True)
    return df

# ── Run and export ────────────────────────────────────────────────────────────
df = generate_logs(10000)
df.to_csv("iis_web_logs.csv", index=False)

print(f"Generated {len(df)} log entries")
print(f"\nRequest type distribution:")
print(df["request_type"].value_counts())
print(f"\nStatus code distribution:")
print(df["status_code"].value_counts())
print(f"\nSample records:")
print(df.head(5).to_string())