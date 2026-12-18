import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

datasets = {}
summary = []

# Load and inspect all 10 datasets
for i in range(1, 11):
    files = list(RAW_DIR.glob(f"{i:02d}_*.csv"))

    if len(files) != 1:
        raise ValueError(
            f"Expected one CSV for dataset {i}"
        )

    file = files[0]
    df = pd.read_csv(file)
    datasets[i] = df

    print("\n" + "=" * 60)
    print("Dataset:", file.name)
    print("Shape:", df.shape)

    print("\nData Types:")
    print(df.dtypes)

    print("\nFirst 5 Rows:")
    print(df.head())

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    summary.append(
        f"{file.name}: "
        f"{len(df)} rows, "
        f"{len(df.columns)} columns, "
        f"{df.isnull().sum().sum()} missing values, "
        f"{df.duplicated().sum()} duplicates"
    )

# Explore fund master
fund_master = datasets[1]
nav_history = datasets[2]

print("\nFUND MASTER EXPLORATION")

columns = [
    "fund_house",
    "category",
    "sub_category",
    "risk_category"
]

for column in columns:
    print(f"\n{column}:")
    print(fund_master[column].unique())
    summary.append(
        f"{column}: {fund_master[column].nunique()} unique values"
    )

# Validate AMFI codes
master_codes = set(fund_master["amfi_code"])
nav_codes = set(nav_history["amfi_code"])

missing_codes = master_codes - nav_codes
extra_codes = nav_codes - master_codes

print("\nAMFI CODE VALIDATION")
print("Fund master codes:", len(master_codes))
print("NAV history codes:", len(nav_codes))
print("Missing codes:", missing_codes)
print("Extra codes:", extra_codes)

summary.append(f"Missing AMFI codes: {missing_codes}")
summary.append(f"Extra AMFI codes: {extra_codes}")

if not missing_codes:
    print("PASS: All fund master codes exist in NAV history.")
    summary.append("AMFI validation: PASSED")
else:
    summary.append("AMFI validation: FAILED")

# Additional NAV quality checks
duplicates = nav_history.duplicated(
    ["amfi_code", "date"]
).sum()

invalid_nav = (nav_history["nav"] <= 0).sum()

summary.append(f"Duplicate NAV keys: {duplicates}")
summary.append(f"Non-positive NAV values: {invalid_nav}")

# Save data quality report
report = REPORT_DIR / "data_quality_summary.txt"

report.write_text(
    "DAY 1 - DATA QUALITY SUMMARY\n\n"
    + "\n".join(summary),
    encoding="utf-8"
)

print("\nData ingestion completed.")
print("Report saved:", report)
