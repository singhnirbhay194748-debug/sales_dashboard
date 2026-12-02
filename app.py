import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Sales Trend Analysis | Trend Trackers", page_icon="📈", layout="wide")

# ---------- Styling ----------
st.markdown("""
<style>
.main {background-color: #f7f9fc;}
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: white; border: 1px solid #e8edf5; padding: 16px; border-radius: 12px;}
div[data-testid="stSidebar"] {background: #101b35;}
div[data-testid="stSidebar"] * {color: white !important;}
h1, h2, h3 {color: #14213d;}
</style>
""", unsafe_allow_html=True)

# ---------- Sample data ----------
@st.cache_data
def make_sample_data():
    rng = np.random.default_rng(12)
    dates = pd.date_range("2024-01-01", "2026-11-30", freq="D")
    products = ["Laptop", "Smartphone", "Headphones", "Monitor", "Keyboard", "Tablet"]
    categories = {"Laptop":"Computers", "Smartphone":"Mobiles", "Headphones":"Accessories",
                  "Monitor":"Computers", "Keyboard":"Accessories", "Tablet":"Mobiles"}
    regions = ["North", "South", "East", "West", "Central"]
    rows = []
    for d in dates:
        n = rng.integers(2, 8)
        for _ in range(n):
            product = rng.choice(products)
            region = rng.choice(regions)
            qty = int(rng.integers(1, 8))
            price = {"Laptop":55000, "Smartphone":26000, "Headphones":2500,
                     "Monitor":12000, "Keyboard":1500, "Tablet":18000}[product]
            seasonal = 1 + 0.18*np.sin((d.dayofyear/365)*2*np.pi) + (0.20 if d.month in [10,11,12] else 0)
            sales = round(price * qty * seasonal * rng.uniform(0.75, 1.25), 2)
            profit = round(sales * rng.uniform(0.08, 0.27), 2)
            rows.append([d, product, categories[product], region, qty, sales, profit])
    return pd.DataFrame(rows, columns=["Date","Product","Category","Region","Quantity","Sales","Profit"])

def clean_data(df):
    df = df.copy()
    required = ["Date", "Sales"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        st.error("Your CSV must contain at least these columns: Date and Sales. Missing: " + ", ".join(missing))
        st.stop()
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Sales"] = pd.to_numeric(df["Sales"], errors="coerce")
    df = df.dropna(subset=["Date", "Sales"])
    for c in ["Profit", "Quantity"]:
        if c not in df.columns:
            df[c] = 0
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)
    for c in ["Product", "Category", "Region"]:
        if c not in df.columns:
            df[c] = "Not specified"
        df[c] = df[c].fillna("Not specified").astype(str)
    return df

st.title("📈 Sales Trend Analysis")
st.markdown("**TREND TRACKERS**  |  Turning sales data into actionable business insights")
st.caption("Interactive analytics dashboard built with Python, Streamlit, Pandas and Plotly.")

with st.sidebar:
    st.markdown("## ⚙️ Dashboard Controls")
    uploaded = st.file_uploader("Upload sales data (CSV)", type=["csv"])
    st.markdown("---")
    st.markdown("### About this dashboard")
    st.write("Explore revenue trends, product performance, regional contribution and profitability.")
    st.markdown("**Required CSV columns:** `Date`, `Sales`")
    st.markdown("**Optional columns:** `Product`, `Category`, `Region`, `Quantity`, `Profit`")
    st.markdown("---")
    st.caption("Trend Trackers • Sales Analytics")

if uploaded:
    raw = pd.read_csv(uploaded)
    data_source = uploaded.name
else:
    raw = make_sample_data()
    data_source = "Built-in sample dataset"

df = clean_data(raw)
min_date, max_date = df["Date"].min().date(), df["Date"].max().date()

with st.sidebar:
    date_range = st.date_input("Select date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date, end_date = min_date, max_date
    regions = sorted(df["Region"].unique())
    products = sorted(df["Product"].unique())
    selected_regions = st.multiselect("Region", regions, default=regions)
    selected_products = st.multiselect("Product", products, default=products)

filtered = df[
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date) &
    (df["Region"].isin(selected_regions)) &
    (df["Product"].isin(selected_products))
].copy()

if filtered.empty:
    st.warning("No records match these filters. Please change the date range, region or product.")
    st.stop()

# ---------- KPI cards ----------
total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
total_qty = filtered["Quantity"].sum()
orders = len(filtered)
margin = (total_profit / total_sales * 100) if total_sales else 0

