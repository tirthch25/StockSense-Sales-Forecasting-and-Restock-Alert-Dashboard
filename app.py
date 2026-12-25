import sys
import pandas as pd
import streamlit as st

sys.path.append("src")
from forecast import load, daily_series, forecast

st.title("Sales Forecasting Dashboard")
df = load()

col_cat, col_prod, col_size, col_day = st.columns(4)

categories = ["All"] + sorted(df["category"].unique().tolist())
category = col_cat.selectbox("Category", categories)
cat_df = df if category == "All" else df[df["category"] == category]

product_names = sorted(cat_df["product"].unique().tolist())
product = col_prod.selectbox("Product", product_names)
prod_df = cat_df[cat_df["product"] == product]

variants = (
    prod_df[["product_id", "unit", "unit_price", "category"]]
    .drop_duplicates()
    .sort_values("product_id")
)
size_labels = {
    row.product_id: f"{row.unit} ({row.unit_price:,.2f})"
    for row in variants.itertuples()
}
product_id = col_size.selectbox(
    "Pack / Unit Size",
    options=variants["product_id"].tolist(),
    format_func=lambda pid: size_labels[pid],
)

day_filter = col_day.selectbox(
    "Day Type",
    options=["All Days", "Weekdays", "Weekends", "Holidays"],
)

info = variants[variants["product_id"] == product_id].iloc[0]
unit = info["unit"]
unit_price = float(info["unit_price"])

m_id, m_cat, m_price = st.columns(3)
m_id.metric("SKU ID", product_id)
m_cat.metric("Category", info["category"])
m_price.metric("Unit Price", f"{unit_price:,.2f}")

sku_df = df[df["product_id"] == product_id].sort_values("date")


def filter_by_day_type(frame, selection):
    if selection == "Weekdays":
        return frame[(frame["is_weekend"] == 0) & (frame["is_holiday"] == 0)]
    if selection == "Weekends":
        return frame[frame["is_weekend"] == 1]
    if selection == "Holidays":
        return frame[frame["is_holiday"] == 1]
    return frame


filtered_sku_df = filter_by_day_type(sku_df, day_filter)

# Sales comparison across Weekdays / Weekends / Holidays
st.subheader(f"Sales by day type — {product} ({unit})")
summary_rows = []
for label in ["Weekdays", "Weekends", "Holidays"]:
    part = filter_by_day_type(sku_df, label)
    summary_rows.append(
        {
            "Day Type": label,
            "Days": len(part),
            "Avg Units / Day": round(float(part["quantity"].mean()), 2) if len(part) else 0.0,
            "Total Units": int(part["quantity"].sum()),
            "Total Revenue": round(float(part["revenue"].sum()), 2),
        }
    )
summary_df = pd.DataFrame(summary_rows)
st.dataframe(summary_df, width="stretch", hide_index=True)

# Filtered historical chart and stats
f1, f2, f3, f4 = st.columns(4)
f1.metric(f"{day_filter} count", len(filtered_sku_df))
f2.metric(
    "Avg units / day",
    f"{filtered_sku_df['quantity'].mean():.1f}" if len(filtered_sku_df) else "0.0",
)
f3.metric("Total units", f"{int(filtered_sku_df['quantity'].sum()):,}")
f4.metric("Total revenue", f"{filtered_sku_df['revenue'].sum():,.2f}")

chart_data = (
    filtered_sku_df.set_index("date")["quantity"].tail(90)
    if day_filter != "Holidays"
    else filtered_sku_df.set_index("date")["quantity"]
)
chart_title = (
    f"Last 90 days — {product} ({unit})"
    if day_filter == "All Days"
    else f"Sales on {day_filter} — {product} ({unit})"
)
st.subheader(chart_title)
if len(chart_data):
    st.line_chart(chart_data)
else:
    st.info(f"No records found for {day_filter}.")

# Forecast always uses the full continuous daily history to prevent distortion
stock = st.number_input(f"Stock on hand — {product} ({unit})", min_value=0, value=100)
s = daily_series(df, product_id)
pred = forecast(s)
st.subheader(f"Next 30 days forecast — {product} ({unit})")
st.caption("Forecast always trains on full continuous daily history.")
st.line_chart(pred)

week = int(round(pred[:7].sum()))
est_revenue = week * unit_price
k1, k2 = st.columns(2)
k1.metric("Expected demand, next 7 days", f"{week} units")
k2.metric("Est. 7-day gross value", f"{est_revenue:,.2f}")

if week > stock:
    shortfall = week - stock
    st.error(
        f"Restock: you are short by about {shortfall} units of {product} ({unit}) "
        f"(est. value {shortfall * unit_price:,.2f})."
    )
else:
    st.success(f"Stock is enough for 7 days of {product} ({unit}).")

with st.expander(f"Sales records ({day_filter}) for this pack size"):
    recent = (
        filtered_sku_df.sort_values("date", ascending=False)
        .head(30)
        .reset_index(drop=True)
    )
    st.dataframe(recent, width="stretch", hide_index=True)
