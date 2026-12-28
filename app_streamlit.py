"""PriceNest AI Streamlit deployment version.

The full-stack React + Flask app lives in frontend/ and backend/.
This single-file Streamlit version exists so the project can be hosted
free on Streamlit Community Cloud with a public live link.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "ml"))

from train import train_all  # noqa: E402

st.set_page_config(page_title="PriceNest AI", page_icon="🏠", layout="wide")
st.markdown(
    """
    <style>
    .hero{background:linear-gradient(120deg,#0f766e,#2563eb);color:white;
      padding:28px;border-radius:18px;margin-bottom:18px}
    .hero h1{margin:0;font-size:38px}.hero p{opacity:.92}
    div[data-testid="stMetric"]{background:#f0fdfa;border:1px solid #99f6e4;
      padding:14px;border-radius:14px}
    </style>
    <div class="hero"><h1>🏠 PriceNest AI</h1>
    <p>House price prediction trained on real Bengaluru listings.
    Pick a location, enter the home details, and get an estimated price.</p></div>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner="Training models on Bengaluru listings...")
def get_model():
    model, info, df = train_all(save=False)
    return df, model, info["results"], info["locations"]


df, model, metrics, locations = get_model()
best = max(metrics, key=lambda row: row["r2"])

c1, c2, c3, c4 = st.columns(4)
c1.metric("Clean listings", f"{len(df):,}")
c2.metric("Median price", f"₹{df['price'].median():.0f} lakh")
c3.metric("Best model", best["model"])
c4.metric("R² score", f"{best['r2']:.3f}")

left, right = st.columns([1, 1.2])
with left:
    st.subheader("Estimate a home price")
    examples = {
        "Whitefield 3 BHK family apartment": ("Whitefield", "Super built-up  Area", 1500, 3, 2, 1),
        "Electronic City 2 BHK starter home": ("Electronic City", "Built-up  Area", 950, 2, 2, 1),
        "Indiranagar premium 4 BHK": ("Indiranagar", "Super built-up  Area", 2600, 4, 4, 2),
    }
    choice = st.selectbox("Try an example home", ["Custom"] + list(examples))
    defaults = examples.get(choice, ("Whitefield", "Super built-up  Area", 1500, 3, 2, 1))
    location = st.selectbox(
        "Location", locations,
        index=locations.index(defaults[0]) if defaults[0] in locations else 0,
    )
    area_type = st.selectbox(
        "Area type", ["Super built-up  Area", "Built-up  Area", "Plot  Area", "Carpet  Area"],
        index=["Super built-up  Area", "Built-up  Area", "Plot  Area", "Carpet  Area"].index(defaults[1]),
    )
    sqft = st.number_input("Total sq ft", 200, 20000, defaults[2], step=50)
    bhk = st.slider("BHK", 1, 10, defaults[3])
    bath = st.slider("Bathrooms", 1, 10, defaults[4])
    balcony = st.slider("Balconies", 0, 5, defaults[5])

    if st.button("Predict Price", type="primary", use_container_width=True):
        row = pd.DataFrame([{
            "location": location, "area_type": area_type,
            "total_sqft": sqft, "bath": bath, "balcony": balcony, "bhk": bhk,
        }])
        price = float(model.predict(row)[0])
        st.success(f"Estimated price: ₹{price:.1f} lakh  (₹{price * 100000:,.0f})")
        st.caption(f"Model: {best['model']} · Estimate only, not a valuation.")

with right:
    st.subheader("Model comparison (held-out test data)")
    st.dataframe(pd.DataFrame(metrics), use_container_width=True, hide_index=True)
    st.subheader("Average price by BHK (lakh)")
    st.bar_chart(df.groupby("bhk")["price"].mean().head(6))
    st.subheader("Top locations by listings")
    st.bar_chart(df["location"].value_counts().head(10))

st.caption(
    "Full-stack version (React + Flask + SQLite) is in the GitHub repository. "
    "Dataset: Bengaluru house listings, cleaned from 13,320 to 10,283 rows."
)
