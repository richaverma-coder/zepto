from pathlib import Path
import numpy as np
import pandas as pd

WEEKLY_PATH = Path("data/weekly_demand.csv")
FORECAST_PATH = Path("outputs/forecast_next4w.csv")
BACKTEST_OUT = Path("outputs/backtest.csv")

ORIGIN_WEEKS = [94, 113, 134]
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


df = pd.read_csv(WEEKLY_PATH).sort_values(["sku_id", "week_no"]).reset_index(drop=True)
sku_counts = df.groupby("sku_id")["week_no"].nunique()
qualifying_skus = sorted([s for s, c in sku_counts.items() if c >= 140 and s not in {"SKU031", "SKU032", "SKU033"}])[:30]

records = []
for sku_id in qualifying_skus:
    g = df[df["sku_id"] == sku_id].sort_values("week_no").reset_index(drop=True)
    wk_to_row = {int(r["week_no"]): r for _, r in g.iterrows()}
    for origin in ORIGIN_WEEKS:
        hist = g[g["week_no"] <= origin]["weekly_units"].astype(float)
        if len(hist) == 0:
            continue
        baseline = r2_rolling_mean(hist)
        f_r2 = r2_rolling_mean(hist)
        f_r4 = r4_trend_adjusted(hist)
        f_r5 = r5_seasonality_blended(hist)
        pred = (f_r2 + f_r4 + f_r5) / 3.0

        for h in range(1, HORIZON + 1):
            target_wk = origin + h
            if target_wk not in wk_to_row:
                continue
            tr = wk_to_row[target_wk]
            actual = float(pd.to_numeric(tr["weekly_units"], errors="coerce") or 0.0)
            abs_err = abs(actual - pred)
            base_err = abs(actual - baseline)
            ape = (abs_err / actual * 100.0) if actual > 0 else np.nan
            base_ape = (base_err / actual * 100.0) if actual > 0 else np.nan
            records.append({
                "sku_id": sku_id,
                "origin_week_no": origin,
                "horizon_week": f"+{h}w",
                "target_week_no": target_wk,
                "target_week": tr["week"],
                "is_festive_week": int(tr.get("is_festive_week", 0) or 0),
                "festival_label": tr.get("festival_label", "") or "",
                "actual_units": round(actual, 2),
                "baseline_units": round(baseline, 2),
                "forecast_units": round(pred, 2),
                "abs_error": round(abs_err, 2),
                "ape_pct": round(ape, 2) if pd.notna(ape) else np.nan,
                "baseline_ape_pct": round(base_ape, 2) if pd.notna(base_ape) else np.nan,
            })

bt_df = pd.DataFrame(records)
BACKTEST_OUT.parent.mkdir(parents=True, exist_ok=True)
bt_df.to_csv(BACKTEST_OUT, index=False)

mape = float(bt_df["ape_pct"].dropna().mean()) if len(bt_df) else np.nan
base_mape = float(bt_df["baseline_ape_pct"].dropna().mean()) if len(bt_df) else np.nan
fest_mape = float(bt_df[bt_df["is_festive_week"] == 1]["ape_pct"].dropna().mean()) if (bt_df["is_festive_week"] == 1).any() else np.nan
non_fest_mape = float(bt_df[bt_df["is_festive_week"] != 1]["ape_pct"].dropna().mean()) if (bt_df["is_festive_week"] != 1).any() else np.nan

if FORECAST_PATH.exists() and len(bt_df):
    fc_df = pd.read_csv(FORECAST_PATH)
    q80_err = float(np.nanpercentile(bt_df["abs_error"], 80))
    fc_df["lower_units"] = (fc_df["forecast_units"] - q80_err).clip(lower=0.0).round(2)
    fc_df["upper_units"] = (fc_df["forecast_units"] + q80_err).round(2)
    fc_df.to_csv(FORECAST_PATH, index=False)
else:
    q80_err = 0.0

print(f"BACKTEST rows={len(bt_df)} model_MAPE={mape:.2f} baseline_MAPE={base_mape:.2f} festive_MAPE={fest_mape:.2f} non_festive_MAPE={non_fest_mape:.2f} p80={q80_err:.2f}")
