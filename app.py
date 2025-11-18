import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.colors as colors

# ------------------------------------------------------------
# PAGE CONFIG (DARK THEME)
# ------------------------------------------------------------
st.set_page_config(page_title="Superstore E-Commerce Dashboard",
                   layout="wide")

# Custom Dark CSS + Sidebar Dark Background
dark_style = """
<style>
    body {
        background-color: #1E1E1E;
        color: white;
    }
    .stApp {
        background-color: #1E1E1E;
    }
    .css-10trblm, .css-1d391kg, .css-1h76h7p {
        color: white !important;
    }

    /* 🌑 SIDEBAR DARK BACKGROUND */
    [data-testid="stSidebar"] {
        background-color: #111111 !important;
    }

    /* Sidebar Text Color */
    [data-testid="stSidebar"] * {
        color: white !important;
    }
</style>
"""
st.markdown(dark_style, unsafe_allow_html=True)

# -------------------------
# TITLE
# -------------------------
st.markdown('<h1 style="color:#FFD700;">📦 Superstore Sales & Profit Dashboard</h1>', unsafe_allow_html=True)

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------
data = pd.read_csv("data/ecommrece_store.csv", encoding='latin-1')

# ------------------------------------------------------------
# CLEAN + CONVERT DATE COLUMNS
# ------------------------------------------------------------
data['Order Date'] = pd.to_datetime(data['Order Date'])
data['Ship Date'] = pd.to_datetime(data['Ship Date'])

# ------------------------------------------------------------
# ADD NEW DATE COLUMNS
# ------------------------------------------------------------
data['Order Month'] = data['Order Date'].dt.month
data['Order Year'] = data['Order Date'].dt.year
data['Order Day of Week'] = data['Order Date'].dt.dayofweek
data['Order Week'] = data['Order Date'].dt.isocalendar().week

# ------------------------------------------------------------
# FILTER SIDEBAR
# ------------------------------------------------------------
st.sidebar.header("🔍 Filters")

years = st.sidebar.multiselect(
    "Select Year:",
    sorted(data['Order Year'].unique()),
    default=sorted(data['Order Year'].unique())
)

months = st.sidebar.multiselect(
    "Select Month:",
    sorted(data['Order Month'].unique()),
    default=sorted(data['Order Month'].unique())
)

categories = st.sidebar.multiselect(
    "Select Category:",
    sorted(data['Category'].unique()),
    default=sorted(data['Category'].unique())
)

segments = st.sidebar.multiselect(
    "Select Customer Segment:",
    sorted(data['Segment'].unique()),
    default=sorted(data['Segment'].unique())
)

# APPLY FILTERS
filtered = data[
    (data['Order Year'].isin(years)) &
    (data['Order Month'].isin(months)) &
    (data['Category'].isin(categories)) &
    (data['Segment'].isin(segments))
]

# ------------------------------------------------------------
# TOP METRICS (FIXED)
# ------------------------------------------------------------
total_sales = float(filtered['Sales'].sum()) if not filtered.empty else 0.0
total_profit = float(filtered['Profit'].sum()) if not filtered.empty else 0.0
total_orders = filtered['Order ID'].nunique() if not filtered.empty else 0

col1, col2, col3 = st.columns(3)
col1.markdown(f'<h3 style="color:#00FF00;">💰 Total Sales: ${total_sales:,.2f}</h3>', unsafe_allow_html=True)
col2.markdown(f'<h3 style="color:#00FF00;">📈 Total Profit: ${total_profit:,.2f}</h3>', unsafe_allow_html=True)
col3.markdown(f'<h3 style="color:#00FF00;">🛒 Total Orders: {total_orders}</h3>', unsafe_allow_html=True)

# ------------------------------------------------------------
# MONTHLY SALES ANALYSIS
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">📊 Monthly Sales Analysis</h2>', unsafe_allow_html=True)
sales_by_month = filtered.groupby('Order Month')['Sales'].sum().reset_index()

fig_monthly_sales = px.line(
    sales_by_month, x='Order Month', y='Sales',
    markers=True, title="Monthly Sales Trend",
    template="plotly_dark"
)
st.plotly_chart(fig_monthly_sales, use_container_width=True)

# ------------------------------------------------------------
# WEEKLY SALES ANALYSIS
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">📆 Weekly Sales Analysis</h2>', unsafe_allow_html=True)
weekly_sales = filtered.groupby('Order Week')['Sales'].sum().reset_index()

