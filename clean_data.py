from pathlib import Path
import numpy as np
import pandas as pd

RAW_PATH = Path("data/raw_daily_sales.csv")
MASTER_PATH = Path("data/sku_master.csv")
OUT_PATH = Path("data/clean_daily_sales.csv")

raw = pd.read_csv(RAW_PATH)
master = pd.read_csv(MASTER_PATH)
initial_rows = len(raw)

df = raw.copy()
df["sku_id"] = df["sku_id"].astype(str).str.strip().str.upper()
master_skus = set(master["sku_id"].astype(str).str.strip().str.upper())

before = len(df)
df = df.drop_duplicates().copy()
exact_dupes = before - len(df)

before_master = len(df)
df = df[df["sku_id"].isin(master_skus)].copy()
dropped_non_master = before_master - len(df)

units_raw = pd.to_numeric(df["units_sold"], errors="coerce")
pre_blanks = int(units_raw.isna().sum())
rule4_mask = units_raw > 1000
rule4_blanks = int(rule4_mask.sum())
df["units"] = units_raw.mask(rule4_mask, np.nan)
total_blanks_post_rule4 = int(df["units"].isna().sum())

price_num = pd.to_numeric(df["selling_price"], errors="coerce")
price_bad_mask = price_num.isna() | (price_num <= 0)
df["price"] = price_num.where(price_num > 0, np.nan)
df["price"] = df["price"].fillna(df.groupby("sku_id")["price"].transform("median"))

sku_med = df.groupby("sku_id")["units"].transform("median")
df["units"] = df["units"].fillna(sku_med).fillna(0.0)

df["is_unit_outlier"] = rule4_mask
df["is_price_anomaly"] = price_bad_mask

out = df[["sale_date", "sku_id", "units", "price", "is_unit_outlier", "is_price_anomaly"]].copy()
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
out.to_csv(OUT_PATH, index=False)

print(
    f"A3_LOG initial={initial_rows} dupes_dropped={exact_dupes} "
    f"non_master_dropped={dropped_non_master} pre_blanks={pre_blanks} "
    f"rule4_blanks={rule4_blanks} total_blanks_post_rule4={total_blanks_post_rule4} "
    f"price_anomalies={int(price_bad_mask.sum())} final_rows={len(out)} "
    f"unique_skus={out['sku_id'].nunique()}"
)
