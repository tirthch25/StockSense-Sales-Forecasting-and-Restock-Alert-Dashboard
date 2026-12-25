# StockSense — Sales Forecasting and Restock Alert Dashboard

A local web dashboard planned to help a small shop analyze past daily sales, forecast upcoming demand, and decide when to restock products.

> **Status:** Initial project structure only. No implementation has been added yet.

## What We Are Going to Do

1. **Generate Sample Sales Data (`src/generate_data.py`)**
   - Create two years of synthetic daily sales records across sample products (with weekend demand patterns) and save them to `data/sales.csv`.
   - Later, the CSV schema can also be replaced with a real public dataset.

2. **Clean & Store Data in SQLite (`src/load_data.py`)**
   - Validate and clean the sales CSV (handle missing values, duplicates, and negative quantities).
   - Load the cleaned records into a local SQLite database (`data/shop.db`).

3. **Build Demand Forecasting (`src/forecast.py`)**
   - Create time-based features (weekday, month, lag values, and rolling averages) without data leakage.
   - Train a forecasting model (`RandomForestRegressor`) and evaluate it against a simple baseline using MAE.
   - Generate multi-day demand forecasts.

4. **Create the Interactive Dashboard (`app.py`)**
   - Build a local Streamlit web app where users can pick a product, view recent sales history, inspect the 30-day demand forecast, enter current stock, and get a restock alert for the next 7 days.

## Planned Workflow

```text
src/generate_data.py -> data/sales.csv -> src/load_data.py -> data/shop.db
data/shop.db -> src/forecast.py -> app.py (Streamlit Dashboard)
```

## Planned Tech Stack

- **Language:** Python 3.10+
- **Data & ML:** pandas, NumPy, scikit-learn
- **Database:** SQLite
- **Dashboard:** Streamlit (configured for local use only)

## Project Structure

```text
StockSense-Sales-Forecasting-and-Restock-Alert-Dashboard/
├── .streamlit/
│   └── config.toml          # Local Streamlit configuration
├── data/
│   └── .gitkeep             # Placeholder for local CSV and SQLite database files
├── src/
│   ├── generate_data.py     # Synthetic sales data generator
│   ├── load_data.py         # Data cleaning and SQLite loader
│   └── forecast.py          # Feature engineering, training, evaluation, and forecasting
├── app.py                   # Streamlit dashboard entry point
├── requirements.txt         # Python dependencies
├── .gitignore
├── LICENSE
└── README.md
```

## Build Order

1. Set up Python virtual environment and dependencies (`requirements.txt`).
2. Implement `src/generate_data.py`.
3. Implement `src/load_data.py`.
4. Implement `src/forecast.py` and record evaluation metrics.
5. Implement `app.py` and `.streamlit/config.toml` for local viewing.
