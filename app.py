
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# -----------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Sales Analytics Dashboard")
st.write("Analyze, visualize and understand business sales data.")

sns.set_theme(style="whitegrid")


# -----------------------------------
# 2. SAMPLE DATA
# -----------------------------------

def load_sample_data():

    data = {
        "Order_ID": [101, 102, 103, 104, 105,
                     106, 107, 108, 109, 110],

        "Date": [
            "2026-01-05", "2026-01-10",
            "2026-01-15", "2026-02-02",
            "2026-02-12", "2026-02-20",
            "2026-03-05", "2026-03-12",
            "2026-03-18", "2026-03-25"
        ],

        "Product": [
            "Laptop", "Mouse", "Keyboard",
            "Mobile", "Monitor", "Mouse",
            "Laptop", "Keyboard", "Mobile",
            "Monitor"
        ],

        "Category": [
            "Electronics", "Accessories",
            "Accessories", "Electronics",
            "Electronics", "Accessories",
            "Electronics", "Accessories",
            "Electronics", "Electronics"
        ],

        "Quantity": [2, 5, 3, 2, 1, 10, 1, 4, 3, 2],

        "Price": [
            45000, 500, 1200, 18000, 12000,
            500, 45000, 1200, 18000, 12000
        ],

        "Region": [
            "Chennai", "Coimbatore", "Chennai",
            "Madurai", "Trichy", "Chennai",
            "Salem", "Coimbatore", "Chennai",
            "Madurai"
        ]
    }

    return pd.DataFrame(data)


# -----------------------------------
# 3. DATA UPLOAD
# -----------------------------------

st.sidebar.header("📁 Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Upload your sales CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        original_df = pd.read_csv(uploaded_file)
        data_source = "Uploaded CSV"

    except Exception as e:
        st.error(f"Unable to read CSV file: {e}")
        st.stop()

else:

    original_df = load_sample_data()
    data_source = "Sample Dataset"

st.caption(f"Data source: {data_source}")


# -----------------------------------
# 4. DATA VALIDATION
# -----------------------------------

required_columns = [
    "Order_ID",
    "Date",
    "Product",
    "Category",
    "Quantity",
    "Price",
    "Region"
]

missing_columns = [
    col for col in required_columns
    if col not in original_df.columns
]

if missing_columns:

    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )

    st.info(
        "Required columns: "
        + ", ".join(required_columns)
    )

    st.stop()


# -----------------------------------
# 5. DATA CLEANING
# -----------------------------------

df = original_df.copy()

# Convert columns into correct data types

df["Date"] = pd.to_datetime(
    df["Date"],
    errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"],
    errors="coerce"
)

df["Price"] = pd.to_numeric(
    df["Price"],
    errors="coerce"
)

# Replace empty text values with missing values

text_columns = ["Product", "Category", "Region"]

for col in text_columns:

    df[col] = df[col].replace(
        r"^\s*$",
        pd.NA,
        regex=True
    )

# Count missing values before cleaning

missing_report = df.isnull().sum()

# Remove rows with invalid important values

df = df.dropna(
    subset=[
        "Order_ID",
        "Date",
        "Product",
        "Category",
        "Quantity",
        "Price",
        "Region"
    ]
)

# Remove invalid negative or zero values

df = df[
    (df["Quantity"] > 0) &
    (df["Price"] >= 0)
]

# Calculate revenue

df["Revenue"] = df["Quantity"] * df["Price"]

if df.empty:

    st.error("No valid sales records available after cleaning.")
    st.stop()


# -----------------------------------
# 6. SIDEBAR FILTERS
# -----------------------------------

st.sidebar.header("🔍 Sales Filters")

regions = sorted(df["Region"].unique())

selected_regions = st.sidebar.multiselect(
    "Select Region",
    regions,
    default=regions
)

categories = sorted(df["Category"].unique())

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

start_date = df["Date"].min().date()
end_date = df["Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Select Date Range",
    value=(start_date, end_date),
    min_value=start_date,
    max_value=end_date
)

if len(selected_dates) == 2:

    start_selected, end_selected = selected_dates

    filtered_df = df[
        (df["Region"].isin(selected_regions)) &
        (df["Category"].isin(selected_categories)) &
        (df["Date"].dt.date >= start_selected) &
        (df["Date"].dt.date <= end_selected)
    ]

else:

    filtered_df = df[
        (df["Region"].isin(selected_regions)) &
        (df["Category"].isin(selected_categories))
    ]


