from pathlib import Path
import numpy as np
import pandas as pd

WEEKLY_PATH = Path("data/weekly_demand.csv")
RAW_PATH = Path("data/raw_daily_sales.csv")
CAL_PATH = Path("data/calendar.csv")
OUT_PATH = Path("outputs/forecast_next4w.csv")


def r2_rolling_mean(s: pd.Series, window: int = 4) -> float:
    return float(s.tail(window).mean()) if len(s) else 0.0


def r4_trend_adjusted(s: pd.Series, window: int = 4) -> float:
    if len(s) < 2:
        return float(s.iloc[-1]) if len(s) == 1 else 0.0
    tail = s.tail(window)
    slope = (tail.iloc[-1] - tail.iloc[0]) / max(len(tail) - 1, 1)
    return max(float(tail.mean() + 0.5 * slope), 0.0)


def r5_seasonality_blended(s: pd.Series, alpha: float = 0.7) -> float:
    base = r2_rolling_mean(s, window=4)
    last = float(s.iloc[-1]) if len(s) else 0.0
    return max(alpha * base + (1.0 - alpha) * last, 0.0)


df = pd.read_csv(WEEKLY_PATH).sort_values(["sku_id", "week_no"])
raw = pd.read_csv(RAW_PATH)
raw["sku_id"] = raw["sku_id"].astype(str).str.strip().str.upper()
price_map = (
    raw.assign(p=pd.to_numeric(raw["selling_price"], errors="coerce"))
    .groupby("sku_id")["p"]
    .median()
    .to_dict()
)

cal = pd.read_csv(CAL_PATH)
fest_map = (
    cal[cal["week_no"].isin([145, 146, 147, 148])]
    .groupby("week_no")["festival_label"]
    .first()
    .fillna("")
    .to_dict()
)
fest_map[147] = fest_map.get(147) or "Diwali"

# Qualifying 30 SKUs (exclude cold-start cohort SKU031-SKU033)
sku_counts = df.groupby("sku_id")["week_no"].nunique()
qualifying_skus = sorted([s for s, c in sku_counts.items() if c >= 140 and s not in {"SKU031", "SKU032", "SKU033"}])[:30]

rows = []
for sku_id in qualifying_skus:
    g = df[df["sku_id"] == sku_id].sort_values("week_no").reset_index(drop=True)
    s = pd.to_numeric(g["weekly_units"], errors="coerce").fillna(0.0)
    last_week = g["week"].iloc[-1]
    f_r2 = r2_rolling_mean(s)
    f_r4 = r4_trend_adjusted(s)
    f_r5 = r5_seasonality_blended(s)
    ensemble = round((f_r2 + f_r4 + f_r5) / 3.0, 2)
    price_inr = round(float(price_map.get(sku_id, 450.0)), 2)

    for h, wk_no in enumerate([145, 146, 147, 148], start=1):
        val_inr = round(ensemble * price_inr, 2)
        rows.append({
            "sku_id": sku_id,
            "week_no": wk_no,
            "last_observed_week": last_week,
            "horizon_week": f"+{h}w",
            "festival_label": fest_map.get(wk_no, ""),
            "price_inr": price_inr,
            "forecast_r2": round(f_r2, 2),
            "forecast_r4": round(f_r4, 2),
            "forecast_r5": round(f_r5, 2),
            "forecast_units": ensemble,
            "value_inr": val_inr,
        })

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
out_df = pd.DataFrame(rows)
out_df.to_csv(OUT_PATH, index=False)
print(f"Wrote {len(out_df)} rows to {OUT_PATH} (skus={out_df['sku_id'].nunique()})")
