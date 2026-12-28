from flask import Blueprint, jsonify, request

from database.db import list_history, save_prediction
from services.model_service import analytics, load, predict

api = Blueprint("api", __name__)


def validate(data):
    required = ["location", "area_type", "total_sqft", "bhk", "bath", "balcony"]
    for field in required:
        if field not in data or data[field] in ("", None):
            return f"{field} is required"
    try:
        data["total_sqft"] = float(data["total_sqft"])
        data["bhk"] = int(data["bhk"])
        data["bath"] = float(data["bath"])
        data["balcony"] = float(data["balcony"])
    except (TypeError, ValueError):
        return "Numeric fields must be numbers"
    if not 200 <= data["total_sqft"] <= 20000:
        return "total_sqft must be between 200 and 20000"
    if not 1 <= data["bhk"] <= 10:
        return "bhk must be between 1 and 10"
    if not 1 <= data["bath"] <= 10:
        return "bath must be between 1 and 10"
    if not 0 <= data["balcony"] <= 5:
        return "balcony must be between 0 and 5"
    return None


@api.get("/health")
def health():
    return jsonify(status="ok")


@api.get("/locations")
def locations():
    _, info, _ = load()
    return jsonify(locations=info["locations"], area_types=info["area_types"])


@api.post("/predict")
def predict_price():
    data = dict(request.get_json(force=True) or {})
    error = validate(data)
    if error:
        return jsonify(error=error), 400
    price, model_name = predict(data)
    record_id = save_prediction(data, price)
    return jsonify(
        id=record_id,
        predicted_price_lakh=round(price, 2),
        predicted_price_rupees=round(price * 100000),
        model=model_name,
        input=data,
        note="Estimate only, not a guaranteed selling price.",
    )


@api.get("/history")
def history():
    return jsonify(predictions=list_history(
        search=request.args.get("search", ""),
        location=request.args.get("location", ""),
        sort=request.args.get("sort", "newest"),
    ))


@api.get("/analytics")
def analytics_route():
    return jsonify(analytics())


@api.get("/model-info")
def model_info():
    _, info, _ = load()
    return jsonify(info)