# -----------------------------------
# 7. DASHBOARD OVERVIEW
# -----------------------------------

st.header("📈 Business Overview")

if filtered_df.empty:

    st.warning("No records match the selected filters.")

else:

    total_revenue = filtered_df["Revenue"].sum()

    total_orders = filtered_df["Order_ID"].nunique()

    total_quantity = filtered_df["Quantity"].sum()

    average_order_value = (
        total_revenue / total_orders
        if total_orders > 0 else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Revenue",
        f"₹{total_revenue:,.2f}"
    )

    col2.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col3.metric(
        "Total Quantity",
        f"{total_quantity:,.0f}"
    )

    col4.metric(
        "Average Order Value",
        f"₹{average_order_value:,.2f}"
    )


    # -----------------------------------
    # 8. SALES DATA TABLE
    # -----------------------------------

    st.header("📋 Sales Records")

    st.dataframe(
        filtered_df,
        use_container_width=True
    )


    # -----------------------------------
    # 9. PRODUCT-WISE REVENUE
    # -----------------------------------

    st.header("🏆 Product-wise Revenue")

    product_sales = (
        filtered_df.groupby("Product")["Revenue"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(10, 4))

    sns.barplot(
        x=product_sales.index,
        y=product_sales.values,
        ax=ax
    )

    ax.set_title("Revenue by Product")
    ax.set_xlabel("Product")
    ax.set_ylabel("Revenue (₹)")

    plt.xticks(rotation=30)
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


    # -----------------------------------
    # 10. CATEGORY-WISE SALES
    # -----------------------------------

    st.header("📊 Category-wise Sales")

    category_sales = (
        filtered_df.groupby("Category")["Revenue"]
        .sum()
    )

    fig, ax = plt.subplots(figsize=(6, 5))

    ax.pie(
        category_sales.values,
        labels=category_sales.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax.set_title("Revenue Distribution by Category")

    st.pyplot(fig)
    plt.close(fig)


    # -----------------------------------
    # 11. MONTHLY SALES ANALYSIS
    # -----------------------------------

    st.header("📅 Monthly Sales Trend")

    monthly_df = filtered_df.copy()

    monthly_df["Month"] = (
        monthly_df["Date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_sales = (
        monthly_df.groupby("Month")["Revenue"]
        .sum()
        .sort_index()
    )

    fig, ax = plt.subplots(figsize=(10, 4))

    sns.lineplot(
        x=monthly_sales.index,
        y=monthly_sales.values,
        marker="o",
        ax=ax
    )

    ax.set_title("Monthly Revenue Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (₹)")

    plt.xticks(rotation=30)
    plt.tight_layout()

    st.pyplot(fig)
    plt.close(fig)


    # -----------------------------------
    # 12. TOP PERFORMING PRODUCTS
    # -----------------------------------

    st.header("⭐ Top Performing Products")

    top_products = (
        filtered_df.groupby("Product")["Revenue"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
    )

    top_products.columns = [
        "Product",
        "Total Revenue"
    ]

    st.dataframe(
        top_products,
        use_container_width=True
    )


    # -----------------------------------
    # 13. DATA QUALITY REPORT
    # -----------------------------------

    st.header("🧹 Data Quality Report")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Missing Values Before Cleaning")

        missing_df = (
            missing_report
            .reset_index()
        )

        missing_df.columns = [
            "Column",
            "Missing Values"
        ]

        st.dataframe(
            missing_df,
            use_container_width=True
        )

    with col2:

        st.subheader("Cleaning Summary")

        original_rows = len(original_df)
        cleaned_rows = len(df)
        removed_rows = original_rows - cleaned_rows

        st.metric("Original Rows", original_rows)
        st.metric("Valid Rows", cleaned_rows)
        st.metric("Removed Rows", removed_rows)


    # -----------------------------------
    # 14. DOWNLOAD REPORT
    # -----------------------------------

    st.header("⬇️ Download Reports")

    csv_data = filtered_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Sales CSV",
        data=csv_data,
        file_name="sales_analysis_report.csv",
        mime="text/csv"
    )

    st.success("Sales analysis completed successfully!")


# -----------------------------------
# 15. FOOTER
# -----------------------------------

st.divider()

st.caption(
    "Sales Analytics Dashboard | Built using Python, "
    "Pandas, Matplotlib, Seaborn and Streamlit"
)
