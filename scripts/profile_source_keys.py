
from pathlib import Path

import pandas as pd


SOURCE = Path.home() / "Downloads"

paths = list(SOURCE.rglob("menu.csv"))

if len(paths) != 1:
    raise ValueError(
        f"Expected one menu.csv file, found: {paths}"
    )

df = pd.read_csv(paths[0], dtype=str)

df.columns = df.columns.str.strip().str.lower()

print("=" * 60)
print("MENU DATASET - PRIMARY KEY PROFILING")
print("=" * 60)

print(f"\nSource file: {paths[0]}")
print(f"Total records: {len(df):,}")

print("\nFirst 10 records:")
print(df.head(10).to_string(index=False))

candidate_keys = [
    ["menu_id"],
    ["r_id"],
    ["f_id"],
    ["menu_id", "r_id"],
    ["menu_id", "f_id"],
    ["r_id", "f_id"],
    ["menu_id", "r_id", "f_id"],
]

print("\nCandidate key analysis:")

for keys in candidate_keys:
    values = df[keys].apply(lambda col: col.str.strip())

    missing = (
        values.isna() | values.eq("")
    ).any(axis=1).sum()

    duplicates = values.duplicated().sum()

    print(f"\nColumns: {keys}")
    print(f"Duplicate records: {duplicates:,}")
    print(f"Missing keys: {missing:,}")
    print(
        f"Valid unique key: "
        f"{duplicates == 0 and missing == 0}"
    )

print("\nExact duplicate rows:")
print(f"{df.duplicated().sum():,}")

print("\nSample repeated menu IDs:")
print(
    df[df.duplicated(
        subset=["menu_id"],
        keep=False
    )].head(15).to_string(index=False)
)

print("\nDATA PROFILING COMPLETED")
print("=" * 60)
