from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Supermart Grocery Sales Dashboard", page_icon="🛒", layout="wide")
DATA_FILE = Path(__file__).resolve().parent / "Supermart_Grocery_Sales.csv"

@st.cache_data(show_spinner="Loading and checking the sales dataset...")
def load_data(file_path: str) -> pd.DataFrame:
    data = pd.read_csv(file_path)
    required = ["Order ID", "Category", "Sub Category", "City", "Order Date", "Region", "Sales", "Discount", "Profit", "State"]
    missing_columns = [column for column in required if column not in data.columns]
    if missing_columns:
        raise ValueError("The CSV is missing required columns: " + ", ".join(missing_columns))
    data["Order Date"] = pd.to_datetime(data["Order Date"], format="%d-%m-%Y", errors="coerce")
    for column in ["Sales", "Profit", "Discount"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
    data = data.dropna(subset=["Order ID", "Order Date", "Category", "Sub Category", "City", "Region", "State", "Sales", "Profit", "Discount"]).copy()
    data["Year"] = data["Order Date"].dt.year
    data["Month"] = data["Order Date"].dt.to_period("M").astype(str)
    return data

st.title("🛒 Supermart Grocery Sales Dashboard")
st.caption("MCA Data Analytics Project | Sales • Profit • Products • Discounts • Geography")
if not DATA_FILE.exists():
    st.error("Dataset file not found. Keep Supermart_Grocery_Sales.csv in the same folder as app.py.")
    st.stop()
try:
    df = load_data(str(DATA_FILE))
except Exception as error:
    st.error(f"Could not load the dataset: {error}")
    st.stop()
if df.empty:
    st.error("The dataset has no valid records after data validation.")
    st.stop()

st.sidebar.header("Dashboard Filters")
min_date, max_date = df["Order Date"].min().date(), df["Order Date"].max().date()
date_range = st.sidebar.date_input("Order date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

def filter_choices(label: str, column: str):
    options = sorted(df[column].dropna().unique().tolist())
    return st.sidebar.multiselect(label, options, default=options)

selected_categories = filter_choices("Category", "Category")
selected_regions = filter_choices("Region", "Region")
selected_states = filter_choices("State", "State")
selected_cities = filter_choices("City", "City")

filtered = df[
    df["Order Date"].dt.date.between(start_date, end_date)
    & df["Category"].isin(selected_categories)
    & df["Region"].isin(selected_regions)
    & df["State"].isin(selected_states)
    & df["City"].isin(selected_cities)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Change one or more filters in the left panel.")
    st.stop()

sales = filtered["Sales"].sum()
profit = filtered["Profit"].sum()
order_count = filtered["Order ID"].nunique()
average_discount = filtered["Discount"].mean()
profit_margin = profit / sales if sales else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"₹{sales:,.2f}")
c2.metric("Total Profit", f"₹{profit:,.2f}")
c3.metric("Unique Orders", f"{order_count:,}")
c4.metric("Average Discount", f"{average_discount:.2%}")
c5.metric("Profit Margin", f"{profit_margin:.2%}")
st.divider()

overview, products, discounts, geography = st.tabs(["Overview", "Product Analysis", "Discount & Profit", "Geographic Analysis"])

with overview:
    st.subheader("Overall Sales Performance")
    monthly = filtered.groupby("Month", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Month")
    trend = go.Figure()
    trend.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Sales"], mode="lines+markers", name="Sales"))
    trend.add_trace(go.Scatter(x=monthly["Month"], y=monthly["Profit"], mode="lines+markers", name="Profit"))
    trend.update_layout(title="Monthly Sales and Profit", xaxis_title="Month", yaxis_title="Amount (₹)", hovermode="x unified")
    st.plotly_chart(trend, use_container_width=True, key="supermart_chart_1")
    left, right = st.columns(2)
    yearly = filtered.groupby("Year", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    regions = filtered.groupby("Region", as_index=False).agg(Sales=("Sales", "sum")).sort_values("Sales", ascending=False)
    left.plotly_chart(px.bar(yearly, x="Year", y="Sales", title="Sales by Year", text_auto=".2s"), use_container_width=True, key="supermart_chart_2")
    right.plotly_chart(px.bar(regions, x="Region", y="Sales", title="Sales by Region", text_auto=".2s"), use_container_width=True, key="supermart_chart_3")

with products:
    st.subheader("Product Performance")
    categories = filtered.groupby("Category", as_index=False).agg(Orders=("Order ID", "nunique"), Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    subcategories = filtered.groupby("Sub Category", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    left, right = st.columns(2)
    left.plotly_chart(px.bar(categories, x="Category", y="Sales", title="Sales by Category", text_auto=".2s"), use_container_width=True, key="supermart_chart_4")
    right.plotly_chart(px.bar(subcategories, x="Sales", y="Sub Category", orientation="h", title="Sales by Sub-category", text_auto=".2s"), use_container_width=True, key="supermart_chart_5")
    st.markdown("**Category summary**")
    st.dataframe(categories.style.format({"Sales": "₹{:,.2f}", "Profit": "₹{:,.2f}"}), use_container_width=True, hide_index=True)
    st.caption("The supplied data has category and sub-category fields, but no individual product name or SKU field.")

with discounts:
    st.subheader("Discount and Profit Analysis")
    left, right = st.columns(2)
    left.plotly_chart(px.scatter(filtered, x="Discount", y="Profit", color="Category", hover_data=["Order ID", "Sales"], title="Discount vs Profit"), use_container_width=True, key="supermart_chart_6")
    bins = [0, 0.15, 0.20, 0.25, 0.30, 0.36]
    labels = ["10–15%", ">15–20%", ">20–25%", ">25–30%", ">30–36%"]
    band = pd.cut(filtered["Discount"], bins=bins, labels=labels, include_lowest=True)
    band_data = filtered.assign(Discount_Band=band).groupby("Discount_Band", observed=False).agg(Records=("Order ID", "count"), Average_Profit=("Profit", "mean")).reset_index()
    right.plotly_chart(px.bar(band_data, x="Discount_Band", y="Average_Profit", title="Average Profit by Discount Band", text_auto=".2f"), use_container_width=True, key="supermart_chart_7")
    correlation = filtered[["Discount", "Profit"]].corr().iloc[0, 1]
    st.info(f"Discount–profit Pearson correlation for the selected records: {correlation:.3f}. This measures linear association only; it does not prove cause and effect.")

with geography:
    st.subheader("Geographic Performance")
    region_data = filtered.groupby("Region", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    city_data = filtered.groupby("City", as_index=False).agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).sort_values("Sales", ascending=False)
    left, right = st.columns(2)
    left.plotly_chart(px.bar(region_data, x="Region", y="Sales", title="Sales by Region", text_auto=".2s"), use_container_width=True, key="supermart_chart_8")
    right.plotly_chart(px.bar(city_data.head(10), x="Sales", y="City", orientation="h", title="Top 10 Cities by Sales", text_auto=".2s"), use_container_width=True, key="supermart_chart_9")
    st.markdown("**City sales and profit**")
    st.dataframe(city_data.style.format({"Sales": "₹{:,.2f}", "Profit": "₹{:,.2f}"}), use_container_width=True, hide_index=True)
    st.caption("The supplied dataset contains only Tamil Nadu in the State field, so it cannot support comparison between different states.")

st.divider()
st.subheader("Filtered Transaction Records")
st.caption(f"{len(filtered):,} records currently match the filters.")
st.dataframe(filtered.drop(columns=["Year", "Month"]), use_container_width=True, hide_index=True)
st.download_button("Download filtered records (CSV)", filtered.drop(columns=["Year", "Month"]).to_csv(index=False).encode("utf-8"), "supermart_filtered_records.csv", "text/csv")
with st.expander("Project notes and data limitations"):
    st.write("This dashboard follows the four objectives in the supplied SapphireIQ brief: overall sales performance, product performance, profit and discount, and geographic performance.")
    st.write("The dataset has 9,994 records, one state value (Tamil Nadu), and five region labels. North has only one record. Interpret that region carefully. Product-level analysis is limited to category and sub-category because there is no product-name or SKU column.")
