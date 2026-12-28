from pathlib import Path
import numpy as np
import pandas as pd

WEEKLY_PATH = Path("data/weekly_demand.csv")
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


df = pd.read_csv(WEEKLY_PATH).sort_values(["sku_id", "week"])
rows = []

for sku_id, g in df.groupby("sku_id", sort=True):
    s = pd.to_numeric(g["weekly_units"], errors="coerce").fillna(0.0).reset_index(drop=True)
    last_week = g["week"].iloc[-1]
    f_r2 = r2_rolling_mean(s)
    f_r4 = r4_trend_adjusted(s)
    f_r5 = r5_seasonality_blended(s)
    ensemble = round((f_r2 + f_r4 + f_r5) / 3.0, 2)

    for h in range(1, 5):
        rows.append({
            "sku_id": sku_id,
            "last_observed_week": last_week,
            "horizon_week": f"+{h}w",
            "forecast_r2": round(f_r2, 2),
            "forecast_r4": round(f_r4, 2),
            "forecast_r5": round(f_r5, 2),
            "forecast_units": ensemble,
        })

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
out_df = pd.DataFrame(rows)
out_df.to_csv(OUT_PATH, index=False)
print(f"Wrote {len(out_df)} rows to {OUT_PATH}")