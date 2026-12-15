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