st.caption(f"Data source: {data_source}  •  {len(filtered):,} records after filters")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"₹{total_sales:,.0f}")
k2.metric("Total Profit", f"₹{total_profit:,.0f}")
k3.metric("Units Sold", f"{total_qty:,.0f}")
k4.metric("Sales Records", f"{orders:,}")
k5.metric("Profit Margin", f"{margin:.1f}%")

st.markdown("---")
tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🛍️ Product Insights", "🌍 Regional Analysis", "📋 Data Explorer"])

with tab1:
    st.subheader("Sales performance over time")
    freq = st.selectbox("Trend interval", ["Daily", "Monthly", "Quarterly"], index=1, key="freq")
    rule = {"Daily":"D", "Monthly":"MS", "Quarterly":"QS"}[freq]
    trend = filtered.set_index("Date").resample(rule).agg(Sales=("Sales","sum"), Profit=("Profit","sum")).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=trend["Date"], y=trend["Sales"], mode="lines+markers", name="Sales", line=dict(width=3)))
    fig.add_trace(go.Scatter(x=trend["Date"], y=trend["Profit"], mode="lines", name="Profit", yaxis="y2"))
    fig.update_layout(template="plotly_white", height=410, hovermode="x unified",
                      yaxis=dict(title="Sales (₹)"), yaxis2=dict(title="Profit (₹)", overlaying="y", side="right"),
                      legend=dict(orientation="h", y=1.12))
    st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        monthly = filtered.assign(Month=filtered["Date"].dt.month_name()).groupby("Month", as_index=False)["Sales"].sum()
        order = ["January","February","March","April","May","June","July","August","September","October","November","December"]
        monthly["Month"] = pd.Categorical(monthly["Month"], categories=order, ordered=True)
        monthly = monthly.sort_values("Month")
        fig2 = px.bar(monthly, x="Month", y="Sales", title="Sales by month", template="plotly_white",
                      color="Sales", color_continuous_scale="Blues")
        st.plotly_chart(fig2, use_container_width=True)
    with right:
        fig3 = px.histogram(filtered, x="Sales", nbins=30, title="Distribution of sales values",
                            template="plotly_white", color_discrete_sequence=["#3b82f6"])
        st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader("Which products drive performance?")
    product_perf = filtered.groupby("Product", as_index=False).agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Units=("Quantity","sum"))
    a, b = st.columns(2)
    with a:
        fig = px.bar(product_perf.sort_values("Sales", ascending=True), x="Sales", y="Product", orientation="h",
                     title="Sales by product", template="plotly_white", color="Sales", color_continuous_scale="Teal")
        st.plotly_chart(fig, use_container_width=True)
    with b:
        fig = px.pie(product_perf, names="Product", values="Sales", hole=0.48, title="Sales share by product",
                     template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("**Product performance table**")
    st.dataframe(product_perf.sort_values("Sales", ascending=False).style.format(
        {"Sales":"₹{:,.2f}", "Profit":"₹{:,.2f}", "Units":"{:,.0f}"}), use_container_width=True)

with tab3:
    st.subheader("Regional sales comparison")
    region_perf = filtered.groupby("Region", as_index=False).agg(Sales=("Sales","sum"), Profit=("Profit","sum"), Units=("Quantity","sum"))
    a, b = st.columns(2)
    with a:
        fig = px.bar(region_perf.sort_values("Sales", ascending=False), x="Region", y="Sales",
                     title="Sales by region", template="plotly_white", color="Sales", color_continuous_scale="Viridis")
        st.plotly_chart(fig, use_container_width=True)
    with b:
        fig = px.scatter(region_perf, x="Sales", y="Profit", size="Units", color="Region",
                         title="Regional sales vs profit", template="plotly_white", hover_name="Region")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(region_perf.sort_values("Sales", ascending=False), use_container_width=True)

with tab4:
    st.subheader("Explore filtered records")
    search = st.text_input("Search product, category or region")
    view = filtered.copy()
    if search:
        mask = view[["Product","Category","Region"]].astype(str).apply(
            lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        view = view[mask]
    st.dataframe(view.sort_values("Date", ascending=False), use_container_width=True, height=420)
    csv = view.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv, "filtered_sales_data.csv", "text/csv")

st.markdown("---")
st.markdown("### 💡 Business Insights")
best_product = product_perf.sort_values("Sales", ascending=False).iloc[0]
best_region = filtered.groupby("Region")["Sales"].sum().idxmax()
st.write(f"- **Top product:** {best_product['Product']} generated ₹{best_product['Sales']:,.0f} in sales.")
st.write(f"- **Top region:** {best_region} contributed the highest sales in the selected period.")
st.write(f"- **Profitability:** The overall profit margin for the filtered data is {margin:.1f}%.")
st.caption("Note: If you use the built-in sample dataset, the figures are illustrative. Upload your own CSV for actual business analysis.")
