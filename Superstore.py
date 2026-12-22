
import streamlit as st
import pandas as pd
import plotly.express as px

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Superstore Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data(file):
    df = pd.read_csv(file)

    df["Order Date"] = pd.to_datetime(
        df["Order Date"], dayfirst=True, errors="coerce"
    )
    df["Ship Date"] = pd.to_datetime(
        df["Ship Date"], dayfirst=True, errors="coerce"
    )

    df["Sales"] = pd.to_numeric(
        df["Sales"], errors="coerce"
    )

    df.dropna(subset=["Order Date", "Sales"], inplace=True)

    return df


# ---------------- SIDEBAR ----------------
st.sidebar.title("📊 Superstore Analytics")

uploaded_file = st.sidebar.file_uploader(
    "Upload Dataset CSV",
    type=["csv"]
)

if uploaded_file is not None:
    df = load_data(uploaded_file)
else:
    try:
        df = load_data("train.csv")
    except FileNotFoundError:
        st.info("Please upload your train.csv dataset.")
        st.stop()


# ---------------- TITLE ----------------
st.title("📊 Superstore Sales Dashboard")
st.markdown(
    "Analyze sales performance, products and customer segments."
)

st.divider()

# ---------------- FILTERS ----------------
st.sidebar.header("Filters")

start_date = df["Order Date"].min().date()
end_date = df["Order Date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(start_date, end_date),
    min_value=start_date,
    max_value=end_date
)

regions = sorted(df["Region"].dropna().unique())
selected_regions = st.sidebar.multiselect(
    "Select Region", regions, default=regions
)

categories = sorted(df["Category"].dropna().unique())
selected_categories = st.sidebar.multiselect(
    "Select Category", categories, default=categories
)

segments = sorted(df["Segment"].dropna().unique())
selected_segments = st.sidebar.multiselect(
    "Select Customer Segment", segments, default=segments
)

ship_modes = sorted(df["Ship Mode"].dropna().unique())
selected_ship_modes = st.sidebar.multiselect(
    "Select Ship Mode", ship_modes, default=ship_modes
)

# ---------------- APPLY FILTERS ----------------
filtered_df = df.copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        filtered_df["Order Date"].dt.date.between(
            date_range[0], date_range[1]
        )
    ]

filtered_df = filtered_df[
    (filtered_df["Region"].isin(selected_regions)) &
    (filtered_df["Category"].isin(selected_categories)) &
    (filtered_df["Segment"].isin(selected_segments)) &
    (filtered_df["Ship Mode"].isin(selected_ship_modes))
]

if filtered_df.empty:
    st.warning("No data found for selected filters.")
    st.stop()

# ---------------- KPI CARDS ----------------
total_sales = filtered_df["Sales"].sum()

total_orders = filtered_df["Order ID"].nunique()

total_customers = filtered_df["Customer ID"].nunique()

avg_order_value = (
    total_sales / total_orders if total_orders else 0
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "💰 Total Sales",
    f"${total_sales:,.2f}"
)

col2.metric(
    "📦 Total Orders",
    f"{total_orders:,}"
)

col3.metric(
    "👥 Total Customers",
    f"{total_customers:,}"
)

col4.metric(
    "📈 Average Order Value",
    f"${avg_order_value:,.2f}"
)

st.divider()

# ---------------- SALES TREND ----------------
st.subheader("📈 Monthly Sales Trend")

monthly_sales = (
    filtered_df
    .set_index("Order Date")
    .resample("MS")["Sales"]
    .sum()
    .reset_index()
)

fig = px.line(
    monthly_sales,
    x="Order Date",
    y="Sales",
    markers=True,
    title="Monthly Sales Performance",
    template="plotly_white"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- CATEGORY & REGION ----------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📊 Sales by Category")

    category_sales = (
        filtered_df.groupby("Category")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        category_sales,
        names="Category",
        values="Sales",
        hole=0.45
    )

    st.plotly_chart(fig, use_container_width=True)


with col2:
    st.subheader("🌎 Sales by Region")

    region_sales = (
        filtered_df.groupby("Region")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        region_sales,
        x="Region",
        y="Sales",
        color="Region",
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- SUB CATEGORY ----------------
st.subheader("📦 Sub-Category Sales")

sub_sales = (
    filtered_df.groupby("Sub-Category")["Sales"]
    .sum()
    .reset_index()
    .sort_values("Sales", ascending=True)
)

fig = px.bar(
    sub_sales,
    x="Sales",
    y="Sub-Category",
    orientation="h",
    template="plotly_white",
    title="Sales by Sub-Category"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- TOP PRODUCTS ----------------
st.subheader("🏆 Top 10 Products")

top_products = (
    filtered_df.groupby("Product Name")["Sales"]
    .sum()
    .nlargest(10)
    .reset_index()
    .sort_values("Sales")
)

fig = px.bar(
    top_products,
    x="Sales",
    y="Product Name",
    orientation="h",
    color="Sales",
    template="plotly_white"
)

st.plotly_chart(fig, use_container_width=True)

# ---------------- CUSTOMER SEGMENT ----------------
col1, col2 = st.columns(2)

with col1:
    st.subheader("👥 Customer Segment")

    segment_sales = (
        filtered_df.groupby("Segment")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.pie(
        segment_sales,
        names="Segment",
        values="Sales",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🚚 Shipping Mode")

    shipping = (
        filtered_df.groupby("Ship Mode")["Sales"]
        .sum()
        .reset_index()
    )

    fig = px.bar(
        shipping,
        x="Ship Mode",
        y="Sales",
        color="Ship Mode"
    )

    st.plotly_chart(fig, use_container_width=True)

# ---------------- DATA TABLE ----------------
st.divider()

st.subheader("📋 Sales Data")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# ---------------- DOWNLOAD ----------------
csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Dataset",
    data=csv,
    file_name="filtered_superstore_sales.csv",
    mime="text/csv"
)

st.caption("Superstore Sales Dashboard | Built with Python & Streamlit")
