import sqlite3
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

FEATURES = ["weekday", "month", "lag_1", "lag_7", "avg_7"]


def load():
    with sqlite3.connect("data/shop.db") as con:
        return pd.read_sql("SELECT * FROM sales", con, parse_dates=["date"])


def daily_series(df, product_id):
    s = df[df["product_id"] == product_id].set_index("date")["quantity"]
    return s.sort_index().asfreq("D", fill_value=0)  # missing day = no sales


def make_features(s):
    X = pd.DataFrame(index=s.index)
    X["weekday"] = s.index.day_of_week
    X["month"] = s.index.month
    X["lag_1"] = s.shift(1)
    X["lag_7"] = s.shift(7)
    X["avg_7"] = s.shift(1).rolling(7).mean()
    return X


def train(s):
    data = make_features(s).assign(y=s).dropna()
    model = RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42)
    return model.fit(data[FEATURES], data["y"])


def evaluate(s, days=30):
    """Predicts each of the last `days` days one day ahead."""
    model = train(s[:-days])
    X = make_features(s)[-days:]
    actual = s[-days:]
    return {
        "baseline": mean_absolute_error(actual, X["avg_7"]),
        "model": mean_absolute_error(actual, model.predict(X[FEATURES])),
    }


def forecast(s, days=30):
    model = train(s)
    history = s.astype(float)
    for _ in range(days):
        day = history.index[-1] + pd.Timedelta(days=1)
        history.loc[day] = 0.0  # placeholder
        row = make_features(history).loc[[day], FEATURES]
        history.loc[day] = model.predict(row)[0]
    return history[-days:]


if __name__ == "__main__":
    df = load()
    catalog = (
        df[["product_id", "product", "unit"]]
        .drop_duplicates()
        .sort_values("product_id")
    )
    wins = 0
    for row in catalog.itertuples():
        scores = evaluate(daily_series(df, row.product_id))
        if scores["model"] < scores["baseline"]:
            wins += 1
        print(
            f"{row.product_id} | {row.product} ({row.unit}) | "
            f"baseline={scores['baseline']:.2f} | model={scores['model']:.2f}"
        )
    print(f"\nModel beat baseline on {wins}/{len(catalog)} SKUs.")
