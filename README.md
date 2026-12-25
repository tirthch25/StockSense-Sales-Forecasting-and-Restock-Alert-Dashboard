# StockSense: Sales Forecasting & Restock Alert Dashboard

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-Data%20Pipeline-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-Random%20Forest-F7931E?logo=scikit-learn&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Local%20DB-003B57?logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Local%20Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

A local web dashboard that generates realistic retail sales data, stores it in SQLite, analyzes demand across **weekdays, weekends, and holidays**, forecasts the next **30 days** with a leak-free **Random Forest** model, and triggers **7-day restock alerts** per pack size (SKU).

> **Note:** The included sales generator creates **synthetic retail data** (`2024-01-01` to `2025-12-31`). The CSV schema is easy to swap with a real shop export or public dataset. The dashboard is configured for **localhost only** (`http://localhost:9500`).

---

## Key Highlights at a Glance

| Metric | Value |
|---|---|
| Date Range | `2024-01-01` → `2025-12-31` (`731` days) |
| Total Sales Records | `30,702` rows (`11` columns) |
| Product Catalog | `15` products across `10` categories |
| Pack-Size SKUs | `42` unique SKUs (`2–3` sizes per product) |
| Evaluation Window | Last `30` days (1-day-ahead MAE) |
| Baseline Comparison | Model beats 7-day average on **`32 / 42` SKUs** |
| Hosting | Local only (`http://localhost:9500`) |

---

## End-to-End Architecture & Workflow

```mermaid
flowchart LR
    A["src/generate_data.py — 15 Products, 42 SKUs"] --> B[("data/sales.csv — 30,702 rows x 11 cols")]
    B --> C["src/load_data.py — Validate & Deduplicate"]
    C --> D[("data/shop.db — SQLite sales table")]
    D --> E["src/forecast.py — Lag Features & Random Forest"]
    D --> F["app.py — Streamlit Dashboard"]
    E --> F
    F --> G["localhost:9500 — Charts, Stats & Restock Alerts"]
```

## Dashboard & Forecasting Flow

```mermaid
flowchart TD
    U["User Opens Dashboard (localhost:9500)"] --> S1["1. Select Category (All or 1 of 10)"]
    S1 --> S2["2. Select Product (e.g., Basmati Rice)"]
    S2 --> S3["3. Select Pack / Unit Size (e.g., 1 kg / 5 kg / 10 kg)"]
    S3 --> S4["4. Select Day Type (All / Weekdays / Weekends / Holidays)"]

    S4 --> A1["Filtered Analytics View"]
    A1 --> A2["Weekdays vs Weekends vs Holidays Table"]
    A1 --> A3["KPIs, Filtered Sales Chart & Records Table"]

    S3 --> M1["Full Continuous Daily Series (keyed by product_id)"]
    M1 --> M2["Feature Engineering (weekday, month, lag_1, lag_7, avg_7)"]
    M2 --> M3["30-Day Recursive Forecast & 7-Day Demand"]
    M3 --> M4{"7-Day Demand > Stock on Hand?"}
    M4 -- "Yes" --> M5["Restock Alert: Units Short + Est. Value"]
    M4 -- "No" --> M6["Stock Is Enough for 7 Days"]
```

---

## Features

- **Multi-Size Product Catalog (SKUs):** Every product ships in `2–3` realistic pack sizes (e.g., Basmati Rice in `1 kg bag`, `5 kg bag`, and `10 kg sack`) with bulk pricing and distinct demand profiles.
- **Rich Synthetic Demand Patterns:**
  - Per-product **weekend multipliers** (e.g., snacks spike `1.65x`, daily milk stays steady at `1.10x`).
  - **Seasonality** (`winter`, `summer`, `festive`, `steady`).
  - **Promotional discounts** (`5%`, `10%`, `15%`) that boost quantity sold and adjust revenue.
  - **Holiday spikes** (`1.35x`) on major annual dates.
  - Gentle **+10% growth trend** across the 2-year period.
