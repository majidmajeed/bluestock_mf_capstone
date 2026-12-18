
import requests
import pandas as pd
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"

RAW_DIR.mkdir(parents=True, exist_ok=True)

schemes = {
    125497: "HDFC Top 100",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip"
}

failed = []

for code, name in schemes.items():

    output = RAW_DIR / f"live_nav_{code}.csv"

    if output.exists():
        print(f"SKIPPED: {name} - File already exists")
        continue

    for attempt in range(1, 4):

        try:
            url = f"https://api.mfapi.in/mf/{code}"

            response = requests.get(url, timeout=60)
            response.raise_for_status()

            result = response.json()

            df = pd.DataFrame(result["data"])

            if df.empty:
                raise ValueError("No NAV data returned")

            df["date"] = pd.to_datetime(
                df["date"], format="%d-%m-%Y"
            )

            df["nav"] = pd.to_numeric(
                df["nav"], errors="raise"
            )

            df["amfi_code"] = code
            df["scheme_name"] = result["meta"]["scheme_name"]

            df = df.sort_values("date")
            df.to_csv(output, index=False)

            print(f"\nSUCCESS: {name}")
            print("Actual scheme:", result["meta"]["scheme_name"])
            print("Records:", len(df))
            print("Saved:", output.name)

            break

        except Exception as e:
            print(f"Attempt {attempt}/3 failed for {code}: {e}")

            if attempt == 3:
                failed.append(code)
            else:
                time.sleep(5)

    time.sleep(2)

print("\n========== DOWNLOAD SUMMARY ==========")

for code in schemes:
    file = RAW_DIR / f"live_nav_{code}.csv"

    if file.exists():
        print(f"AVAILABLE: {file.name}")
    else:
        print(f"MISSING: {file.name}")

if failed:
    raise SystemExit(f"Failed codes: {failed}")

print("\nAll six NAV files are available.")
