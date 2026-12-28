# Interview Guide — House Price Prediction

## One-line explanation
"I built a full-stack house price prediction app: a React frontend, a Flask
REST API, and a machine-learning model trained on real Bengaluru listings."

## Definitions
- **Regression**: predicting a number (price), not a category.
- **MAE**: average prediction error. Ours is about ₹18–21 lakh.
- **RMSE**: like MAE but punishes large errors more.
- **R²**: how much price variation the model explains. Best model 0.826.
- **One-hot encoding**: location text becomes 0/1 columns.
- **REST API**: frontend sends JSON to Flask endpoints like POST /api/predict.
- **SQLite**: small database file storing prediction history.

## Data cleaning story
"total_sqft had ranges and units, size was text like 2 BHK, and there were
over 1,200 locations. I parsed sq-ft, extracted BHK, grouped rare locations
as Other, removed impossible homes and price-per-sqft outliers."

## Why these models?
"Linear Regression is the baseline. Random Forest and Gradient Boosting
capture non-linear effects like location premium. I compared MAE, RMSE and
R² on held-out test data and selected the best by R²."

## Architecture
"React form → POST /api/predict → Flask validates input → scikit-learn
pipeline predicts → result saved in SQLite → React shows the estimate,
dashboard analytics and history."