- **Day-Type Filtering & Comparison:** Quickly switch between **All Days**, **Weekdays**, **Weekends**, and **Holidays** to compare averages, totals, revenue, and charts — while keeping the forecast trained on the full continuous daily series.
- **Leak-Free Forecasting:** Uses `shift(1)` for lag and rolling features so no future sales ever leak into training.
- **Restock Alerts with Value Estimates:** Enter current stock for any pack size to see expected 7-day demand, estimated 7-day gross value, and whether to restock (plus estimated shortfall cost).
- **Local-Only Privacy:** `.streamlit/config.toml` binds strictly to `localhost:9500` with `gatherUsageStats = false`.

---

## Dataset Schema (`data/sales.csv` & `data/shop.db`)

| Column | Type | Description |
|---|---|---|
| `date` | date | Sale date (`YYYY-MM-DD`) |
| `product_id` | string | Unique SKU identifier (`P001`–`P042`) |
| `product` | string | Product name (e.g., `Basmati Rice`) |
| `category` | string | Retail category (e.g., `Grains`, `Dairy`, `Snacks`) |
| `unit` | string | Pack/unit size (e.g., `1 kg bag`, `500 ml pouch`, `12 pcs tray`) |
| `quantity` | int | Units sold that day |
| `unit_price` | float | Price per pack/unit |
| `discount_pct` | int | Promotional discount percentage (`0`, `5`, `10`, `15`) |
| `revenue` | float | Net revenue: `quantity * unit_price * (1 - discount_pct / 100)` |
| `is_weekend` | int | `1` for Saturday/Sunday, `0` otherwise |
| `is_holiday` | int | `1` on festival/holiday dates, `0` otherwise |

> **Why `product_id`?** Since the same `product` name exists in multiple pack sizes (e.g., `Basmati Rice` in `1 kg`, `5 kg`, and `10 kg`), both SQLite deduplication and forecasting key uniquely on `product_id`.

<details>
<summary><strong>View Full Product & Pack-Size Catalog (15 Products / 42 SKUs)</strong></summary>

| Category | Product | Pack Sizes (SKUs) |
|---|---|---|
| Grains | Basmati Rice | `1 kg bag`, `5 kg bag`, `10 kg sack` |
| Grains | Whole Wheat Atta | `2 kg pack`, `5 kg bag`, `10 kg sack` |
| Oils & Ghee | Sunflower Cooking Oil | `500 ml pouch`, `1 L bottle`, `5 L jar` |
| Oils & Ghee | Cow Ghee | `200 ml jar`, `500 ml jar`, `1 L tin` |
| Beverages | Assam Leaf Tea | `100 g pack`, `250 g pack`, `500 g pack` |
| Beverages | Instant Coffee | `50 g jar`, `100 g jar`, `200 g jar` |
| Dairy | Fresh Full-Cream Milk | `500 ml pouch`, `1 L carton` |
| Dairy | Salted Butter | `100 g pack`, `200 g block`, `500 g tub` |
| Dairy | Farm Fresh Eggs | `6 pcs pack`, `12 pcs tray`, `30 pcs crate` |
| Bakery | Brown Sandwich Bread | `200 g half loaf`, `400 g loaf` |
| Pulses | Toor Dal | `500 g pouch`, `1 kg pouch`, `2 kg pack` |
| Spices | Turmeric Powder | `100 g box`, `200 g pack`, `500 g pouch` |
| Snacks | Masala Potato Chips | `45 g pack`, `90 g bag`, `180 g family pack` |
| Personal Care | Bathing Soap | `1 x 125 g bar`, `4 x 125 g pack` |
| Household | Dishwash Liquid | `250 ml bottle`, `500 ml refill`, `750 ml bottle` |

</details>

---

## Model Evaluation Summary

Each SKU is evaluated on the **last 30 days** using 1-day-ahead **Mean Absolute Error (MAE)** against a 7-day rolling average baseline (`avg_7`). Lower MAE is better.

- **Overall:** `RandomForestRegressor` beat the baseline on **`32 / 42` SKUs**.
- **Strongest improvements** (high weekly/seasonal variance):

