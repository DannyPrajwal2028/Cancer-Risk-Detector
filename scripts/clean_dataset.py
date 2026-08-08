"""
Cleaning pipeline for the lung cancer survey dataset.
Fixes applied (see README_cleaning_log.md for full rationale):
  1. Strip whitespace from column names (e.g. 'FATIGUE ' -> 'FATIGUE')
  2. Standardize column names to snake_case
  3. Explicit, deterministic label encoding (no factorize() footgun)
     - Binary features: 1/2 -> 0/1  (0 = No, 1 = Yes)
     - GENDER: M/F -> 1/0
     - LUNG_CANCER: YES/NO -> 1/0
  4. Drop exact duplicate rows (leakage risk in a 309-row dataset)
  5. Report class imbalance (not fixed by resampling here -- handled at
     training time via class weights, so no synthetic rows are invented)
"""

import pandas as pd

RAW_PATH = "survey lung cancer.csv"
CLEAN_PATH = "lung_cancer_cleaned.csv"

df = pd.read_csv(RAW_PATH)
n_raw = len(df)

# 1 & 2: clean + standardize column names
df.columns = (
    df.columns.str.strip()
    .str.upper()
    .str.replace(" ", "_")
)

# 3: explicit deterministic encoding
df["GENDER"] = df["GENDER"].map({"M": 1, "F": 0})
df["LUNG_CANCER"] = df["LUNG_CANCER"].map({"YES": 1, "NO": 0})

binary_symptom_cols = [
    c for c in df.columns if c not in ("GENDER", "AGE", "LUNG_CANCER")
]
for c in binary_symptom_cols:
    df[c] = df[c].map({1: 0, 2: 1})  # 1=No->0, 2=Yes->1

assert df.isnull().sum().sum() == 0, "Encoding introduced unexpected nulls -- check mappings"

# 4: drop exact duplicates
n_before_dedup = len(df)
df = df.drop_duplicates().reset_index(drop=True)
n_after_dedup = len(df)
n_dupes_removed = n_before_dedup - n_after_dedup

# 5: report imbalance (do NOT resample here -- keep raw counts, handle at training time)
class_counts = df["LUNG_CANCER"].value_counts()
class_pct = df["LUNG_CANCER"].value_counts(normalize=True) * 100

df.to_csv(CLEAN_PATH, index=False)

print(f"Raw rows:              {n_raw}")
print(f"Duplicate rows removed: {n_dupes_removed}")
print(f"Final rows:             {n_after_dedup}")
print()
print("Final columns:", list(df.columns))
print()
print("Class balance (1=cancer, 0=no cancer):")
for cls in class_counts.index:
    print(f"  {cls}: {class_counts[cls]} ({class_pct[cls]:.1f}%)")
print()
print(f"Saved cleaned dataset -> {CLEAN_PATH}")
