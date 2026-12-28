"""Clean the Bengaluru house dataset.

Real-data problems handled here:
- total_sqft has ranges like "2100 - 2850" and units like "34.46Sq. Meter"
- size is text like "2 BHK" / "4 Bedroom" -> numeric bhk
- 1,200+ locations, most rare -> locations with <10 listings become "Other"
- price is in lakh rupees
"""
import re
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent / "dataset" / "Bengaluru_House_Data.csv"
NUMERIC_FEATURES = ["total_sqft", "bath", "balcony", "bhk"]
CATEGORICAL_FEATURES = ["location", "area_type"]
FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def parse_sqft(value):
    if pd.isna(value):
        return None
    text = str(value).strip()
    if "-" in text:
        parts = [float(p) for p in text.split("-")]
        return sum(parts) / len(parts)
    match = re.match(r"([\d.]+)\s*(.*)", text)
    if not match:
        return None
    number, unit = float(match.group(1)), match.group(2).lower()
    if "sq. meter" in unit:
        return number * 10.7639
    if "sq. yards" in unit:
        return number * 9
    if "acres" in unit:
        return number * 43560
    if "cents" in unit:
        return number * 435.6
    if "guntha" in unit:
        return number * 1089
    if "perch" in unit:
        return number * 272.25
    return number


def parse_bhk(size):
    match = re.match(r"(\d+)", str(size).strip())
    return int(match.group(1)) if match else None


def load_clean_data(path=DATA_PATH):
    df = pd.read_csv(path)
    df["total_sqft"] = df["total_sqft"].apply(parse_sqft)
    df["bhk"] = df["size"].apply(parse_bhk)
    df["location"] = df["location"].fillna("Other").astype(str).str.strip()
    counts = df["location"].value_counts()
    rare = counts[counts < 10].index
    df["location"] = df["location"].replace(rare, "Other")
    df = df.dropna(subset=["total_sqft", "bath", "bhk", "price"])
    df["balcony"] = df["balcony"].fillna(0)
    # Basic sanity filters used in standard Bengaluru housing analysis
    df = df[df["total_sqft"] / df["bhk"] >= 300]
    df = df[df["bath"] <= df["bhk"] + 2]
    # Remove price-per-sqft outliers inside each location (data-entry errors
    # and luxury extremes otherwise dominate the error metrics).
    df["price_per_sqft"] = df["price"] * 100000 / df["total_sqft"]

    stats = df.groupby("location")["price_per_sqft"].agg(["mean", "std"])
    df = df.join(stats, on="location", rsuffix="_loc")
    df = df[(df["price_per_sqft"] > df["mean"] - df["std"]) &
            (df["price_per_sqft"] <= df["mean"] + df["std"])]
    df = df.drop(columns=["mean", "std"])
    return df.drop(columns=["price_per_sqft"]).reset_index(drop=True)