fig_weekly_sales = px.area(
    weekly_sales, x='Order Week', y='Sales',
    title="Weekly Sales Trend", template="plotly_dark"
)
st.plotly_chart(fig_weekly_sales, use_container_width=True)

# ------------------------------------------------------------
# SALES BY CATEGORY
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">📚 Sales by Category</h2>', unsafe_allow_html=True)
sales_by_cat = filtered.groupby('Category')['Sales'].sum().reset_index()

fig_cat = px.pie(
    sales_by_cat, values='Sales', names='Category',
    hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel,
    title="Sales Distribution by Category", template="plotly_dark"
)
st.plotly_chart(fig_cat, use_container_width=True)

# ------------------------------------------------------------
# SALES BY SUB-CATEGORY
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">📦 Sales by Sub-Category</h2>', unsafe_allow_html=True)
sales_by_sub = filtered.groupby('Sub-Category')['Sales'].sum().reset_index()

fig_sub = px.bar(
    sales_by_sub, x='Sub-Category', y='Sales',
    title="Sales by Sub-Category", template="plotly_dark"
)
st.plotly_chart(fig_sub, use_container_width=True)

# ------------------------------------------------------------
# SAFE SUNBURST
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">🌞 Sales Sunburst Chart</h2>', unsafe_allow_html=True)
if filtered.empty:
    st.warning("⚠️ No data available for selected filters.")
else:
    try:
        fig_sun = px.sunburst(
            filtered,
            path=['Category', 'Sub-Category', 'Product Name'],
            values='Sales',
            color='Category',
            title="Hierarchical Sales Breakdown",
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig_sun, use_container_width=True)
    except Exception:
        st.error("⚠️ Unable to generate sunburst chart for the selected filters.")

# ------------------------------------------------------------
# MONTHLY PROFIT ANALYSIS
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">💵 Monthly Profit Analysis</h2>', unsafe_allow_html=True)
profit_by_month = filtered.groupby('Order Month')['Profit'].sum().reset_index()

fig_profit_month = px.line(
    profit_by_month, x='Order Month', y='Profit',
    markers=True, title="Monthly Profit Trend",
    template="plotly_dark"
)
st.plotly_chart(fig_profit_month, use_container_width=True)

# ------------------------------------------------------------
# PROFIT BY CATEGORY
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">🏷️ Profit by Category</h2>', unsafe_allow_html=True)
profit_by_cat = filtered.groupby('Category')['Profit'].sum().reset_index()

fig_profit_cat = px.pie(
    profit_by_cat, values='Profit', names='Category',
    hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel,
    title="Profit Share by Category", template="plotly_dark"
)
st.plotly_chart(fig_profit_cat, use_container_width=True)

# ------------------------------------------------------------
# PROFIT BY SUB-CATEGORY
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">📦 Profit by Sub-Category</h2>', unsafe_allow_html=True)
profit_by_sub = filtered.groupby('Sub-Category')['Profit'].sum().reset_index()

fig_profit_sub = px.bar(
    profit_by_sub, x='Sub-Category', y='Profit',
    title="Profit by Sub-Category", template="plotly_dark"
)
st.plotly_chart(fig_profit_sub, use_container_width=True)

# ------------------------------------------------------------
# SEGMENT ANALYSIS
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">👥 Sales & Profit by Segment</h2>', unsafe_allow_html=True)
seg = filtered.groupby('Segment').agg({'Sales': 'sum', 'Profit': 'sum'}).reset_index()
seg['Sales_to_Profit_Ratio'] = (seg['Sales'] / seg['Profit']).round(2)

fig_seg = go.Figure()
fig_seg.add_trace(go.Bar(
    x=seg['Segment'], y=seg['Sales'], name="Sales",
    marker_color=colors.qualitative.Pastel[0]
))
fig_seg.add_trace(go.Bar(
    x=seg['Segment'], y=seg['Profit'], name="Profit",
    marker_color=colors.qualitative.Pastel[1]
))
fig_seg.update_layout(
    title="Sales & Profit Comparison by Segment",
    barmode='group',
    template="plotly_dark"
)
st.plotly_chart(fig_seg, use_container_width=True)

# ------------------------------------------------------------
# RATIO TABLE
# ------------------------------------------------------------
st.markdown('<h2 style="color:#FFA500;">📏 Sales-to-Profit Ratio</h2>', unsafe_allow_html=True)
st.dataframe(seg)
