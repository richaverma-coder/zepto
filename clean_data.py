from pathlib import Path
import numpy as np
import pandas as pd

RAW_PATH = Path("data/raw_daily_sales.csv")
OUT_PATH = Path("data/clean_daily_sales.csv")

df = pd.read_csv(RAW_PATH)
initial_rows = len(df)

# 1. Normalize common column name variations
rename_map = {}
for col in df.columns:
    c = col.strip().lower()
    if c in {"dt", "order_date", "sales_date", "day"}:
        rename_map[col] = "date"
    elif c in {"sku", "item_id", "product_id", "sku_code"}:
        rename_map[col] = "sku_id"
    elif c in {"qty", "quantity", "units_sold", "demand"}:
        rename_map[col] = "units"
    elif c in {"unit_price", "mrp", "selling_price"}:
        rename_map[col] = "price"
    else:
        rename_map[col] = c

df = df.rename(columns=rename_map)

log = {
    "initial_rows": initial_rows,
    "exact_duplicates_dropped": 0,
    "invalid_dates_dropped": 0,
    "missing_key_ids_dropped": 0,
    "negative_units_dropped": 0,
    "missing_units_imputed": 0,
    "outlier_units_flagged_or_capped": 0,
    "invalid_price_flagged_or_cleaned": 0,
}

# 2. Drop exact duplicates
before = len(df)
df = df.drop_duplicates()
log["exact_duplicates_dropped"] = before - len(df)

# 3. Parse dates & drop invalid ones
if "date" in df.columns:
    parsed_date = pd.to_datetime(df["date"], errors="coerce")
    invalid_mask = parsed_date.isna()
    log["invalid_dates_dropped"] = int(invalid_mask.sum())
    df = df.loc[~invalid_mask].copy()
    df["date"] = parsed_date.loc[~invalid_mask].dt.strftime("%Y-%m-%d")

# 4. Drop rows missing core identifiers (if present)
key_cols = [c for c in ["sku_id", "date"] if c in df.columns]
if key_cols:
    before = len(df)
    df = df.dropna(subset=key_cols)
    log["missing_key_ids_dropped"] = before - len(df)

# 5. Clean units: drop negative, impute missing with per-SKU median (fallback global), flag/cap extreme outliers
if "units" in df.columns:
    df["units"] = pd.to_numeric(df["units"], errors="coerce")

    neg_mask = df["units"] < 0
    log["negative_units_dropped"] = int(neg_mask.sum())
    df = df.loc[~neg_mask].copy()

    missing_units_mask = df["units"].isna()
    log["missing_units_imputed"] = int(missing_units_mask.sum())
    if "sku_id" in df.columns:
        sku_medians = df.groupby("sku_id")["units"].transform("median")
        df.loc[missing_units_mask, "units"] = sku_medians.loc[missing_units_mask]
    global_median = df["units"].median()
    df["units"] = df["units"].fillna(global_median if pd.notna(global_median) else 0)

    # Flag top 0.5% / > 99.5th percentile per SKU (or overall) as outlier without silently deleting history
    df["is_unit_outlier"] = False
    if len(df) > 0:
        if "sku_id" in df.columns:
            p995 = df.groupby("sku_id")["units"].transform(lambda s: np.nanpercentile(s, 99.5) if len(s) >= 10 else np.inf)
        else:
            p995 = np.nanpercentile(df["units"], 99.5)
        outlier_mask = df["units"] > p995
        log["outlier_units_flagged_or_capped"] = int(outlier_mask.sum())
        df.loc[outlier_mask, "is_unit_outlier"] = True

# 6. Clean price (if present): flag <= 0 or NaN, fill missing with SKU median
if "price" in df.columns:
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    bad_price_mask = df["price"].isna() | (df["price"] <= 0)
    log["invalid_price_flagged_or_cleaned"] = int(bad_price_mask.sum())
    df["is_price_anomaly"] = bad_price_mask
    if "sku_id" in df.columns:
        valid_sku_median = df.loc[df["price"] > 0].groupby("sku_id")["price"].transform("median")
        df.loc[bad_price_mask, "price"] = valid_sku_median.reindex(df.index)[bad_price_mask]
    df["price"] = df["price"].fillna(df["price"].median())

# 7. Save cleaned dataset
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(OUT_PATH, index=False)

# 8. Print A3 data-quality log
log["final_rows"] = len(df)
log["total_rows_removed"] = initial_rows - len(df)

print("=== A3 DATA QUALITY LOG ===")
for k, v in log.items():
    print(f"{k}: {v}")
print(f"Saved: {OUT_PATH}")