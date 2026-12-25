"""
Zippto Night Owl — reproducible data pipeline.
Run: python analysis.py --zip zippto_night_owl_v1.zip --out outputs
"""
import argparse, zipfile, os, json
import pandas as pd
import numpy as np

CITY_MAP = {
    "blr":"Bengaluru", "bangalore":"Bengaluru", "bengaluru":"Bengaluru",
    "mumbai":"Mumbai", "bombay":"Mumbai",
    "gurgaon":"Gurugram", "gurugram":"Gurugram",
    "hyd":"Hyderabad", "hyderabad":"Hyderabad"
}
LAUNCH = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

def parse_ist(value):
    ts = pd.Timestamp(value)
    return ts.tz_localize("Asia/Kolkata") if ts.tzinfo is None else ts.tz_convert("Asia/Kolkata")

def main(zip_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(os.path.dirname(os.path.abspath(zip_path)))
    folder = os.path.dirname(os.path.abspath(zip_path))
    raw = pd.read_csv(os.path.join(folder, "orders.csv"))
    customers = pd.read_csv(os.path.join(folder, "customers.csv"))
    stores = pd.read_csv(os.path.join(folder, "stores.csv"))
    assignment = pd.read_csv(os.path.join(folder, "experiment_assignment.csv"))
    rider_costs = pd.read_csv(os.path.join(folder, "cost_rider_by_hour.csv"))
    costs = json.load(open(os.path.join(folder, "cost_sheet.json")))

    raw_rows = len(raw)
    raw_exact_dups = int(raw.duplicated().sum())
    raw_dup_ids = int(raw.order_id.duplicated().sum())
    raw_naive = int((~raw.created_at.str.endswith("Z")).sum())
    raw_utc = int(raw.created_at.str.endswith("Z").sum())
    raw_city_alias = int((~raw.city.str.strip().str.lower().isin(["bengaluru","mumbai","gurugram","hyderabad"])).sum())

    raw["dt_ist"] = raw.created_at.map(parse_ist)
    raw["city"] = raw.city.str.strip().str.lower().map(CITY_MAP)
    # Duplicate copies represent the same logical order after timezone and city normalization.
    # Prefer the app record; otherwise retain the available row.
    raw["_source_priority"] = raw.source_system.map({"legacy_pos": 0, "app": 1}).fillna(-1)
    raw = raw.sort_values("_source_priority").drop_duplicates("order_id", keep="last").drop(columns="_source_priority").copy()
    unique_test = int(raw.is_test.sum())
    raw = raw[~raw.is_test].copy()

    refund = raw[raw.status.eq("REFUNDED")].copy()
    refund["base_order_id"] = refund.order_id.str.replace(r"-R$", "", regex=True)
    refund_adj = refund.groupby("base_order_id").agg(
        refund_gmv=("gmv","sum"), refund_rows=("order_id","count")
    ).reset_index()

    delivered = raw[raw.status.eq("DELIVERED")].copy()
    delivered = delivered.merge(refund_adj, left_on="order_id", right_on="base_order_id", how="left")
    delivered["refund_gmv"] = delivered.refund_gmv.fillna(0)
    delivered["net_revenue"] = costs["gross_margin_on_goods"] * (
        delivered.gmv - delivered.discount + delivered.refund_gmv
    ) + delivered.delivery_fee
    delivered["hour"] = delivered.dt_ist.dt.hour
    delivered["is_night"] = delivered.hour.between(0,3)
    delivered["rider_cost"] = delivered.hour.map(rider_costs.set_index("hour").rider_cost_per_order)
    delivered["packaging_cost"] = costs["packaging_cost_per_order"]
    delivered = delivered.merge(stores[["store_id","night_enabled"]], on="store_id", how="left")
    delivered["night_date"] = delivered.dt_ist.dt.date
    delivered["night_program"] = delivered.is_night & (delivered.dt_ist >= LAUNCH) & delivered.night_enabled
    # Allocate fixed night-store costs across ALL eligible store-nights since launch,
    # including store-nights with zero orders. For city/order reporting, each city's
    # full fixed cost is spread across that city's delivered night orders.
    launch_date = LAUNCH.date()
    last_date = delivered.loc[delivered.dt_ist >= LAUNCH, "night_date"].max()
    eligible_stores = stores.loc[stores.night_enabled, ["store_id", "city"]].copy()
    all_dates = pd.date_range(launch_date, last_date, freq="D").date
    store_nights_all = pd.MultiIndex.from_product(
        [eligible_stores.store_id, all_dates], names=["store_id", "night_date"]
    ).to_frame(index=False).merge(eligible_stores, on="store_id", how="left")
    fixed_cost_by_city = (store_nights_all.groupby("city").size() *
                          costs["night_store_cost_per_store_per_night_inr"])
    night_orders_by_city = delivered.loc[delivered.night_program].groupby("city").size()
    city_cost_per_order = (fixed_cost_by_city / night_orders_by_city).to_dict()
    delivered["store_cost"] = np.where(
        delivered.night_program, delivered.city.map(city_cost_per_order), 0.0
    )
    delivered["contribution_margin"] = (
        delivered.net_revenue - delivered.rider_cost - delivered.packaging_cost - delivered.store_cost
    )
    delivered["on_time_pct"] = (delivered.delivered_minutes <= delivered.promised_minutes).astype(int)
    delivered["hour_band"] = pd.cut(
        delivered.hour, [-1,3,5,11,16,21,23],
        labels=["00-03 Night","04-05 Early AM","06-11 Morning","12-16 Afternoon","17-21 Evening","22-23 Late night"]
    ).astype(str)
    delivered["week"] = delivered.dt_ist.dt.tz_localize(None).dt.to_period("W").apply(lambda x: x.start_time.strftime("%Y-%m-%d"))

    assignment["assigned_at"] = pd.to_datetime(assignment.assigned_at).dt.tz_localize("Asia/Kolkata")
    delivered = delivered.merge(assignment[["customer_id","experiment_group","assigned_at"]], on="customer_id", how="left")
    delivered["is_experiment_period"] = delivered.dt_ist >= delivered.assigned_at
    delivered.to_csv(os.path.join(out_dir,"clean_orders.csv"), index=False)

    city_hour = delivered.groupby(["city","hour_band"], observed=True).agg(
        orders=("order_id","size"), gmv=("gmv","sum"), net_revenue=("net_revenue","sum"),
        rider_cost=("rider_cost","sum"), packaging_cost=("packaging_cost","sum"),
        store_cost=("store_cost","sum"), contribution=("contribution_margin","sum"),
        margin_per_order=("contribution_margin","mean")
    ).reset_index()
    city_hour.to_csv(os.path.join(out_dir,"city_hour_economics.csv"), index=False)

    audit = pd.DataFrame([
        ["Raw order rows",raw_rows,raw_rows,"Input rows"],
        ["Duplicate order_id extra rows",raw_dup_ids,0,"Deduplicated after timezone/city normalization; app copy preferred"],
        ["Exact duplicate rows",raw_exact_dups,0,"Removed within order_id deduplication"],
        ["Noncanonical city spellings/aliases",raw_city_alias,0,"Canonicalized four city names"],
        ["Naive timestamps interpreted as IST",raw_naive,raw_naive,"Naive timestamps localized to Asia/Kolkata; paired duplicate records confirm +05:30 offset"],
        ["UTC Z timestamps converted to IST",raw_utc,raw_utc,"Timezone-aware timestamps converted to Asia/Kolkata"],
        ["Unique refund adjustment rows",len(refund),0,"-R rows linked to base order; negative GMV retained in net revenue, not counted as delivery"],
        ["Unique test orders",unique_test,0,"Removed is_test rows"],
        ["Cancelled orders after test removal",int(raw.status.eq("CANCELLED").sum()),0,"Excluded from delivered-order unit economics"],
        ["Delivered orders",len(delivered),len(delivered),"Final delivered-order analysis population"],
    ], columns=["issue","before_count","after_count","fix"])
    audit.to_csv(os.path.join(out_dir,"data_quality_audit.csv"), index=False)
    print(audit.to_string(index=False))
    print("\nDelivered orders:",len(delivered))
    print("Night programme orders:",int(delivered.night_program.sum()))
    print("Night CM/order:",round(delivered.loc[delivered.night_program,"contribution_margin"].mean(),2))
    print("Overall CM/order:",round(delivered.contribution_margin.mean(),2))

if __name__ == "__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--zip", default="input_v1.1.zip")
    ap.add_argument("--out", default="outputs")
    args=ap.parse_args()
    main(args.zip,args.out)
