import os
from pathlib import Path

from flask import Flask, send_from_directory
from flask_cors import CORS

from database.db import init_db
from routes.api import api

DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"

app = Flask(__name__)
CORS(app)
app.register_blueprint(api, url_prefix="/api")
init_db()


@app.get("/")
def index():
    if (DIST / "index.html").exists():
        return send_from_directory(DIST, "index.html")
    return {"service": "House Price Prediction API", "health": "/api/health"}


@app.get("/assets/<path:filename>")
def assets(filename):
    return send_from_directory(DIST / "assets", filename)


@app.get("/<path:path>")
def spa_fallback(path):
    if (DIST / "index.html").exists():
        return send_from_directory(DIST, "index.html")
    return {"error": "not found"}, 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5001)), debug=True)
