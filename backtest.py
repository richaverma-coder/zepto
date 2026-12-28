from pathlib import Path
import numpy as np
import pandas as pd

WEEKLY_PATH = Path("data/weekly_demand.csv")
FORECAST_PATH = Path("outputs/forecast_next4w.csv")
BACKTEST_OUT = Path("outputs/backtest.csv")

ORIGIN_INDICES = [94, 113, 134]
HORIZON = 4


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


df = pd.read_csv(WEEKLY_PATH).sort_values(["sku_id", "week"]).reset_index(drop=True)
records = []

for sku_id, g in df.groupby("sku_id", sort=True):
    g = g.reset_index(drop=True)
    n = len(g)
    for origin in ORIGIN_INDICES:
        if origin >= n:
            continue
        hist = pd.to_numeric(g.loc[:origin, "weekly_units"], errors="coerce").fillna(0.0)
        f_r2 = r2_rolling_mean(hist)
        f_r4 = r4_trend_adjusted(hist)
        f_r5 = r5_seasonality_blended(hist)
        pred = (f_r2 + f_r4 + f_r5) / 3.0

        for h in range(1, HORIZON + 1):
            target_idx = origin + h
            if target_idx >= n:
                continue
            actual = float(pd.to_numeric(g.loc[target_idx, "weekly_units"], errors="coerce") or 0.0)
            abs_err = abs(actual - pred)
            ape = (abs_err / actual * 100.0) if actual > 0 else np.nan
            records.append({
                "sku_id": sku_id,
                "origin_idx": origin,
                "origin_week": g.loc[origin, "week"],
                "horizon_week": f"+{h}w",
                "target_week": g.loc[target_idx, "week"],
                "actual_units": round(actual, 2),
                "forecast_units": round(pred, 2),
                "abs_error": round(abs_err, 2),
                "ape_pct": round(ape, 2) if pd.notna(ape) else np.nan,
            })

bt_df = pd.DataFrame(records)
BACKTEST_OUT.parent.mkdir(parents=True, exist_ok=True)
bt_df.to_csv(BACKTEST_OUT, index=False)

# Compute summary metrics & accuracy bands
valid_ape = bt_df["ape_pct"].dropna()
mape = float(valid_ape.mean()) if len(valid_ape) else np.nan
within_15 = float((valid_ape <= 15.0).mean() * 100.0) if len(valid_ape) else np.nan
within_25 = float((valid_ape <= 25.0).mean() * 100.0) if len(valid_ape) else np.nan

# Add lower_units and upper_units to forecast_next4w.csv using 80% empirical abs-error band
if FORECAST_PATH.exists() and len(bt_df):
    fc_df = pd.read_csv(FORECAST_PATH)
    q80_err = float(np.nanpercentile(bt_df["abs_error"], 80))
    fc_df["lower_units"] = (fc_df["forecast_units"] - q80_err).clip(lower=0.0).round(2)
    fc_df["upper_units"] = (fc_df["forecast_units"] + q80_err).round(2)
    fc_df.to_csv(FORECAST_PATH, index=False)
else:
    q80_err = 0.0

print("=== BACKTEST SUMMARY ===")
print(f"rows: {len(bt_df)}")
print(f"MAPE (%): {mape:.2f}" if pd.notna(mape) else "MAPE (%): N/A")
print(f"Within +-15% band (%): {within_15:.2f}" if pd.notna(within_15) else "Within +-15% band (%): N/A")
print(f"Within +-25% band (%): {within_25:.2f}" if pd.notna(within_25) else "Within +-25% band (%): N/A")
print(f"80% band half-width (abs_error p80): {q80_err:.2f}")
print(f"Saved: {BACKTEST_OUT}")