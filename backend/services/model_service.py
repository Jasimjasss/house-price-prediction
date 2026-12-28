import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ml"))

from preprocessing import FEATURES, load_clean_data  # noqa: E402
from train import train_all  # noqa: E402

_model = None
_info = None
_df = None


def load():
    global _model, _info, _df
    if _model is None:
        _model, _info, _df = train_all(save=False)
    return _model, _info, _df


def predict(data):
    model, info, _ = load()
    frame = pd.DataFrame([data], columns=FEATURES)
    price = float(model.predict(frame)[0])
    return max(price, 1.0), info["best_model"]


def analytics():
    _, info, df = load()
    by_location = (
        df.groupby("location")["price"].agg(["mean", "count"])
        .query("count >= 50").sort_values("mean", ascending=False).head(10)
    )
    by_bhk = df.groupby("bhk")["price"].mean().head(6)
    return {
        "rows": info["dataset_rows"],
        "average_price_lakh": round(float(df["price"].mean()), 1),
        "median_price_lakh": round(float(df["price"].median()), 1),
        "price_by_location": [
            {"location": name, "avg_price_lakh": round(float(row["mean"]), 1), "listings": int(row["count"])}
            for name, row in by_location.iterrows()
        ],
        "price_by_bhk": [
            {"bhk": int(bhk), "avg_price_lakh": round(float(price), 1)}
            for bhk, price in by_bhk.items()
        ],
        "model_results": info["results"],
        "best_model": info["best_model"],
    }
