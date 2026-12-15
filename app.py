import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Stockwise | Inventory Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual system ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root {
    --ink:#172033; --muted:#687386; --line:#e7ebf2; --panel:#ffffff;
    --canvas:#f5f7fb; --navy:#172b4d; --blue:#4263eb; --teal:#0f9d8a;
}
html, body, [class*="css"] {font-family:'DM Sans',sans-serif;}
.stApp {background:var(--canvas); color:var(--ink);}
.block-container {padding-top:1.7rem; padding-bottom:3rem; max-width:1500px;}
h1,h2,h3 {font-family:'Manrope',sans-serif; color:var(--ink);}
h1 {font-weight:800; letter-spacing:-1.2px;}
h2,h3 {font-weight:700; letter-spacing:-.4px;}
[data-testid="stSidebar"] {background:#172b4d;}
[data-testid="stSidebar"] * {color:#f5f7ff !important;}
[data-testid="stSidebar"] [data-baseweb="select"] * {color:#172033 !important;}
[data-testid="stSidebar"] .stSlider [data-testid="stTickBar"] {background:#9fb2d1;}
[data-testid="stSidebar"] hr {border-color:#3d5273;}
[data-testid="stMetric"] {
    background:#fff; border:1px solid var(--line); padding:18px 20px;
    border-radius:15px; box-shadow:0 3px 12px rgba(22,34,57,.035);
}
[data-testid="stMetricLabel"] {color:var(--muted); font-weight:600;}
[data-testid="stMetricValue"] {color:var(--ink); font-family:'Manrope',sans-serif; font-weight:800;}
[data-testid="stTabs"] button {font-weight:700; padding:12px 15px;}
[data-testid="stTabs"] button[aria-selected="true"] {color:var(--blue);}
div[data-testid="stDataFrame"] {border:1px solid var(--line); border-radius:12px; overflow:hidden;}
.stButton>button, .stDownloadButton>button {
    border-radius:10px; font-weight:700; min-height:42px;
}
.stButton>button[kind="primary"] {background:var(--blue); border-color:var(--blue);}
.hero {
    background:linear-gradient(115deg,#172b4d 0%,#294b7a 60%,#4263eb 100%);
    color:white; padding:28px 32px; border-radius:20px; margin-bottom:22px;
    box-shadow:0 12px 30px rgba(23,43,77,.15);
}
.hero h1 {color:white !important; margin:0 0 6px 0; font-size:2.1rem;}
.hero p {color:#dce6f7; margin:0; font-size:1rem;}
.eyebrow {text-transform:uppercase; letter-spacing:1.5px; font-size:.72rem;
    font-weight:700; color:#a9c2f5; margin-bottom:9px;}
.section-note {color:var(--muted); margin-top:-8px; margin-bottom:18px;}
.pill {display:inline-block; padding:5px 10px; border-radius:30px;
    font-size:.75rem; font-weight:700; background:#eaf0ff; color:#3456c5;}
.small-muted {color:var(--muted); font-size:.86rem;}
div[data-testid="stAlert"] {border-radius:12px;}
</style>
""", unsafe_allow_html=True)

DATA_DIR = Path(__file__).parent / "data"
INV_PATH = DATA_DIR / "sample_inventory.csv"
HIST_PATH = DATA_DIR / "sales_history.csv"

REQUIRED_INV = ["SKU","Product","Category","Unit","Current_Stock","Unit_Cost_INR",
                "Annual_Order_Cost_INR","Lead_Time_Days","Daily_Demand_StdDev",
                "Annual_Demand_Units","Supplier"]
REQUIRED_HIST = ["SKU","Product","Month","Demand_Units"]

def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Could not find {path.name}. Make sure it is inside the data/ folder in GitHub.")
    return pd.read_csv(path)

def validate_inventory(df):
    missing = [c for c in REQUIRED_INV if c not in df.columns]
    if missing:
        raise ValueError("Inventory file is missing columns: " + ", ".join(missing))
    out = df.copy()
    numeric = ["Current_Stock","Unit_Cost_INR","Annual_Order_Cost_INR","Lead_Time_Days",
               "Daily_Demand_StdDev","Annual_Demand_Units"]
    for c in numeric:
        out[c] = pd.to_numeric(out[c], errors="coerce")
    if out[numeric].isna().any().any():
        raise ValueError("Numeric inventory fields contain blank or non-numeric values.")
    if (out[numeric] < 0).any().any():
        raise ValueError("Inventory numeric fields cannot be negative.")
    if out["SKU"].duplicated().any():
        raise ValueError("SKU values must be unique.")
    return out

def validate_history(df):
    missing = [c for c in REQUIRED_HIST if c not in df.columns]
    if missing:
        raise ValueError("Sales history file is missing columns: " + ", ".join(missing))
    out = df.copy()
    out["Demand_Units"] = pd.to_numeric(out["Demand_Units"], errors="coerce")
    if out["Demand_Units"].isna().any() or (out["Demand_Units"] < 0).any():
        raise ValueError("Demand_Units must contain non-negative numbers.")
    out["Month"] = pd.to_datetime(out["Month"], errors="coerce")
    if out["Month"].isna().any():
        raise ValueError("Month values must be valid dates such as 2025-01.")
    return out

def calculate_metrics(inv, service_level_z=1.645, working_days=300, holding_rate=0.20):
    x = inv.copy()
    x["Daily_Demand_Mean"] = x["Annual_Demand_Units"] / working_days
    denom = (x["Unit_Cost_INR"] * holding_rate).replace(0, np.nan)
    x["EOQ_Units"] = np.sqrt((2 * x["Annual_Demand_Units"] * x["Annual_Order_Cost_INR"]) / denom)
    x["EOQ_Units"] = x["EOQ_Units"].replace([np.inf, -np.inf], np.nan).fillna(0)
    x["Safety_Stock_Units"] = service_level_z * x["Daily_Demand_StdDev"] * np.sqrt(x["Lead_Time_Days"])
    x["Reorder_Point_Units"] = x["Daily_Demand_Mean"] * x["Lead_Time_Days"] + x["Safety_Stock_Units"]
    x["Annual_Holding_Cost_per_Unit_INR"] = x["Unit_Cost_INR"] * holding_rate
    x["Annual_Ordering_Cost_at_EOQ_INR"] = np.where(
        x["EOQ_Units"] > 0,
        (x["Annual_Demand_Units"] / x["EOQ_Units"]) * x["Annual_Order_Cost_INR"], 0
    )
    x["Annual_Holding_Cost_at_EOQ_INR"] = (x["EOQ_Units"] / 2) * x["Annual_Holding_Cost_per_Unit_INR"]
    x["Relevant_Annual_Cost_at_EOQ_INR"] = (
        x["Annual_Ordering_Cost_at_EOQ_INR"] + x["Annual_Holding_Cost_at_EOQ_INR"]
    )
    x["Annual_Consumption_Value_INR"] = x["Annual_Demand_Units"] * x["Unit_Cost_INR"]
    x["Stock_Value_INR"] = x["Current_Stock"] * x["Unit_Cost_INR"]
    x["Stock_Status"] = np.where(
        x["Current_Stock"] <= x["Reorder_Point_Units"], "REORDER NOW",
        np.where(x["Current_Stock"] <= 1.25 * x["Reorder_Point_Units"], "WATCH", "HEALTHY")
    )
    x = x.sort_values("Annual_Consumption_Value_INR", ascending=False).reset_index(drop=True)
    total = x["Annual_Consumption_Value_INR"].sum()
    x["Cumulative_Value_Pct"] = x["Annual_Consumption_Value_INR"].cumsum() / total * 100 if total else 0
    x["ABC_Class"] = np.select(
        [x["Cumulative_Value_Pct"] <= 80, x["Cumulative_Value_Pct"] <= 95],
        ["A", "B"], default="C"
    )
    return x

def money(v):
    return f"₹{v:,.0f}"

# ---------- Load data ----------
if "inventory" not in st.session_state:
    st.session_state.inventory = load_csv(INV_PATH)
if "history" not in st.session_state:
    st.session_state.history = load_csv(HIST_PATH)

# ---------- Sidebar controls ----------
with st.sidebar:
    st.markdown("## 📦 STOCKWISE")
    st.caption("INVENTORY INTELLIGENCE")
    st.divider()
    st.markdown("### Model parameters")
    service = st.selectbox("Target service level", ["90%","95%","97.5%","99%"], index=1)
    z_map = {"90%":1.282, "95%":1.645, "97.5%":1.960, "99%":2.326}
    working_days = st.number_input("Working days per year", min_value=200, max_value=365, value=300, step=5)
    holding_rate = st.slider("Annual holding cost rate", min_value=5, max_value=40, value=20, step=1) / 100
    st.divider()
    st.markdown("**Data source**")
    st.info("Demonstration dataset. Values are simulated, not live company data.")
    st.caption("Changes made in this app are session-only unless downloaded.")

try:
    inv = validate_inventory(st.session_state.inventory)
    hist = validate_history(st.session_state.history)
    metrics = calculate_metrics(inv, z_map[service], working_days, holding_rate)
except Exception as e:
    st.error(str(e))
    st.stop()

# ---------- Header ----------
st.markdown("""
<div class="hero">
  <div class="eyebrow">OPERATIONS • PROCUREMENT • ANALYTICS</div>
  <h1>Inventory, under control.</h1>
  <p>A decision-support workspace for stock health, replenishment planning and inventory cost visibility.</p>
</div>
""", unsafe_allow_html=True)

pages = st.tabs([
    "◈ Overview", "▤ Inventory & Reorder", "◉ ABC Analysis",
    "⌁ Demand Forecast", "₹ Cost Analysis", "⇧ Data Management", "ⓘ Methodology"
])

# ---------- Overview ----------
with pages[0]:
    st.subheader("Inventory overview")
    st.markdown('<p class="section-note">A live summary of the current sample inventory and its replenishment priorities.</p>', unsafe_allow_html=True)
    reorder_count = int((metrics["Stock_Status"] == "REORDER NOW").sum())
    watch_count = int((metrics["Stock_Status"] == "WATCH").sum())
    healthy_count = int((metrics["Stock_Status"] == "HEALTHY").sum())
    k1,k2,k3,k4 = st.columns(4)
    k1.metric("Products tracked", f"{len(metrics):,}")
    k2.metric("Current stock value", money(metrics["Stock_Value_INR"].sum()))
    k3.metric("Reorder required", f"{reorder_count}", f"{reorder_count} items need action" if reorder_count else "No urgent items")
    k4.metric("Needs monitoring", f"{watch_count}", f"{healthy_count} healthy")
    st.write("")
    left,right = st.columns([1,1.35])
    with left:
        status = pd.DataFrame({"Status":["Reorder now","Watch","Healthy"],"Products":[reorder_count,watch_count,healthy_count]})
        fig = px.pie(status, names="Status", values="Products", hole=.68,
                     color="Status", color_discrete_map={"Reorder now":"#e45757","Watch":"#f2b84b","Healthy":"#20a486"})
        fig.update_layout(title="Stock health mix", margin=dict(t=55,b=10,l=10,r=10), legend_title="")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        cat = metrics.groupby("Category", as_index=False)["Stock_Value_INR"].sum().sort_values("Stock_Value_INR", ascending=False)
        fig = px.bar(cat, x="Category", y="Stock_Value_INR", color="Stock_Value_INR",
                     color_continuous_scale=["#b9c8ff","#4263eb"], title="Capital currently tied up by category")
        fig.update_layout(margin=dict(t=55,b=10,l=10,r=10), coloraxis_showscale=False,
                          xaxis_title="", yaxis_title="Stock value (₹)")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Priority action list")
    priority = metrics[metrics["Stock_Status"] != "HEALTHY"][
        ["SKU","Product","Current_Stock","Reorder_Point_Units","Stock_Status","Supplier"]
    ].copy()
    if priority.empty:
        st.success("All products are currently above the watch threshold.")
    else:
        priority = priority.sort_values("Stock_Status")
        st.dataframe(priority, use_container_width=True, hide_index=True)
    st.caption("Status is based on on-hand stock compared with the calculated reorder point. It is a planning alert, not an automatically generated purchase order.")

# ---------- Inventory & Reorder ----------
with pages[1]:
    st.subheader("Replenishment workspace")
    st.markdown('<p class="section-note">Inspect a product, understand its replenishment trigger and export the full recommendation set.</p>', unsafe_allow_html=True)
    selected = st.selectbox("Choose a product", metrics["SKU"] + "  ·  " + metrics["Product"])
    sku = selected.split("  ·  ")[0]
    row = metrics[metrics["SKU"] == sku].iloc[0]
    a,b,c,d = st.columns(4)
    a.metric("On-hand stock", f'{row["Current_Stock"]:,.0f} {row["Unit"]}')
    b.metric("EOQ order size", f'{row["EOQ_Units"]:,.0f} {row["Unit"]}')
    c.metric("Reorder trigger", f'{row["Reorder_Point_Units"]:,.1f} {row["Unit"]}')
    d.metric("Safety buffer", f'{row["Safety_Stock_Units"]:,.1f} {row["Unit"]}')
    if row["Stock_Status"] == "REORDER NOW":
        st.error("Replenishment alert: current stock is at or below the reorder point.")
    elif row["Stock_Status"] == "WATCH":
        st.warning("Monitor this item: stock is approaching its reorder point.")
    else:
        st.success("Stock is currently above the watch threshold.")
    left,right = st.columns(2)
    with left:
        st.markdown("**Stock level vs. reorder trigger**")
        gauge = pd.DataFrame({"Measure":["Current stock","Reorder point"],"Units":[row["Current_Stock"],row["Reorder_Point_Units"]]})
        fig = px.bar(gauge, x="Measure", y="Units", color="Measure",
                     color_discrete_map={"Current stock":"#4263eb","Reorder point":"#f2b84b"})
        fig.update_layout(showlegend=False, margin=dict(t=15,b=10), xaxis_title="", yaxis_title=f"Quantity ({row['Unit']})")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown("**Product details**")
        details = pd.DataFrame({
            "Parameter":["SKU","Category","Supplier","Annual demand","Unit cost","Lead time","Order cost per order"],
            "Value":[row["SKU"],row["Category"],row["Supplier"],f'{row["Annual_Demand_Units"]:,.0f} {row["Unit"]}',
                     money(row["Unit_Cost_INR"]),f'{row["Lead_Time_Days"]} days',money(row["Annual_Order_Cost_INR"])]
        })
        st.dataframe(details, hide_index=True, use_container_width=True)
    st.subheader("All product recommendations")
    display_cols = ["SKU","Product","Current_Stock","EOQ_Units","Safety_Stock_Units","Reorder_Point_Units","Stock_Status","ABC_Class"]
    st.dataframe(metrics[display_cols].round(2), use_container_width=True, hide_index=True)
    st.download_button("↓ Download replenishment analysis", metrics.to_csv(index=False).encode("utf-8"),
                       "inventory_optimization_results.csv", "text/csv", type="primary")

# ---------- ABC Analysis ----------
with pages[2]:
    st.subheader("ABC inventory classification")
    st.markdown('<p class="section-note">Prioritise management attention using annual consumption value (annual demand × unit cost).</p>', unsafe_allow_html=True)
    abc = metrics.groupby("ABC_Class", as_index=False).agg(SKUs=("SKU","count"), Annual_Value_INR=("Annual_Consumption_Value_INR","sum"))
    total_value = metrics["Annual_Consumption_Value_INR"].sum()
    abc["Value_Share_Pct"] = np.where(total_value > 0, abc["Annual_Value_INR"] / total_value * 100, 0)
    cols = st.columns(3)
    descriptions = {"A":"Highest value priority","B":"Medium value priority","C":"Lower value priority"}
    for col, cl in zip(cols, ["A","B","C"]):
        r = abc[abc["ABC_Class"] == cl]
        count = int(r["SKUs"].sum()) if not r.empty else 0
        share = float(r["Value_Share_Pct"].sum()) if not r.empty else 0
        col.metric(f"Class {cl}", f"{count} products", f"{share:.1f}% of annual value")
        col.caption(descriptions[cl])
    left,right = st.columns([1,1.2])
    with left:
        fig = px.pie(abc, names="ABC_Class", values="Annual_Value_INR", hole=.62,
                     color="ABC_Class", color_discrete_map={"A":"#4263eb","B":"#f2b84b","C":"#20a486"},
                     title="Annual consumption value share")
        fig.update_layout(margin=dict(t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(metrics, x="SKU", y="Annual_Consumption_Value_INR", color="ABC_Class",
                     color_discrete_map={"A":"#4263eb","B":"#f2b84b","C":"#20a486"},
                     title="Annual consumption value by SKU")
        fig.update_layout(margin=dict(t=55,b=10), xaxis_title="", yaxis_title="Annual value (₹)")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(metrics[["SKU","Product","Annual_Consumption_Value_INR","Cumulative_Value_Pct","ABC_Class"]].round(2),
                 use_container_width=True, hide_index=True)

# ---------- Demand Forecast ----------
with pages[3]:
    st.subheader("Demand trends & baseline forecast")
    st.markdown('<p class="section-note">Explore historical monthly demand and calculate a simple moving-average estimate.</p>', unsafe_allow_html=True)
    sku_options = hist["SKU"].drop_duplicates().tolist()
    chosen = st.selectbox("Select SKU", sku_options, key="forecast_sku")
    h = hist[hist["SKU"] == chosen].sort_values("Month").copy()
    window = st.slider("Moving-average window (months)", min_value=2, max_value=6, value=3)
    h["Moving_Average"] = h["Demand_Units"].rolling(window).mean()
    recent = float(h["Demand_Units"].tail(window).mean())
    m1,m2,m3 = st.columns(3)
    m1.metric("Latest month demand", f'{h["Demand_Units"].iloc[-1]:,.0f} units')
    m2.metric(f"{window}-month average", f'{recent:,.1f} units')
    m3.metric("Forecast baseline", f'{recent:,.1f} units')
    plot = h.copy()
    plot["Month_Label"] = plot["Month"].dt.strftime("%b %Y")
    fig = px.line(plot, x="Month_Label", y=["Demand_Units","Moving_Average"], markers=True,
                  title=f"Demand history and moving average · {chosen}",
                  color_discrete_map={"Demand_Units":"#4263eb","Moving_Average":"#f2a541"})
    fig.update_layout(margin=dict(t=55,b=10), xaxis_title="", yaxis_title="Demand (units)", legend_title="")
    st.plotly_chart(fig, use_container_width=True)
    st.info("This is a simple baseline forecast, not a validated machine-learning model. Evaluate forecast errors on unseen data before operational use.")

# ---------- Cost Analysis ----------
with pages[4]:
    st.subheader("Inventory cost intelligence")
    st.markdown('<p class="section-note">Compare the estimated annual ordering and cycle-stock holding costs at the calculated EOQ.</p>', unsafe_allow_html=True)
    total_order = metrics["Annual_Ordering_Cost_at_EOQ_INR"].sum()
    total_hold = metrics["Annual_Holding_Cost_at_EOQ_INR"].sum()
    c1,c2,c3 = st.columns(3)
    c1.metric("Annual ordering cost", money(total_order))
    c2.metric("Cycle-stock holding cost", money(total_hold))
    c3.metric("Relevant annual cost", money(total_order + total_hold))
    cost = metrics[["SKU","Annual_Ordering_Cost_at_EOQ_INR","Annual_Holding_Cost_at_EOQ_INR"]].melt(
        id_vars="SKU", var_name="Cost_Type", value_name="Cost_INR")
    cost["Cost_Type"] = cost["Cost_Type"].map({
        "Annual_Ordering_Cost_at_EOQ_INR":"Ordering cost",
        "Annual_Holding_Cost_at_EOQ_INR":"Holding cost"
    })
    fig = px.bar(cost, x="SKU", y="Cost_INR", color="Cost_Type", barmode="group",
                 color_discrete_map={"Ordering cost":"#4263eb","Holding cost":"#20a486"},
                 title="Estimated annual relevant costs by SKU")
    fig.update_layout(margin=dict(t=55,b=10), xaxis_title="", yaxis_title="Cost (₹)", legend_title="")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(metrics[["SKU","Product","Annual_Ordering_Cost_at_EOQ_INR","Annual_Holding_Cost_at_EOQ_INR","Relevant_Annual_Cost_at_EOQ_INR"]].round(2),
                 use_container_width=True, hide_index=True)
    st.caption("Excludes purchase spend, shortage costs, taxes, quantity discounts and capacity constraints.")

# ---------- Data Management ----------
with pages[5]:
    st.subheader("Data management")
    st.markdown('<p class="section-note">Upload validated CSV files, test stock scenarios and download the current working data.</p>', unsafe_allow_html=True)
    st.warning("Edits are stored only for the current app session. Download updated files before leaving or refreshing.")
    with st.expander("Required CSV structure"):
        st.markdown("**Inventory master columns**")
        st.code(", ".join(REQUIRED_INV), language="text")
        st.markdown("**Sales history columns**")
        st.code(", ".join(REQUIRED_HIST), language="text")
    left,right = st.columns(2)
    with left:
        up_inv = st.file_uploader("Upload inventory master CSV", type=["csv"], key="up_inv")
        if up_inv:
            try:
                st.session_state.inventory = validate_inventory(pd.read_csv(up_inv))
                st.success(f"Loaded {len(st.session_state.inventory)} inventory records.")
                st.rerun()
            except Exception as e:
                st.error(str(e))
    with right:
        up_hist = st.file_uploader("Upload monthly sales history CSV", type=["csv"], key="up_hist")
        if up_hist:
            try:
                st.session_state.history = validate_history(pd.read_csv(up_hist))
                st.success(f"Loaded {len(st.session_state.history)} demand records.")
                st.rerun()
            except Exception as e:
                st.error(str(e))
    d1,d2 = st.columns(2)
    d1.download_button("↓ Download inventory CSV", inv.to_csv(index=False).encode("utf-8"), "inventory_master.csv", "text/csv")
    d2.download_button("↓ Download sales history CSV", hist.to_csv(index=False).encode("utf-8"), "sales_history.csv", "text/csv")
    st.divider()
    st.markdown("**Stock what-if scenario**")
    edit_sku = st.selectbox("Choose SKU to adjust", inv["SKU"].tolist(), key="edit_sku")
    current = int(inv.loc[inv["SKU"] == edit_sku, "Current_Stock"].iloc[0])
    new_stock = st.number_input("Scenario stock quantity", min_value=0, value=current, step=1)
    b1,b2 = st.columns(2)
    with b1:
        if st.button("Apply scenario", type="primary", use_container_width=True):
            st.session_state.inventory.loc[st.session_state.inventory["SKU"] == edit_sku, "Current_Stock"] = new_stock
            st.success("Scenario applied. Review the updated Overview and Reorder sections.")
            st.rerun()
    with b2:
        if st.button("Reset sample data", use_container_width=True):
            st.session_state.inventory = load_csv(INV_PATH)
            st.session_state.history = load_csv(HIST_PATH)
            st.success("Original sample data restored.")
            st.rerun()

# ---------- Methodology ----------
with pages[6]:
    st.subheader("Methodology & model assumptions")
    st.markdown('<p class="section-note">The decision logic behind the recommendations, including formulas and boundaries.</p>', unsafe_allow_html=True)
    with st.expander("01 · Economic Order Quantity (EOQ)", expanded=True):
        st.latex(r"EOQ = \\sqrt{\\frac{2DS}{H}}")
        st.write("D = annual demand, S = ordering cost per order, and H = annual holding cost per unit. This prototype uses H = unit cost × annual holding-rate assumption.")
    with st.expander("02 · Safety stock"):
        st.latex(r"SS = z \\times \\sigma_d \\times \\sqrt{L}")
        st.write("Assumes independent daily demand variation and fixed lead time. z is the service-level factor, σd is daily demand standard deviation, and L is lead time in days.")
    with st.expander("03 · Reorder point"):
        st.latex(r"ROP = (\\text{Average daily demand} \\times L) + SS")
        st.write("Average daily demand is estimated as annual demand divided by working days per year.")
    with st.expander("04 · ABC classification"):
        st.latex(r"\\text{Annual consumption value} = \\text{Annual demand} \\times \\text{Unit cost}")
        st.write("SKUs are ranked from highest to lowest annual consumption value and classified using cumulative-value thresholds of 80%, 95% and 100%.")
    with st.expander("05 · Moving-average demand forecast"):
        st.latex(r"\\text{Forecast} = \\frac{\\text{Sum of latest N monthly demands}}{N}")
        st.write("The next-month baseline is the arithmetic mean of the latest N observations. Compare forecast errors against simple or seasonal baselines using MAE or MAPE on unseen months.")
    st.markdown("### Assumptions & limitations")
    st.markdown("""
    - The datasets are simulated for demonstration and are not actual company records.
    - Lead time is treated as fixed; variable lead time is not modelled.
    - Daily demand variation is assumed independent for the safety-stock formula.
    - EOQ assumes stable demand, constant ordering and holding costs, instantaneous replenishment and no quantity discounts.
    - The stock alert compares on-hand stock with the reorder point. A production system should calculate inventory position using on-hand stock, open purchase orders and backorders.
    - Uploaded changes are session-only. The app does not issue purchase orders or connect to an ERP/database.
    """)
