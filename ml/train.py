"""Train Linear Regression, Random Forest and Gradient Boosting (XGBoost if available)."""
import json
from pathlib import Path

import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from preprocessing import CATEGORICAL_FEATURES, FEATURES, NUMERIC_FEATURES, load_clean_data

MODEL_DIR = Path(__file__).resolve().parent / "models"


def build_pipeline(model):
    preprocess = ColumnTransformer([
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())]), NUMERIC_FEATURES),
        ("cat", Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), CATEGORICAL_FEATURES),
    ])
    return Pipeline([("preprocess", preprocess), ("model", model)])


def candidate_models():
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(n_estimators=300, random_state=42, n_jobs=-1),
    }
    try:
        from xgboost import XGBRegressor
        models["XGBoost"] = XGBRegressor(n_estimators=400, learning_rate=0.05, max_depth=5, random_state=42)
    except ImportError:
        models["Gradient Boosting"] = GradientBoostingRegressor(random_state=42)
    return models


def train_all(save=True):
    df = load_clean_data()
    X, y = df[FEATURES], df["price"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    results, trained = [], {}
    for name, model in candidate_models().items():
        pipeline = build_pipeline(model)
        pipeline.fit(X_train, y_train)
        predicted = pipeline.predict(X_test)
        results.append({
            "model": name,
            "mae_lakh": round(float(mean_absolute_error(y_test, predicted)), 2),
            "rmse_lakh": round(float(np.sqrt(mean_squared_error(y_test, predicted))), 2),
            "r2": round(float(r2_score(y_test, predicted)), 3),
        })
        trained[name] = pipeline
    best = max(results, key=lambda row: row["r2"])
    info = {
        "dataset_rows": int(len(df)),
        "target": "price in lakh rupees",
        "features": FEATURES,
        "results": results,
        "best_model": best["model"],
        "locations": sorted(df["location"].unique().tolist()),
        "area_types": sorted(df["area_type"].unique().tolist()),
    }
    if save:
        MODEL_DIR.mkdir(exist_ok=True)
        joblib.dump(trained[best["model"]], MODEL_DIR / "best_model.joblib")
        (MODEL_DIR / "model_info.json").write_text(json.dumps(info, indent=2))
    return trained[best["model"]], info, df


if __name__ == "__main__":
    _, info, _ = train_all()
    print(f"Clean rows: {info['dataset_rows']}")
    for row in info["results"]:
        print(row)
    print("Best:", info["best_model"])
