from pathlib import Path
import pandas as pd

PRIORS_PATH = Path("data/cold_start_priors.csv")
OUT_PATH = Path("outputs/forecast_cold_start.csv")

priors = pd.read_csv(PRIORS_PATH)
priors["sku_id"] = priors["sku_id"].astype(str).str.strip().str.upper()
cold = priors[priors["sku_id"].isin({"SKU031", "SKU032", "SKU033"})].sort_values("sku_id")

rows = []
for _, r in cold.iterrows():
    base_fc = float(r["cold_start_weekly_forecast"])
    for h, wk_no in enumerate([145, 146, 147, 148], start=1):
        rows.append({
            "sku_id": r["sku_id"],
            "category": r["category"],
            "observed_weeks": r["observed_weeks"],
            "cold_start_weekly_forecast": base_fc,
            "cohort_status": r["cohort_status"],
            "week_no": wk_no,
            "horizon_week": f"+{h}w",
            "forecast_units": round(base_fc, 2),
        })

OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
out_df = pd.DataFrame(rows)
out_df.to_csv(OUT_PATH, index=False)
print(f"Wrote {len(out_df)} rows to {OUT_PATH}")
