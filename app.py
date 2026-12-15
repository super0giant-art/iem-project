import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(page_title="Smart Inventory Optimizer", page_icon="📦", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
INV_PATH = DATA_DIR / "sample_inventory.csv"
HIST_PATH = DATA_DIR / "sales_history.csv"

REQUIRED_INV = ["SKU","Product","Category","Unit","Current_Stock","Unit_Cost_INR",
                "Annual_Order_Cost_INR","Lead_Time_Days","Daily_Demand_StdDev","Annual_Demand_Units","Supplier"]
REQUIRED_HIST = ["SKU","Product","Month","Demand_Units"]

def load_csv(path):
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
    if (out[["Current_Stock","Unit_Cost_INR","Annual_Order_Cost_INR","Lead_Time_Days",
             "Daily_Demand_StdDev","Annual_Demand_Units"]] < 0).any().any():
        raise ValueError("Inventory numeric fields cannot be negative.")
    if out["SKU"].duplicated().any():
        raise ValueError("SKU values must be unique.")
    return out

def validate_history(df):
    missing = [c for c in REQUIRED_HIST if c not in df.columns]
    if missing:
        raise ValueError("Sales history file is missing columns: " + ", ".join(missing))
    out=df.copy()
    out["Demand_Units"]=pd.to_numeric(out["Demand_Units"],errors="coerce")
    if out["Demand_Units"].isna().any() or (out["Demand_Units"]<0).any():
        raise ValueError("Demand_Units must contain non-negative numbers.")
    out["Month"]=pd.to_datetime(out["Month"],errors="coerce")
    if out["Month"].isna().any():
        raise ValueError("Month values must be valid dates such as 2025-01.")
    return out

def calculate_metrics(inv, hist, service_level_z=1.65, working_days=300, holding_rate=0.20):
    # Use annual demand supplied in inventory master; use daily mean from annual demand/working days.
    x=inv.copy()
    x["Daily_Demand_Mean"]=x["Annual_Demand_Units"]/working_days
    x["EOQ_Units"]=np.sqrt((2*x["Annual_Demand_Units"]*x["Annual_Order_Cost_INR"])/
                            (x["Unit_Cost_INR"]*holding_rate).replace(0,np.nan))
    x["EOQ_Units"]=x["EOQ_Units"].replace([np.inf,-np.inf],np.nan).fillna(0)
    x["Safety_Stock_Units"]=service_level_z*x["Daily_Demand_StdDev"]*np.sqrt(x["Lead_Time_Days"])
    x["Reorder_Point_Units"]=x["Daily_Demand_Mean"]*x["Lead_Time_Days"]+x["Safety_Stock_Units"]
    x["Annual_Holding_Cost_per_Unit_INR"]=x["Unit_Cost_INR"]*holding_rate
    x["Annual_Ordering_Cost_at_EOQ_INR"]=np.where(x["EOQ_Units"]>0,
        (x["Annual_Demand_Units"]/x["EOQ_Units"])*x["Annual_Order_Cost_INR"],0)
    x["Annual_Holding_Cost_at_EOQ_INR"]=(x["EOQ_Units"]/2)*x["Annual_Holding_Cost_per_Unit_INR"]
    x["Relevant_Annual_Cost_at_EOQ_INR"]=x["Annual_Ordering_Cost_at_EOQ_INR"]+x["Annual_Holding_Cost_at_EOQ_INR"]
    x["Annual_Consumption_Value_INR"]=x["Annual_Demand_Units"]*x["Unit_Cost_INR"]
    x["Stock_Value_INR"]=x["Current_Stock"]*x["Unit_Cost_INR"]
    x["Stock_Status"]=np.where(x["Current_Stock"]<=x["Reorder_Point_Units"],"REORDER NOW",
                        np.where(x["Current_Stock"]<=1.25*x["Reorder_Point_Units"],"WATCH","HEALTHY"))
    # ABC analysis: descending annual consumption value and cumulative percentage
    x=x.sort_values("Annual_Consumption_Value_INR",ascending=False).reset_index(drop=True)
    total=x["Annual_Consumption_Value_INR"].sum()
    x["Cumulative_Value_Pct"]=x["Annual_Consumption_Value_INR"].cumsum()/total*100 if total else 0
    x["ABC_Class"]=np.select([x["Cumulative_Value_Pct"]<=80,x["Cumulative_Value_Pct"]<=95],
                              ["A","B"],default="C")
    return x

def money(v):
    return f"₹{v:,.0f}"

if "inventory" not in st.session_state:
    st.session_state.inventory=load_csv(INV_PATH)
if "history" not in st.session_state:
    st.session_state.history=load_csv(HIST_PATH)

st.title("📦 Smart Inventory Optimization System")
st.caption("An IEM decision-support prototype for inventory analysis, replenishment planning and cost estimation.")
with st.sidebar:
    st.header("Model settings")
    service = st.selectbox("Target service level", ["90%","95%","97.5%","99%"], index=1)
    z_map={"90%":1.282,"95%":1.645,"97.5%":1.960,"99%":2.326}
    z=z_map[service]
    working_days=st.number_input("Working days per year",min_value=200,max_value=365,value=300,step=5)
    holding_rate=st.slider("Annual holding cost rate (%)",min_value=5,max_value=40,value=20,step=1)/100
    st.divider()
    st.info("Sample data is simulated for demonstration. Replace it with verified business data before making operational decisions.")

try:
    inv=validate_inventory(st.session_state.inventory)
    hist=validate_history(st.session_state.history)
    metrics=calculate_metrics(inv,hist,z,working_days,holding_rate)
except Exception as e:
    st.error(str(e))
    st.stop()

pages=st.tabs(["Overview","Inventory & Reorder","ABC Analysis","Demand Forecast","Cost Analysis","Data Management","Methodology"])
with pages[0]:
    st.subheader("Inventory health at a glance")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("SKUs tracked",f"{len(metrics):,}")
    c2.metric("Total stock value",money(metrics["Stock_Value_INR"].sum()))
    c3.metric("Items to reorder",int((metrics["Stock_Status"]=="REORDER NOW").sum()))
    c4.metric("Items to watch",int((metrics["Stock_Status"]=="WATCH").sum()))
    left,right=st.columns(2)
    with left:
        status=metrics["Stock_Status"].value_counts().rename_axis("Status").reset_index(name="SKU_Count")
        st.plotly_chart(px.pie(status,names="Status",values="SKU_Count",title="Stock status distribution",hole=.45),use_container_width=True)
    with right:
        cat=metrics.groupby("Category",as_index=False)["Stock_Value_INR"].sum()
        st.plotly_chart(px.bar(cat,x="Category",y="Stock_Value_INR",title="Current stock value by category"),use_container_width=True)
    st.subheader("Priority actions")
    priority=metrics[metrics["Stock_Status"]!="HEALTHY"][["SKU","Product","Current_Stock","Reorder_Point_Units","Stock_Status","Supplier"]]
    if priority.empty: st.success("No SKUs currently fall below the reorder/watch thresholds.")
    else: st.dataframe(priority.sort_values("Stock_Status"),use_container_width=True,hide_index=True)
    st.caption("Stock status compares current on-hand stock with the calculated reorder point. It is a decision aid, not a purchase order.")

with pages[1]:
    st.subheader("Inventory position and replenishment recommendations")
    selected=st.selectbox("Select product",metrics["SKU"]+" | "+metrics["Product"])
    sku=selected.split(" | ")[0]
    row=metrics[metrics["SKU"]==sku].iloc[0]
    a,b,c,d=st.columns(4)
    a.metric("Current stock",f'{row["Current_Stock"]:,.0f} {row["Unit"]}')
    b.metric("EOQ recommendation",f'{row["EOQ_Units"]:,.0f} {row["Unit"]}')
    c.metric("Reorder point",f'{row["Reorder_Point_Units"]:,.0f} {row["Unit"]}')
    d.metric("Safety stock",f'{row["Safety_Stock_Units"]:,.0f} {row["Unit"]}')
    st.write(f'**Status:** {row["Stock_Status"]}  |  **ABC class:** {row["ABC_Class"]}  |  **Supplier:** {row["Supplier"]}')
    st.write("**Calculation inputs**")
    st.dataframe(pd.DataFrame({"Input":["Annual demand","Unit cost","Order cost per order","Lead time","Daily demand standard deviation"],
        "Value":[row["Annual_Demand_Units"],money(row["Unit_Cost_INR"]),money(row["Annual_Order_Cost_INR"]),
                 f'{row["Lead_Time_Days"]} days',f'{row["Daily_Demand_StdDev"]:.2f} {row["Unit"]}']}),hide_index=True,use_container_width=True)
    st.download_button("Download replenishment analysis (CSV)",metrics.to_csv(index=False).encode("utf-8"),
                       "inventory_optimization_results.csv","text/csv")
    st.subheader("All SKU recommendations")
    st.dataframe(metrics[["SKU","Product","Current_Stock","EOQ_Units","Safety_Stock_Units","Reorder_Point_Units","Stock_Status","ABC_Class"]],
                 use_container_width=True,hide_index=True)

with pages[2]:
    st.subheader("ABC inventory classification")
    st.write("ABC analysis ranks items by annual consumption value (annual demand × unit cost). The thresholds used here are A: first 80%, B: next 15%, C: remaining 5%.")
    abc=metrics.groupby("ABC_Class",as_index=False).agg(SKUs=("SKU","count"),Annual_Value_INR=("Annual_Consumption_Value_INR","sum"))
    abc["Value_Share_Pct"]=abc["Annual_Value_INR"]/abc["Annual_Value_INR"].sum()*100
    c1,c2,c3=st.columns(3)
    for col,cl in zip([c1,c2,c3],["A","B","C"]):
        r=abc[abc["ABC_Class"]==cl]
        col.metric(f"Class {cl} SKUs",int(r["SKUs"].sum()) if not r.empty else 0,
                   f'{r["Value_Share_Pct"].sum():.1f}% of annual value' if not r.empty else "0% of annual value")
    st.plotly_chart(px.bar(metrics,x="SKU",y="Annual_Consumption_Value_INR",color="ABC_Class",
                           title="Annual consumption value by SKU"),use_container_width=True)
    st.dataframe(metrics[["SKU","Product","Annual_Consumption_Value_INR","Cumulative_Value_Pct","ABC_Class"]],
                 use_container_width=True,hide_index=True)

with pages[3]:
    st.subheader("Demand history and simple forecast")
    sku_options=hist["SKU"].drop_duplicates().tolist()
    chosen=st.selectbox("Choose SKU for forecast",sku_options,key="forecast_sku")
    h=hist[hist["SKU"]==chosen].sort_values("Month").copy()
    h["Month_Label"]=h["Month"].dt.strftime("%Y-%m")
    window=st.slider("Moving average window (months)",min_value=2,max_value=6,value=3)
    h["Moving_Average"]=h["Demand_Units"].rolling(window).mean()
    st.plotly_chart(px.line(h,x="Month_Label",y=["Demand_Units","Moving_Average"],
                            markers=True,title=f"Monthly demand and {window}-month moving average: {chosen}"),
                    use_container_width=True)
    recent=float(h["Demand_Units"].tail(window).mean())
    st.metric(f"Next-month baseline forecast ({window}-month moving average)",f"{recent:,.1f} units")
    st.caption("This is a simple baseline forecast, not a validated machine-learning model. Evaluate forecast errors on holdout data before relying on it.")

with pages[4]:
    st.subheader("Inventory cost analysis")
    st.write("The estimate includes relevant annual ordering and cycle-stock holding costs at EOQ. It excludes purchase spend, shortage costs, taxes, quantity discounts and capacity constraints.")
    total_order=metrics["Annual_Ordering_Cost_at_EOQ_INR"].sum()
    total_hold=metrics["Annual_Holding_Cost_at_EOQ_INR"].sum()
    c1,c2,c3=st.columns(3)
    c1.metric("Ordering cost at EOQ",money(total_order))
    c2.metric("Cycle-stock holding cost",money(total_hold))
    c3.metric("Relevant annual cost",money(total_order+total_hold))
    cost=metrics[["SKU","Annual_Ordering_Cost_at_EOQ_INR","Annual_Holding_Cost_at_EOQ_INR"]].melt(
        id_vars="SKU",var_name="Cost_Type",value_name="Cost_INR")
    st.plotly_chart(px.bar(cost,x="SKU",y="Cost_INR",color="Cost_Type",barmode="group",
                           title="Estimated annual relevant costs by SKU"),use_container_width=True)
    st.dataframe(metrics[["SKU","Product","Annual_Ordering_Cost_at_EOQ_INR","Annual_Holding_Cost_at_EOQ_INR","Relevant_Annual_Cost_at_EOQ_INR"]],
                 use_container_width=True,hide_index=True)

with pages[5]:
    st.subheader("Upload or download data")
    st.warning("The app uses session-only edits. Download your updated CSV before closing or refreshing the app.")
    st.markdown("**Inventory master CSV columns:** "+", ".join(REQUIRED_INV))
    up_inv=st.file_uploader("Upload inventory master CSV",type=["csv"],key="up_inv")
    if up_inv:
        try:
            new_inv=validate_inventory(pd.read_csv(up_inv))
            st.session_state.inventory=new_inv
            st.success(f"Loaded {len(new_inv)} inventory records for this session.")
            st.rerun()
        except Exception as e: st.error(str(e))
    st.markdown("**Sales history CSV columns:** "+", ".join(REQUIRED_HIST))
    up_hist=st.file_uploader("Upload monthly sales history CSV",type=["csv"],key="up_hist")
    if up_hist:
        try:
            new_hist=validate_history(pd.read_csv(up_hist))
            st.session_state.history=new_hist
            st.success(f"Loaded {len(new_hist)} demand records for this session.")
            st.rerun()
        except Exception as e: st.error(str(e))
    st.download_button("Download current inventory CSV",inv.to_csv(index=False).encode("utf-8"),"inventory_master.csv","text/csv")
    st.download_button("Download current demand history CSV",hist.to_csv(index=False).encode("utf-8"),"sales_history.csv","text/csv")
    st.subheader("Edit a stock quantity for a what-if scenario")
    edit_sku=st.selectbox("SKU to edit",inv["SKU"].tolist(),key="edit_sku")
    current=int(inv.loc[inv["SKU"]==edit_sku,"Current_Stock"].iloc[0])
    new_stock=st.number_input("Scenario stock quantity",min_value=0,value=current,step=1)
    if st.button("Apply scenario stock quantity"):
        st.session_state.inventory.loc[st.session_state.inventory["SKU"]==edit_sku,"Current_Stock"]=new_stock
        st.success("Scenario updated. Return to Overview or Inventory & Reorder.")
        st.rerun()
    if st.button("Reset to original sample data"):
        st.session_state.inventory=load_csv(INV_PATH)
        st.session_state.history=load_csv(HIST_PATH)
        st.success("Sample data restored.")
        st.rerun()

with pages[6]:
    st.subheader("Methodology and assumptions")
    st.markdown("""
**1. Economic Order Quantity (EOQ)**  
EOQ = √(2DS / H), where D is annual demand (units/year), S is ordering cost per order (₹/order), and H is annual holding cost per unit (₹/unit/year). This prototype uses H = unit cost × annual holding-rate assumption.

**2. Safety stock**  
Safety stock = z × σd × √L, assuming independent daily demand variation and fixed lead time. z is the normal-distribution service-level factor, σd is daily demand standard deviation, and L is lead time in days.

**3. Reorder point (ROP)**  
ROP = average daily demand × lead time + safety stock. Average daily demand = annual demand / working days per year.

**4. ABC analysis**  
Annual consumption value = annual demand × unit cost. SKUs are ranked from highest to lowest value and classified using cumulative-value thresholds of 80%, 95% and 100%.

**5. Moving-average forecast**  
The next-month baseline is the arithmetic mean of the latest N months. It is intentionally simple and should be compared against naive or seasonal baselines using MAE/MAPE on unseen months.

**Important assumptions and limitations**
- Demand is represented by monthly historical observations and a supplied annual demand estimate.
- Lead time is treated as fixed; variable lead time is not modelled.
- Daily demand variation is assumed independent for the safety-stock formula.
- EOQ assumes stable demand, constant ordering cost, constant holding cost, instantaneous replenishment and no quantity discounts.
- ABC thresholds are conventional heuristics, not universal rules.
- The sample data is simulated and must not be presented as real company data.
- Recommendations are decision-support estimates, not automatic purchase orders.
""")
    st.info("For a real deployment, add user authentication, database persistence, supplier constraints, stock transaction history, forecast back-testing and audit logs.")

st.sidebar.caption("Prototype version 1.0 | Simulated demonstration dataset")
