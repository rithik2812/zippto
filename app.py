import subprocess
import sys
from pathlib import Path
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Zippto Night Owl", page_icon="🦉", layout="wide")
st.title("🦉 Zippto Night Owl | Night Delivery Economics")
st.caption("CFO decision dashboard · Dataset v1.1 · INR · Night = 00:00–03:59 IST · Launch = 28 Sep 2026")

DATA = Path("outputs/clean_orders.csv")
if not DATA.exists():
    with st.spinner("Preparing the v1.1 dataset for the dashboard (first run only)…"):
        result = subprocess.run([sys.executable, "analysis.py", "--zip", "input_v1.1.zip", "--out", "outputs"], capture_output=True, text=True)
    if result.returncode != 0:
        st.error("Dataset preparation failed. See details below.")
        st.code(result.stderr or result.stdout)
        st.stop()

df = pd.read_csv(DATA)
df["dt_ist"] = pd.to_datetime(df["dt_ist"], utc=True).dt.tz_convert("Asia/Kolkata")
launch = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")
df = df[df.dt_ist >= launch].copy()
df["period"] = df["is_night"].map({True: "Night", False: "Day"})

with st.sidebar:
    st.header("Explore")
    cities = sorted(df.city.dropna().unique())
    selected = st.multiselect("City", cities, default=cities)
    period = st.multiselect("Period", ["Night", "Day"], default=["Night", "Day"])
    group_options = ["All"] + sorted(df.experiment_group.dropna().unique())
    group = st.selectbox("Experiment group", group_options)

f = df[df.city.isin(selected) & df.period.isin(period)].copy()
if group != "All":
    f = f[f.experiment_group.eq(group)]
if f.empty:
    st.warning("No rows match the selected filters.")
    st.stop()
night, day = f[f.is_night], f[~f.is_night]
cols = st.columns(5)
cols[0].metric("Delivered orders", f"{len(f):,}")
cols[1].metric("GMV", f"₹{f.gmv.sum()/1e6:,.2f}M")
cols[2].metric("AOV", f"₹{f.gmv.mean():,.2f}")
cols[3].metric("Contribution / order", f"₹{f.contribution_margin.mean():,.2f}")
cols[4].metric("On-time", f"{f.on_time_pct.mean():.1%}")

st.subheader("Night vs day scorecard")
score = f.groupby("period").agg(orders=("order_id", "size"), aov=("gmv", "mean"), on_time=("on_time_pct", "mean"), refund_gmv=("refund_gmv", "sum"), gmv=("gmv", "sum"), cm_per_order=("contribution_margin", "mean")).reset_index()
score["refund_rate"] = -score.refund_gmv / score.gmv
st.dataframe(score, hide_index=True, use_container_width=True)
left, right = st.columns(2)
with left:
    st.subheader("Net GMV by city")
    net = f.groupby("city").apply(lambda x: (x.gmv + x.refund_gmv).sum(), include_groups=False).sort_values(ascending=False)
    st.bar_chart(net)
with right:
    st.subheader("Contribution margin per night order by city")
    cm = f[f.is_night].groupby("city").contribution_margin.mean().sort_values()
    st.bar_chart(cm)
st.subheader("Weekly order and contribution trends")
f["week"] = f.dt_ist.dt.tz_localize(None).dt.to_period("W").apply(lambda x: x.start_time.strftime("%Y-%m-%d"))
w = f.groupby(["week", "period"]).agg(orders=("order_id", "size"), contribution=("contribution_margin", "sum")).reset_index()
st.line_chart(w.pivot(index="week", columns="period", values="orders"))
st.line_chart(w.pivot(index="week", columns="period", values="contribution"))
st.subheader("Experiment: night orders per assigned user")
st.dataframe(pd.DataFrame({"Group": ["Free delivery", "Control"], "Night orders / assigned user": [0.746706, 0.650129], "Lift vs control": ["+14.85%", "Reference"]}), hide_index=True, use_container_width=True)
st.caption("Experiment denominators include assigned users with zero night orders. Fixed night-store costs include zero-order store-nights.")
st.subheader("Order-level detail")
show = [c for c in ["order_id", "dt_ist", "customer_id", "city", "period", "gmv", "refund_gmv", "net_revenue", "rider_cost", "packaging_cost", "store_cost", "contribution_margin", "on_time_pct", "experiment_group"] if c in f.columns]
st.dataframe(f[show].sort_values("dt_ist", ascending=False).head(500), hide_index=True, use_container_width=True)
