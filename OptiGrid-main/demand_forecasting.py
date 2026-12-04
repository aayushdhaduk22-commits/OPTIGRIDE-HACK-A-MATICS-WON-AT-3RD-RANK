"""Random Forest demand forecasting for OptiGrid."""
from __future__ import annotations
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

REQUIRED_COLUMNS = ["Date", "Neighborhood", "Latitude", "Longitude", "Daily Orders"]
NUMERIC_FEATURES = ["day_of_week", "day_of_month", "month", "lag_1", "lag_7", "rolling_mean_7"]

def _prepare_daily_history(raw: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError("Missing required CSV columns: " + ", ".join(missing))
    data = raw[REQUIRED_COLUMNS].copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    for col in ["Latitude", "Longitude", "Daily Orders"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
    data["Neighborhood"] = data["Neighborhood"].astype(str).str.strip()
    data = data.dropna(subset=REQUIRED_COLUMNS)
    data = data[(data["Neighborhood"] != "") & (data["Daily Orders"] >= 0)]
    if data.empty:
        raise ValueError("No valid rows found in the uploaded CSV.")
    coords = data.groupby("Neighborhood")[["Latitude", "Longitude"]].median()
    daily = data.groupby(["Neighborhood", "Date"], as_index=False)["Daily Orders"].sum()
    start, end = daily["Date"].min().normalize(), daily["Date"].max().normalize()
    all_dates = pd.date_range(start, end, freq="D")
    frames = []
    for name, group in daily.groupby("Neighborhood"):
        series = group.set_index("Date")["Daily Orders"].reindex(all_dates, fill_value=0)
        frames.append(pd.DataFrame({
            "Date": all_dates, "Neighborhood": name, "Daily Orders": series.to_numpy(),
            "Latitude": coords.loc[name, "Latitude"], "Longitude": coords.loc[name, "Longitude"]
        }))
    result = pd.concat(frames, ignore_index=True)
    if result["Neighborhood"].nunique() < 2:
        raise ValueError("The dataset must contain at least two neighborhoods.")
    if result["Date"].nunique() < 15:
        raise ValueError("At least 15 calendar days of history are required.")
    return result.sort_values(["Neighborhood", "Date"]).reset_index(drop=True)

def _make_features(daily: pd.DataFrame) -> pd.DataFrame:
    pieces = []
    for _, group in daily.groupby("Neighborhood", sort=False):
        group = group.sort_values("Date").copy()
        orders = group["Daily Orders"]
        group["day_of_week"] = group["Date"].dt.dayofweek
        group["day_of_month"] = group["Date"].dt.day
        group["month"] = group["Date"].dt.month
        group["lag_1"] = orders.shift(1)
        group["lag_7"] = orders.shift(7)
        group["rolling_mean_7"] = orders.shift(1).rolling(7).mean()
        pieces.append(group)
    return pd.concat(pieces, ignore_index=True).dropna(subset=NUMERIC_FEATURES + ["Daily Orders"])

def train_and_forecast(raw: pd.DataFrame):
    daily = _prepare_daily_history(raw)
    features = _make_features(daily)
    unique_dates = sorted(features["Date"].unique())
    split_index = max(1, int(len(unique_dates) * 0.8))
    split_index = min(split_index, len(unique_dates) - 1)
    split_date = pd.Timestamp(unique_dates[split_index])
    train = features[features["Date"] < split_date]
    test = features[features["Date"] >= split_date]
    if len(train) < 20 or test.empty:
        raise ValueError("Not enough history for a chronological train/test split.")
    preprocess = ColumnTransformer([
        ("region", OneHotEncoder(handle_unknown="ignore"), ["Neighborhood"]),
        ("numeric", "passthrough", NUMERIC_FEATURES),
    ])
    model = Pipeline([
        ("preprocess", preprocess),
        ("regressor", RandomForestRegressor(
            n_estimators=250, min_samples_leaf=2, random_state=42, n_jobs=-1
        )),
    ])
    model.fit(train[["Neighborhood"] + NUMERIC_FEATURES], train["Daily Orders"])
    test_predictions = np.maximum(0, model.predict(test[["Neighborhood"] + NUMERIC_FEATURES]))
    metrics = {
        "mae": float(mean_absolute_error(test["Daily Orders"], test_predictions)),
        "rmse": float(np.sqrt(mean_squared_error(test["Daily Orders"], test_predictions))),
        "train_rows": int(len(train)), "test_rows": int(len(test)),
        "test_start": split_date.strftime("%Y-%m-%d"),
    }
    latest_date = daily["Date"].max()
    prediction_rows = []
    for name, group in daily.groupby("Neighborhood", sort=False):
        group = group.sort_values("Date")
        history = group["Daily Orders"].tail(7).to_numpy(dtype=float)
        if len(history) < 7:
            continue
        next_date = latest_date + pd.Timedelta(days=1)
        prediction_rows.append({
            "Date": next_date, "Neighborhood": name,
            "Latitude": float(group["Latitude"].median()),
            "Longitude": float(group["Longitude"].median()),
            "day_of_week": next_date.dayofweek, "day_of_month": next_date.day,
            "month": next_date.month, "lag_1": float(history[-1]),
            "lag_7": float(history[0]), "rolling_mean_7": float(np.mean(history)),
        })
    if not prediction_rows:
        raise ValueError("Could not build next-day features for any neighborhood.")
    prediction_data = pd.DataFrame(prediction_rows)
    prediction_data["Predicted Daily Orders"] = np.maximum(
        0, model.predict(prediction_data[["Neighborhood"] + NUMERIC_FEATURES])
    )
    prediction_data["Predicted Daily Orders"] = prediction_data["Predicted Daily Orders"].round().astype(int)
    forecast = prediction_data[
        ["Date", "Neighborhood", "Latitude", "Longitude", "Predicted Daily Orders"]
    ].sort_values("Predicted Daily Orders", ascending=False).reset_index(drop=True)
    return forecast, metrics, model
