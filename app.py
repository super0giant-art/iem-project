import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import io

# ============================================================
# STOCKWISE | SMART INVENTORY OPTIMIZATION & REORDER MANAGEMENT
# Complete replacement for app.py
# ============================================================

st.set_page_config(
    page_title="StockWise | Inventory Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------- THEME ----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');
:root{--ink:#1c1b32;--muted:#77768e;--purple:#6857e8;--bg:#f4f5fb}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
.stApp{background:radial-gradient(ellipse at 90% 0%,rgba(111,91,235,.13),transparent 28%),radial-gradient(ellipse at 0% 35%,rgba(28,199,195,.08),transparent 25%),var(--bg)}
.block-container{max-width:1600px;padding-top:1.35rem;padding-bottom:3rem}
h1,h2,h3,h4{font-family:'Space Grotesk',sans-serif!important;letter-spacing:-.6px;color:var(--ink)}
h1{font-size:2.35rem!important;font-weight:700;letter-spacing:-1.3px}
[data-testid="stSidebar"]{background:linear-gradient(160deg,#17172f,#292354 65%,#3b2d7b)}
[data-testid="stSidebar"] *{color:#f7f5ff!important}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.15)}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p{color:#b9b5dc!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,#fff,#fbfaff);border:1px solid #e9e6fb;border-radius:18px;padding:18px 20px;box-shadow:0 7px 22px rgba(39,34,91,.06);transition:.18s}
[data-testid="stMetric"]:hover{transform:translateY(-3px);box-shadow:0 13px 28px rgba(39,34,91,.11)}
[data-testid="stMetricLabel"]{color:#77758f!important;font-size:.82rem;font-weight:700}
[data-testid="stMetricValue"]{color:#242044!important;font-family:'Space Grotesk',sans-serif;font-weight:700}
[data-testid="stPlotlyChart"]{background:#fff;border:1px solid #ebe9f5;border-radius:18px;padding:8px;box-shadow:0 6px 20px rgba(39,34,91,.045)}
[data-testid="stDataFrame"]{border:1px solid #e8e6f1;border-radius:14px;overflow:hidden}
[data-testid="stExpander"]{background:#fff;border:1px solid #e9e7f2;border-radius:14px}
[data-testid="stAlert"]{border-radius:14px}
[data-testid="stTabs"] [role="tablist"]{gap:7px;border-bottom:1px solid #e5e3f2;padding:4px 4px 10px}
[data-testid="stTabs"] button{border-radius:11px;padding:10px 13px;font-weight:700;color:#77758f;background:#fff;border:1px solid #eeedf5}
[data-testid="stTabs"] button[aria-selected="true"]{color:#fff!important;background:linear-gradient(105deg,#5947d4,#7968ef);box-shadow:0 5px 14px rgba(91,73,216,.22);border:0}
[data-testid="stTabs"] button[aria-selected="true"] p{color:#fff!important}
.stButton>button,.stDownloadButton>button{border-radius:11px;min-height:42px;font-weight:700;border:1px solid #dedaf7}
.stButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{color:#fff;background:linear-gradient(105deg,#5947d4,#7867ee);border:0;box-shadow:0 6px 15px rgba(91,73,216,.2)}
[data-baseweb="select"]>div,[data-baseweb="input"]>div{border-radius:10px!important}
.hero{position:relative;overflow:hidden;background:linear-gradient(112deg,#211d4d,#4938a8 55%,#7463ed);color:white;padding:34px 38px;border-radius:25px;margin-bottom:24px;box-shadow:0 18px 42px rgba(63,49,157,.22)}
.hero:after{content:'';position:absolute;width:290px;height:290px;right:-55px;top:-145px;border:1px solid rgba(255,255,255,.2);border-radius:50%;box-shadow:0 0 0 28px rgba(255,255,255,.035),0 0 0 58px rgba(255,255,255,.025)}
.hero h1{color:white!important;font-size:clamp(2rem,3.2vw,2.8rem)!important;margin:3px 0 8px;line-height:1.1}
.hero p{color:#e4e0ff;margin:0;font-size:1rem;max-width:760px}
.eyebrow{font-size:.72rem;font-weight:800;letter-spacing:2px;text-transform:uppercase;color:#c6bdff}
.kicker{font-size:.78rem;color:#77758f;font-weight:800;text-transform:uppercase;letter-spacing:1.2px}
.card{background:white;border:1px solid #ebe9f5;border-radius:17px;padding:18px 20px;box-shadow:0 6px 18px rgba(39,34,91,.045)}
.pill{display:inline-block;background:#efedff;color:#5846cf;border-radius:30px;padding:5px 10px;font-size:.75rem;font-weight:800}
.muted{color:#77768e}

/* -------- TEXT VISIBILITY / CONTRAST FIX -------- */
/* Main page text */
.stApp, .stApp p, .stApp li, .stApp label,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stMarkdownContainer"] p,
.stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stCaptionContainer"] p,
.stApp [data-testid="stWidgetLabel"] p {
    color: #292840 !important;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp h5, .stApp h6 {
    color: #201f38 !important;
}
/* Sidebar keeps its light text on the dark background */
[data-testid="stSidebar"],
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: #f7f5ff !important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #c4c0e2 !important;
}
/* Input text and dropdown selections */
.stApp input, .stApp textarea,
.stApp [data-baseweb="select"] *,
.stApp [data-baseweb="input"] *,
.stApp [data-baseweb="textarea"] * {
    color: #25243d !important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #25243d !important;
}
/* Tab labels: force readable inactive and active states */
[data-testid="stTabs"] button,
[data-testid="stTabs"] button p {
    color: #55536f !important;
}
[data-testid="stTabs"] button[aria-selected="true"],
[data-testid="stTabs"] button[aria-selected="true"] p {
    color: #ffffff !important;
}
/* Expander headings and content */
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"],
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] p {
    color: #292840 !important;
}
/* Data editor / dataframe text */
[data-testid="stDataFrame"] *,
[data-testid="stTable"] * {
    color: #292840 !important;
}
/* Buttons */
.stButton button, .stDownloadButton button {
    color: #5143bd !important;
}
.stButton button[kind="primary"],
.stDownloadButton button[kind="primary"] {
    color: #ffffff !important;
}
/* Alerts should retain accessible contrast */
[data-testid="stAlert"] p,
[data-testid="stAlert"] div {
    color: #292840;
}
/* Captions on main page */
.stApp [data-testid="stCaptionContainer"] p {
    color: #77768e !important;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------- DATA ----------------------------
BASE = Path(__file__).parent
DATA = BASE / "data"

def read_csv_flexible(filename):
    candidates = [DATA / filename, BASE / filename]
    for p in candidates:
        if p.exists():
            return pd.read_csv(p)
    return None

def first_col(df, options, default=None):
    lower = {str(c).strip().lower(): c for c in df.columns}
    for opt in options:
        if opt.lower() in lower:
            return lower[opt.lower()]
    for c in df.columns:
        cl = str(c).lower().replace("_", " ").strip()
        if any(opt.lower().replace("_", " ") in cl for opt in options):
            return c
    return default

def normalize_inventory(raw):
    df = raw.copy()
    aliases = {
        "SKU": ["SKU", "Product_ID", "Item_ID", "Code"],
        "Product": ["Product", "Product_Name", "Item", "Item_Name", "Name"],
        "Category": ["Category", "Product_Category", "Type"],
        "Current_Stock": ["Current_Stock", "Stock", "On_Hand", "Quantity", "Available_Stock"],
        "Unit_Cost": ["Unit_Cost_INR", "Unit_Cost", "Cost_Per_Unit", "Price", "Cost"],
        "Order_Cost": ["Annual_Order_Cost_INR", "Ordering_Cost", "Order_Cost", "Cost_Per_Order", "Setup_Cost"],
        "Lead_Time": ["Lead_Time_Days", "Lead_Time", "Delivery_Time_Days"],
        "Demand_Std": ["Daily_Demand_StdDev", "Demand_StdDev", "Daily_Std_Dev", "Std_Dev"],
        "Annual_Demand": ["Annual_Demand_Units", "Annual_Demand", "Yearly_Demand", "Demand"],
        "Supplier": ["Supplier", "Vendor"]
    }
    for target, opts in aliases.items():
        c = first_col(df, opts)
        if c is not None and c != target:
            df[target] = df[c]
    defaults = {
        "SKU": [f"SKU-{i+1:03}" for i in range(len(df))],
        "Product": [f"Product {i+1}" for i in range(len(df))],
        "Category": ["Uncategorised"] * len(df),
        "Current_Stock": [0] * len(df),
        "Unit_Cost": [1] * len(df),
        "Order_Cost": [500] * len(df),
        "Lead_Time": [7] * len(df),
        "Demand_Std": [0] * len(df),
        "Annual_Demand": [0] * len(df),
        "Supplier": ["Not specified"] * len(df)
    }
    for c, values in defaults.items():
        if c not in df.columns:
            df[c] = values
    for c in ["Current_Stock","Unit_Cost","Order_Cost","Lead_Time","Demand_Std","Annual_Demand"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).clip(lower=0)
    return df

def normalize_history(raw):
    df = raw.copy()
    aliases = {
        "SKU": ["SKU", "Product_ID", "Item_ID", "Code"],
        "Product": ["Product", "Product_Name", "Item", "Item_Name", "Name"],
        "Month": ["Month", "Date", "Period"],
        "Demand": ["Demand_Units", "Demand", "Sales", "Quantity_Sold", "Units_Sold"]
    }
    for target, opts in aliases.items():
        c = first_col(df, opts)
        if c is not None and c != target:
            df[target] = df[c]
    if "SKU" not in df: df["SKU"] = "UNKNOWN"
    if "Product" not in df: df["Product"] = df["SKU"]
    if "Month" not in df: df["Month"] = np.arange(len(df))
    if "Demand" not in df: df["Demand"] = 0
    df["Demand"] = pd.to_numeric(df["Demand"], errors="coerce").fillna(0).clip(lower=0)
    return df

inventory_raw = read_csv_flexible("sample_inventory.csv")
history_raw = read_csv_flexible("sales_history.csv")

if inventory_raw is None:
    st.error("Inventory data file not found. Please keep sample_inventory.csv inside the data/ folder in your GitHub repository.")
    st.stop()

inv = normalize_inventory(inventory_raw)
hist = normalize_history(history_raw) if history_raw is not None else pd.DataFrame(columns=["SKU","Product","Month","Demand"])

# ----------------------- USER CONTROLS -----------------------
with st.sidebar:
    st.markdown("## 📦 StockWise")
    st.caption("INVENTORY INTELLIGENCE")
    st.markdown("---")
    st.markdown("### Workspace")
    service_level = st.selectbox("Target service level", [90, 95, 97.5, 99], index=1, format_func=lambda x: f"{x}%")
    holding_rate = st.slider("Annual holding cost rate", 5, 40, 20, 1, format="%d%%") / 100
    forecast_months = st.slider("Moving average window", 2, 6, 3)
    st.markdown("---")
    st.markdown("### Data")
    st.caption(f"{len(inv):,} inventory records")
    st.caption(f"{len(hist):,} sales history records")
    st.markdown("---")
    st.caption("Academic prototype • Simulated sample data")

z_map = {90:1.282, 95:1.645, 97.5:1.96, 99:2.326}
z = z_map[service_level]

# ----------------------- CORE CALCULATIONS -----------------------
inv["Daily_Demand"] = inv["Annual_Demand"] / 365
inv["Holding_Cost_Unit"] = inv["Unit_Cost"] * holding_rate
inv["EOQ"] = np.where(
    (inv["Annual_Demand"] > 0) & (inv["Holding_Cost_Unit"] > 0) & (inv["Order_Cost"] > 0),
    np.sqrt((2 * inv["Annual_Demand"] * inv["Order_Cost"]) / inv["Holding_Cost_Unit"]), 0
)
inv["Safety_Stock"] = z * inv["Demand_Std"] * np.sqrt(inv["Lead_Time"])
inv["Reorder_Point"] = inv["Daily_Demand"] * inv["Lead_Time"] + inv["Safety_Stock"]
inv["Inventory_Value"] = inv["Current_Stock"] * inv["Unit_Cost"]
inv["Annual_Consumption_Value"] = inv["Annual_Demand"] * inv["Unit_Cost"]
inv["Order_Cycle_Cost"] = np.where(inv["EOQ"] > 0, inv["Annual_Demand"] / inv["EOQ"] * inv["Order_Cost"], 0)
inv["Holding_Cycle_Cost"] = inv["EOQ"] / 2 * inv["Holding_Cost_Unit"]
inv["Estimated_Annual_Cost"] = inv["Order_Cycle_Cost"] + inv["Holding_Cycle_Cost"]
inv["Status"] = np.select(
    [inv["Current_Stock"] <= inv["Reorder_Point"], inv["Current_Stock"] <= inv["Reorder_Point"] * 1.25],
    ["Reorder now", "Watch"],
    default="Healthy"
)

# ABC classification based on annual consumption value
abc = inv.sort_values("Annual_Consumption_Value", ascending=False).copy()
total_value = abc["Annual_Consumption_Value"].sum()
abc["Cumulative_Value_%"] = (abc["Annual_Consumption_Value"].cumsum() / total_value * 100) if total_value > 0 else 0
abc["ABC_Class"] = np.select([abc["Cumulative_Value_%"] <= 80, abc["Cumulative_Value_%"] <= 95], ["A","B"], default="C")
inv = inv.merge(abc[["SKU","ABC_Class","Cumulative_Value_%"]], on="SKU", how="left")
inv["ABC_Class"] = inv["ABC_Class"].fillna("C")

# Demand forecast: moving average of most recent observations for each SKU
forecast_rows = []
if not hist.empty:
    for sku, group in hist.groupby("SKU"):
        group = group.copy()
        recent = group["Demand"].tail(forecast_months)
        avg = float(recent.mean()) if len(recent) else 0
        forecast_rows.append({"SKU":sku, "Forecast_Next_Month":avg, "History_Mean":float(group["Demand"].mean())})
forecast = pd.DataFrame(forecast_rows)
if not forecast.empty:
    inv = inv.merge(forecast[["SKU","Forecast_Next_Month"]], on="SKU", how="left")
else:
    inv["Forecast_Next_Month"] = np.nan

# ---------------------------- HEADER ----------------------------
st.markdown("""
<div class="hero">
 <div class="eyebrow">INVENTORY CONTROL CENTER</div>
 <h1>Smarter inventory. Better decisions.</h1>
 <p>Monitor stock health, identify reorder priorities, forecast demand and understand inventory costs from one workspace.</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------- NAV -----------------------------
tabs = st.tabs(["✦ Overview", "▦ Inventory & Reorder", "◉ ABC Analysis", "↗ Demand Forecast", "₹ Cost Analysis", "⚙ Data Management", "ⓘ Methodology"])

# ---------------------------- OVERVIEW ----------------------------
with tabs[0]:
    st.subheader("Business overview")
    st.markdown('<p class="muted">A live snapshot of your inventory position and the actions that need attention.</p>', unsafe_allow_html=True)
    total_skus = len(inv)
    total_value = inv["Inventory_Value"].sum()
    reorder_count = int((inv["Status"] == "Reorder now").sum())
    watch_count = int((inv["Status"] == "Watch").sum())
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total SKUs", f"{total_skus:,}", "Products tracked")
    c2.metric("Inventory value", f"₹{total_value:,.0f}", "At current stock")
    c3.metric("Reorder alerts", f"{reorder_count}", "Need attention")
    c4.metric("Watchlist", f"{watch_count}", "Approaching reorder")
    st.write("")
    left,right = st.columns([1.15, .85], gap="large")
    with left:
        st.markdown("### Stock health")
        status_counts = inv["Status"].value_counts().reindex(["Healthy","Watch","Reorder now"], fill_value=0).reset_index()
        status_counts.columns = ["Status","Products"]
        fig = px.bar(status_counts, x="Status", y="Products", color="Status",
                     color_discrete_map={"Healthy":"#18ad83","Watch":"#f1ad42","Reorder now":"#e45d75"},
                     text="Products")
        fig.update_layout(showlegend=False, height=330, margin=dict(l=10,r=10,t=20,b=10),
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          yaxis_title="Number of products", xaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown("### Inventory value by ABC class")
        abc_value = inv.groupby("ABC_Class", as_index=False)["Annual_Consumption_Value"].sum()
        fig2 = px.pie(abc_value, names="ABC_Class", values="Annual_Consumption_Value", hole=.62,
                      color="ABC_Class", color_discrete_map={"A":"#6655df","B":"#20bfc1","C":"#f2ad4c"})
        fig2.update_layout(height=330, margin=dict(l=5,r=5,t=20,b=5), paper_bgcolor="rgba(0,0,0,0)",
                           legend_title_text="Class")
        st.plotly_chart(fig2, use_container_width=True)
    st.markdown("### Priority actions")
    urgent = inv[inv["Status"] == "Reorder now"].sort_values("Current_Stock")
    if urgent.empty:
        st.success("No products are currently below their calculated reorder point.")
    else:
        st.dataframe(urgent[["SKU","Product","Current_Stock","Reorder_Point","EOQ","Supplier"]].rename(
            columns={"Current_Stock":"Current stock","Reorder_Point":"Reorder point","EOQ":"Suggested order qty"}),
            use_container_width=True, hide_index=True)
    st.caption("Status is a simplified comparison of on-hand stock against reorder point. Review supplier and operational constraints before ordering.")

# ----------------------- INVENTORY & REORDER -----------------------
with tabs[1]:
    st.subheader("Inventory & reorder management")
    st.markdown('<p class="muted">Find products requiring replenishment and review suggested order quantities.</p>', unsafe_allow_html=True)
    f1,f2,f3 = st.columns([1,1,1.3])
    with f1: status_filter = st.selectbox("Stock status", ["All","Reorder now","Watch","Healthy"])
    with f2: class_filter = st.selectbox("ABC class", ["All","A","B","C"])
    with f3: search = st.text_input("Search product or SKU", placeholder="Type a product name or SKU")
    view = inv.copy()
    if status_filter != "All": view = view[view["Status"] == status_filter]
    if class_filter != "All": view = view[view["ABC_Class"] == class_filter]
    if search:
        view = view[view["Product"].astype(str).str.contains(search,case=False,na=False) |
                    view["SKU"].astype(str).str.contains(search,case=False,na=False)]
    display = view[["SKU","Product","Category","Current_Stock","Daily_Demand","Lead_Time","Safety_Stock","Reorder_Point","EOQ","Status","ABC_Class","Supplier"]].copy()
    display.columns = ["SKU","Product","Category","On-hand","Avg. daily demand","Lead time (days)","Safety stock","Reorder point","EOQ qty","Status","ABC","Supplier"]
    st.caption(f"Showing {len(view)} of {len(inv)} products")
    st.dataframe(display, use_container_width=True, hide_index=True,
                 column_config={
                     "On-hand":st.column_config.NumberColumn(format="%.0f"),
                     "Avg. daily demand":st.column_config.NumberColumn(format="%.2f"),
                     "Safety stock":st.column_config.NumberColumn(format="%.0f"),
                     "Reorder point":st.column_config.NumberColumn(format="%.0f"),
                     "EOQ qty":st.column_config.NumberColumn(format="%.0f"),
                 })
    st.download_button("⬇ Download filtered inventory", view.to_csv(index=False).encode("utf-8"),
                       "stockwise_inventory_report.csv", "text/csv")
    st.markdown("### Reorder recommendation")
    choices = view["SKU"].astype(str).tolist()
    if choices:
        selected_sku = st.selectbox("Select a product", choices, format_func=lambda x: f"{x} · {view.loc[view['SKU'].astype(str)==x,'Product'].iloc[0]}")
        row = view[view["SKU"].astype(str)==selected_sku].iloc[0]
        a,b,c,d = st.columns(4)
        a.metric("Current stock", f"{row['Current_Stock']:,.0f}")
        b.metric("Reorder point", f"{row['Reorder_Point']:,.0f}")
        c.metric("Suggested EOQ", f"{row['EOQ']:,.0f}")
        d.metric("Safety stock", f"{row['Safety_Stock']:,.0f}")
        if row["Status"] == "Reorder now":
            st.warning(f"Stock is at or below the reorder point. Review replenishment for **{row['Product']}**.")
        elif row["Status"] == "Watch":
            st.info(f"This product is approaching its reorder point.")
        else:
            st.success("Current stock is above the watch threshold.")
    else:
        st.info("No products match the selected filters.")

# ---------------------------- ABC ANALYSIS ----------------------------
with tabs[2]:
    st.subheader("ABC inventory classification")
    st.markdown('<p class="muted">Prioritise management attention using annual consumption value.</p>', unsafe_allow_html=True)
    a,b,c = st.columns(3)
    for col, cls, label in [(a,"A","High-value items"),(b,"B","Medium-value items"),(c,"C","Lower-value items")]:
        subset = inv[inv["ABC_Class"]==cls]
        col.metric(f"Class {cls}", f"{len(subset)} SKUs", f"₹{subset['Annual_Consumption_Value'].sum():,.0f} annual value")
    abc_chart = inv.groupby("ABC_Class",as_index=False).agg(Products=("SKU","count"),Annual_Value=("Annual_Consumption_Value","sum"))
    fig = px.bar(abc_chart,x="ABC_Class",y="Annual_Value",color="ABC_Class",text="Products",
                 color_discrete_map={"A":"#6655df","B":"#20bfc1","C":"#f2ad4c"},
                 labels={"ABC_Class":"ABC class","Annual_Value":"Annual consumption value (₹)"})
    fig.update_layout(height=350,showlegend=False,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)
    abc_table = inv.sort_values("Annual_Consumption_Value",ascending=False)[
        ["SKU","Product","Annual_Demand","Unit_Cost","Annual_Consumption_Value","Cumulative_Value_%","ABC_Class"]]
    abc_table.columns=["SKU","Product","Annual demand","Unit cost (₹)","Annual value (₹)","Cumulative value (%)","Class"]
    st.dataframe(abc_table,use_container_width=True,hide_index=True)

# -------------------------- DEMAND FORECAST --------------------------
with tabs[3]:
    st.subheader("Demand forecast")
    st.markdown('<p class="muted">A simple moving-average baseline using the latest available sales observations.</p>',unsafe_allow_html=True)
    if hist.empty:
        st.warning("Sales history file was not found or did not contain usable demand data.")
    else:
        product_list = inv["SKU"].astype(str).tolist()
        selected = st.selectbox("Choose SKU to inspect",product_list,key="forecast_sku")
        h = hist[hist["SKU"].astype(str)==selected].copy()
        h = h.tail(18)
        product_name = inv.loc[inv["SKU"].astype(str)==selected,"Product"].iloc[0]
        if h.empty:
            st.info("No sales history is available for this SKU.")
        else:
            forecast_value = float(h["Demand"].tail(forecast_months).mean())
            avg_hist = float(h["Demand"].mean())
            x1,x2,x3 = st.columns(3)
            x1.metric("Next-month estimate",f"{forecast_value:,.1f} units")
            x2.metric("Historical average",f"{avg_hist:,.1f} units")
            x3.metric("Forecast window",f"{forecast_months} periods")
            h["Period"] = h["Month"].astype(str)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=h["Period"],y=h["Demand"],mode="lines+markers",name="Actual demand",
                                     line=dict(color="#6756df",width=3),marker=dict(size=7)))
            fig.add_trace(go.Scatter(x=["Next period"],y=[forecast_value],mode="markers",name="Moving average forecast",
                                     marker=dict(color="#20bfc1",size=13,symbol="diamond")))
            fig.update_layout(height=370,margin=dict(l=15,r=15,t=25,b=15),paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)",xaxis_title="Period",yaxis_title="Demand (units)",
                              legend=dict(orientation="h",y=1.12))
            st.plotly_chart(fig,use_container_width=True)
            st.caption(f"Forecast shown for {product_name}. This is a baseline moving average, not a trained machine-learning model.")

# ---------------------------- COST ANALYSIS ----------------------------
with tabs[4]:
    st.subheader("Inventory cost analysis")
    st.markdown('<p class="muted">Estimate annual ordering and cycle-stock holding costs at the calculated EOQ.</p>',unsafe_allow_html=True)
    total_order = inv["Order_Cycle_Cost"].sum()
    total_hold = inv["Holding_Cycle_Cost"].sum()
    total_est = inv["Estimated_Annual_Cost"].sum()
    k1,k2,k3 = st.columns(3)
    k1.metric("Annual ordering cost",f"₹{total_order:,.0f}")
    k2.metric("Annual holding cost",f"₹{total_hold:,.0f}")
    k3.metric("Estimated relevant cost",f"₹{total_est:,.0f}")
    cost_df = pd.DataFrame({"Cost type":["Ordering cost","Cycle-stock holding cost"],"Annual cost (₹)":[total_order,total_hold]})
    fig = px.bar(cost_df,x="Cost type",y="Annual cost (₹)",color="Cost type",
                 color_discrete_sequence=["#6857e8","#20bfc1"],text_auto=",.0f")
    fig.update_layout(showlegend=False,height=330,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig,use_container_width=True)
    cost_table = inv[["SKU","Product","EOQ","Order_Cycle_Cost","Holding_Cycle_Cost","Estimated_Annual_Cost"]].copy()
    cost_table.columns=["SKU","Product","EOQ quantity","Ordering cost (₹)","Holding cost (₹)","Total relevant cost (₹)"]
    st.dataframe(cost_table,use_container_width=True,hide_index=True)
    st.caption("This estimate excludes purchase cost, shortage cost, obsolescence, quantity discounts and other operational costs.")

# -------------------------- DATA MANAGEMENT --------------------------
with tabs[5]:
    st.subheader("Data management")
    st.markdown('<p class="muted">Review the source datasets used by this prototype and export the calculated inventory view.</p>',unsafe_allow_html=True)
    d1,d2 = st.columns(2)
    with d1:
        st.markdown("#### Inventory dataset")
        st.write(f"**{len(inventory_raw):,}** rows · **{len(inventory_raw.columns)}** columns")
        st.dataframe(inventory_raw.head(10),use_container_width=True,hide_index=True)
        st.download_button("Download inventory source",inventory_raw.to_csv(index=False).encode("utf-8"),
                           "sample_inventory.csv","text/csv")
    with d2:
        st.markdown("#### Sales history dataset")
        if history_raw is not None:
            st.write(f"**{len(history_raw):,}** rows · **{len(history_raw.columns)}** columns")
            st.dataframe(history_raw.head(10),use_container_width=True,hide_index=True)
            st.download_button("Download sales history",history_raw.to_csv(index=False).encode("utf-8"),
                               "sales_history.csv","text/csv")
        else:
            st.warning("Sales history file is unavailable.")
    st.info("This version reads the sample CSV files from the repository. Uploaded changes are not saved to a permanent database.")

# ----------------------------- METHODOLOGY -----------------------------
with tabs[6]:
    st.subheader("How StockWise works")
    st.markdown("The application combines classical inventory-control techniques to support replenishment and prioritisation decisions.")
    st.markdown("#### Calculation workflow")
    st.markdown("""
    <div class="card">
    <b>Inventory + sales data</b> &nbsp;→&nbsp; <b>Data preparation</b> &nbsp;→&nbsp;
    <b>EOQ and safety stock</b> &nbsp;→&nbsp; <b>Reorder point</b> &nbsp;→&nbsp;
    <b>ABC classification</b> &nbsp;→&nbsp; <b>Dashboards and decisions</b>
    </div><br>
    """,unsafe_allow_html=True)
    with st.expander("1. Economic Order Quantity (EOQ)",expanded=True):
        st.latex(r"EOQ = \\sqrt{\\frac{2DS}{H}}")
        st.write("D = annual demand, S = ordering cost per order, and H = annual holding cost per unit. EOQ estimates an order size that balances ordering and holding costs.")
    with st.expander("2. Safety stock"):
        st.latex(r"Safety\\ Stock = Z \\times \\sigma_d \\times \\sqrt{L}")
        st.write("Z is the service-level factor, σd is daily demand standard deviation, and L is lead time in days. This formula assumes fixed lead time and independent daily demand variation.")
    with st.expander("3. Reorder point"):
        st.latex(r"ROP = (Average\\ Daily\\ Demand \\times Lead\\ Time) + Safety\\ Stock")
        st.write("The reorder point indicates the stock level at which replenishment should be initiated.")
    with st.expander("4. ABC analysis"):
        st.write("Annual consumption value = annual demand × unit cost. Products are ranked by value and grouped into A (roughly first 80%), B (next up to 95%) and C (remaining value).")
    with st.expander("5. Moving-average demand forecast"):
        st.latex(r"Forecast = \\frac{Demand_{t}+Demand_{t-1}+...+Demand_{t-n+1}}{n}")
        st.write("The next-period estimate is the average of the latest selected observations. It is a simple baseline and does not capture trend or seasonality.")
    st.markdown("#### Important assumptions and limitations")
    st.write("- Sample data is simulated for academic demonstration.")
    st.write("- Lead time is treated as fixed; demand variability is represented using the provided daily standard deviation.")
    st.write("- Inventory status compares on-hand stock with reorder point and does not calculate full inventory position including open orders.")
    st.write("- Forecasting uses a moving average, not a validated machine-learning model.")
    st.write("- No purchase orders are issued and no changes are persisted to a database.")

st.markdown("---")
st.markdown('<div style="text-align:center;color:#89879e;font-size:.82rem">STOCKWISE · Smart Inventory Optimization System · Academic prototype</div>',unsafe_allow_html=True)
