---
title: PriceNest AI House Price Prediction
emoji: 🏠
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
pinned: false
---

# 🏠 PriceNest AI — House Price Prediction

Professional full-stack web application that estimates Bengaluru house prices
with machine learning.

**Architecture:** React (Vite) frontend → Flask REST API → scikit-learn
pipeline, with SQLite prediction history.

```text
house-price-prediction/
├── frontend/          # React + Vite UI (components, pages, services)
├── backend/           # Flask API (routes, services, database)
├── ml/                # Dataset, preprocessing, model training
├── tests/             # Unit tests
└── docs/              # Interview guide
```

## Dataset

Real Bengaluru house listings: 13,320 rows (location, area type, size,
total_sqft, bathrooms, balconies, price in lakh rupees). After cleaning:
**10,283 rows**.

Cleaning handles real data problems: sq-ft ranges and units
(`2100 - 2850`, `34.46Sq. Meter`), `2 BHK` text, 1,200+ rare locations
grouped as Other, impossible homes, and price-per-sqft outliers.

## Models (held-out test data)

| Model | MAE (lakh) | RMSE (lakh) | R² |
|---|---|---|---|
| Linear Regression | 27.40 | 57.70 | 0.568 |
| Random Forest | 17.94 | 39.06 | 0.802 |
| Gradient Boosting | 20.91 | 36.59 | **0.826** |

XGBoost is used automatically if installed; otherwise Gradient Boosting.
Best model is selected by R² and saved with Joblib by `ml/train.py`.

## Features

- Landing page with real example homes (Whitefield, Electronic City, Indiranagar)
- Prediction form with validation and animated result
- Dashboard: dataset KPIs, price by location/BHK charts, model comparison
- Prediction history in SQLite with search and sort
- Dark/light mode, responsive professional UI
- REST API: `/api/health`, `/api/predict`, `/api/history`,
  `/api/analytics`, `/api/model-info`, `/api/locations`

## Run locally (Mac)

Terminal 1 — backend:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd backend
python app.py
```

Terminal 2 — frontend:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in Terminal 2.

## Tests

```bash
python -m unittest discover -s tests
```

Predictions are estimates, not guaranteed selling prices.