| SKU | Baseline MAE | Model MAE | Improvement |
|---|---|---|---|
| Masala Potato Chips (`180 g family pack`) | 5.11 | 2.96 | **-42.1%** |
| Masala Potato Chips (`90 g bag`) | 10.06 | 6.37 | **-36.7%** |
| Masala Potato Chips (`45 g pack`) | 10.19 | 6.55 | **-35.7%** |
| Basmati Rice (`1 kg bag`) | 7.00 | 4.68 | **-33.1%** |
| Basmati Rice (`5 kg bag`) | 7.02 | 5.23 | **-25.5%** |
| Sunflower Cooking Oil (`1 L bottle`) | 9.21 | 6.88 | **-25.3%** |

- **Where the baseline was close/slightly ahead:** Steady low-variance daily items (e.g., `Fresh Full-Cream Milk`, `Bathing Soap`, `Assam Leaf Tea 250 g / 500 g`), since `discount_pct` and `is_holiday` are not yet included as model features.

---

## Quick Start (Run Locally)

### 1. Create a virtual environment & install dependencies

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the pipeline

```bash
python src/generate_data.py   # Generates data/sales.csv (30,702 rows, 42 SKUs)
python src/load_data.py       # Cleans and loads data/shop.db (SQLite)
python src/forecast.py        # Evaluates all 42 SKUs (baseline vs model MAE)
```

### 3. Launch the dashboard

```bash
streamlit run app.py
```

Open **`http://localhost:9500`** in your browser *(press Enter once if Streamlit prompts for an email on first launch)*. Press `Ctrl+C` to stop the server.

---

## Useful SQL Queries

<details>
<summary><strong>Explore data/shop.db with SQL</strong></summary>

```sql
-- Top 10 SKUs by total revenue
SELECT product_id, product, unit, SUM(quantity) AS total_units, ROUND(SUM(revenue), 2) AS total_revenue
FROM sales
GROUP BY product_id, product, unit
ORDER BY total_revenue DESC
LIMIT 10;

-- Average daily demand: Weekdays vs Weekends vs Holidays
SELECT
    CASE
        WHEN is_holiday = 1 THEN 'Holiday'
        WHEN is_weekend = 1 THEN 'Weekend'
        ELSE 'Weekday'
    END AS day_type,
    ROUND(AVG(quantity), 2) AS avg_units,
    ROUND(AVG(revenue), 2) AS avg_revenue
FROM sales
GROUP BY day_type;

-- Monthly revenue trend
SELECT strftime('%Y-%m', date) AS month, ROUND(SUM(revenue), 2) AS monthly_revenue
FROM sales
GROUP BY month
ORDER BY month;
```

</details>

---

## Project Structure

```text
StockSense-Sales-Forecasting-and-Restock-Alert-Dashboard/
├── .streamlit/
│   └── config.toml          # Local-only Streamlit config (localhost:9500)
├── data/
│   ├── .gitkeep             # Keeps folder tracked (CSV & DB are gitignored)
│   ├── sales.csv            # Generated locally (30,702 rows x 11 cols)
│   └── shop.db              # Generated SQLite database (sales table)
├── src/
│   ├── generate_data.py     # Multi-SKU synthetic sales data generator
│   ├── load_data.py         # Data validation, deduplication & SQLite loader
│   └── forecast.py          # Leak-free features, training, MAE eval & forecasting
├── app.py                   # Interactive Streamlit dashboard
├── requirements.txt         # Python dependencies
├── .gitignore
├── LICENSE
└── README.md
```

---

## Next Improvements

- Add `is_holiday` and `discount_pct` as model features to capture promotional and festive spikes.
- Add multi-step (7-day and 30-day) horizon evaluation alongside 1-day-ahead MAE.
- Support CSV upload in the dashboard so users can plug in real shop data.
- Add low-stock overview across all 42 SKUs in one prioritized restock table.

## License

Licensed under the [MIT License](LICENSE).
