"""Rebuild the SQLite database and export reproducible supply-chain KPIs."""
from pathlib import Path
import sqlite3
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "olist.db"
OUT = ROOT / "outputs" / "processed"
CHARTS = ROOT / "outputs" / "charts"
TABLES = {
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "categories": "product_category_name_translation.csv",
}
OPTIONAL = {"reviews": "olist_order_reviews_dataset.csv",
            "customers": "olist_customers_dataset.csv"}
KEYS = {"orders": ["order_id"], "order_items": ["order_id", "order_item_id"],
        "sellers": ["seller_id"], "products": ["product_id"],
        "categories": ["product_category_name"]}

def load(conn):
    missing = [v for v in TABLES.values() if not (RAW / v).is_file()]
    if missing:
        raise FileNotFoundError("Download required CSVs into data/raw: " + ", ".join(missing))
    audit = []
    for name, filename in {**TABLES, **OPTIONAL}.items():
        conn.execute(f"DROP TABLE IF EXISTS {name}")
        path = RAW / filename
        if not path.is_file():
            continue
        df = pd.read_csv(path)
        if name in KEYS:
            keys = KEYS[name]
            bad = df[keys].isna().any(axis=1)
            dup = df.duplicated(keys, keep=False)
            if bad.any() or dup.any():
                raise ValueError(f"{name}: null or duplicate primary keys")
        if name == "order_items":
            df["price"] = pd.to_numeric(df["price"], errors="coerce")
            if df["price"].isna().any() or (df["price"] < 0).any():
                raise ValueError("Missing or negative item prices")
        df.to_sql(name, conn, if_exists="replace", index=False)
        audit.append({"table": name, "rows": len(df), "null_cells": int(df.isna().sum().sum())})
    for name, keys in KEYS.items():
        conn.execute(f"CREATE UNIQUE INDEX idx_{name} ON {name} ({','.join(keys)})")
    for view in ["eligible_items", "eligible_orders"]:
        conn.execute(f"DROP VIEW IF EXISTS {view}")
    conn.executescript((ROOT / "sql" / "metrics.sql").read_text(encoding="utf-8"))
    return pd.DataFrame(audit)

def query(conn, sql):
    return pd.read_sql_query(sql, conn)

def save(name, df):
    df.to_csv(OUT / f"{name}.csv", index=False)
    return df

def segment(items, key):
    # One order per segment for SLA. An order can appear in multiple segments;
    # sales value is summed at line-item grain, never at duplicated order grain.
    orders = items.drop_duplicates([key, "order_id"]).copy()
    result = orders.groupby(key, dropna=False).agg(
        orders=("order_id", "size"), late_orders=("late", "sum"),
        avg_lead_days=("lead_days", "mean"), median_lead_days=("lead_days", "median"),
        p90_lead_days=("lead_days", lambda x: x.quantile(.9))
    )
    result["delay_rate_pct"] = 100 * result.late_orders / result.orders
    result["avg_days_late"] = orders.loc[orders.late.eq(1)].groupby(key).days_late.mean()
    values = items.assign(late_sales=items.price * items.late).groupby(key).agg(
        sales=("price", "sum"), delayed_sales=("late_sales", "sum"))
    result = result.join(values)
    result["delayed_sales_pct"] = 100 * result.delayed_sales / result.sales.where(result.sales.ne(0))
    result["on_time_pct"] = 100 - result.delay_rate_pct
    return result.reset_index().sort_values("delayed_sales", ascending=False)

def stage_analysis(orders):
    o = orders.copy()
    for c in ["order_purchase_timestamp", "order_approved_at",
              "order_delivered_carrier_date", "order_delivered_customer_date"]:
        o[c] = pd.to_datetime(o[c], errors="coerce")
    stages = {
        "approval_days": ("order_approved_at", "order_purchase_timestamp"),
        "processing_days": ("order_delivered_carrier_date", "order_approved_at"),
        "transit_days": ("order_delivered_customer_date", "order_delivered_carrier_date"),
    }
    for metric, (end, start) in stages.items():
        o[metric] = (o[end] - o[start]).dt.total_seconds() / 86400
        o.loc[o[metric] < 0, metric] = float("nan")
    # Same complete-case population for all stages so means can be compared.
    valid = o.dropna(subset=list(stages)).copy()
    summary = valid.groupby("late").agg(
        orders=("order_id", "size"), **{k: (k, "mean") for k in stages})
    return o, summary.reset_index(), len(valid)

def monthly_analysis(all_orders, eligible):
    all_orders = all_orders.copy()
    eligible = eligible.copy()
    for d in [all_orders, eligible]:
        d["month"] = pd.to_datetime(d.order_purchase_timestamp, errors="coerce").dt.to_period("M").astype(str)
    months = all_orders.groupby("month").size().rename("purchased_orders").to_frame()
    sla = eligible.groupby("month").agg(delivered_orders=("order_id", "size"),
        late_orders=("late", "sum"), avg_lead_days=("lead_days", "mean"))
    months = months.join(sla)
    months["delay_rate_pct"] = 100 * months.late_orders / months.delivered_orders
    # Boundary months may be partial; last months may have immature delivery cohorts.
    months["boundary_month"] = months.index.isin([months.index.min(), months.index.max()])
    return months.reset_index()

def review_analysis(conn, orders):
    reviews = query(conn, "SELECT order_id, review_score FROM reviews")
    reviews["review_score"] = pd.to_numeric(reviews.review_score, errors="coerce")
    reviews = reviews.loc[reviews.review_score.between(1,5)].groupby("order_id", as_index=False).review_score.mean()
    joined = orders.merge(reviews, on="order_id", how="inner", validate="one_to_one")
    joined["delivery_band"] = pd.cut(joined.days_late, [-1,0,3,7,float("inf")],
        labels=["On time or early","1–3 days late","4–7 days late","8+ days late"])
    return joined.groupby("delivery_band", observed=True).agg(
        reviewed_orders=("order_id","size"), avg_review_score=("review_score","mean"),
        low_score_pct=("review_score",lambda x: 100 * (x <= 2).mean())).reset_index()

def chart(df, metric, label, name, minimum=0):
    subset = df.loc[df.orders.ge(minimum)].nlargest(12, metric).sort_values(metric)
    if subset.empty:
        return
    fig, ax = plt.subplots(figsize=(10,6))
    ax.barh(subset[label].astype(str), subset[metric])
    ax.set_title(metric.replace("_", " ").title())
    ax.set_xlabel(metric.replace("_", " "))
    fig.tight_layout()
    fig.savefig(CHARTS / f"{name}.png", dpi=150)
    plt.close(fig)

def run():
    OUT.mkdir(parents=True, exist_ok=True)
    CHARTS.mkdir(parents=True, exist_ok=True)
    DB.parent.mkdir(parents=True, exist_ok=True)
    # Remove stale optional results if the input is not available this run.
    for path in [OUT / "reviews.csv", OUT / "destination_routes.csv"]:
        path.unlink(missing_ok=True)
    with sqlite3.connect(DB) as conn:
        audit = load(conn)
        orders = query(conn, "SELECT * FROM eligible_orders")
        items = query(conn, "SELECT * FROM eligible_items")
        all_orders = query(conn, "SELECT order_id, order_status, order_purchase_timestamp FROM orders")
        if orders.empty or items.empty:
            raise ValueError("No eligible delivered orders or items")
        matched = items.order_id.nunique()
        if items.duplicated(["order_id","order_item_id"]).any():
            raise ValueError("Unexpected duplicated line items after joins")
        total_sales = float(items.price.sum())
        delayed_sales = float((items.price * items.late).sum())
        late_orders = int(orders.late.sum())
        metrics = {
            "source_orders": len(all_orders), "eligible_delivered_orders": len(orders),
            "excluded_orders": len(all_orders)-len(orders),
            "eligible_orders_with_items": matched,
            "eligible_orders_without_items": len(orders)-matched,
            "eligible_items": len(items), "late_orders": late_orders,
            "on_time_pct": 100*(1-late_orders/len(orders)),
            "avg_lead_days": float(orders.lead_days.mean()),
            "median_lead_days": float(orders.lead_days.median()),
            "p90_lead_days": float(orders.lead_days.quantile(.9)),
            "avg_days_late": float(orders.loc[orders.late.eq(1),"days_late"].mean()) if late_orders else None,
            "sales_brl": total_sales, "delayed_sales_brl": delayed_sales,
            "delayed_sales_pct": 100*delayed_sales/total_sales if total_sales else None,
        }
        categories = save("categories", segment(items, "category"))
        states = save("seller_states", segment(items, "seller_state"))
        sellers = segment(items, "seller_id")
        # Order-level handover timestamp is a proxy for seller dispatch.
        # It cannot isolate individual seller responsibility on multi-seller orders.
        dispatch = items.copy()
        dispatch["handover"] = pd.to_datetime(dispatch.order_delivered_carrier_date, errors="coerce")
        dispatch["deadline"] = pd.to_datetime(dispatch.shipping_limit_date, errors="coerce")
        dispatch = dispatch.dropna(subset=["handover","deadline"])
        dispatch["by_deadline"] = dispatch.handover <= dispatch.deadline
        dispatch_summary = dispatch.groupby("seller_id").by_deadline.agg(["mean","size"])
        sellers = sellers.merge(dispatch_summary.rename(columns={"mean":"dispatch_on_time_fraction","size":"dispatch_items"}), on="seller_id", how="left")
        sellers["dispatch_on_time_pct"] = 100*sellers.pop("dispatch_on_time_fraction")
        save("sellers", sellers)
        _, stages, complete = stage_analysis(orders)
        save("fulfilment_stages", stages)
        metrics["complete_valid_stage_orders"] = complete
        save("monthly", monthly_analysis(all_orders, orders))
        save("data_quality", audit)
        save("order_status", all_orders.groupby("order_status").size().rename("orders").reset_index())
        if (RAW / OPTIONAL["reviews"]).exists():
            save("reviews", review_analysis(conn, orders))
        if (RAW / OPTIONAL["customers"]).exists():
            routes = query(conn, """SELECT i.order_id, i.seller_state,
                       COALESCE(c.customer_state,'Unknown') AS customer_state
                FROM eligible_items i JOIN orders o ON i.order_id=o.order_id
                LEFT JOIN customers c ON o.customer_id=c.customer_id
                GROUP BY i.order_id,i.seller_state,c.customer_state""")
            routes = routes.merge(orders[["order_id","late","lead_days"]], on="order_id", validate="many_to_one")
            save("destination_routes", routes.groupby(["seller_state","customer_state"]).agg(
                orders=("order_id","size"), delay_rate_pct=("late",lambda x:100*x.mean()),
                avg_lead_days=("lead_days","mean")).reset_index())
        # Reconcile complete segment sales to the overall denominator.
        for frame in [categories, states, sellers]:
            assert abs(frame.sales.sum()-total_sales) < .01
            assert abs(frame.delayed_sales.sum()-delayed_sales) < .01
        (OUT / "kpis.json").write_text(json.dumps(metrics, indent=2, allow_nan=False), encoding="utf-8")
        chart(categories, "delay_rate_pct", "category", "delay_rate_by_category", 100)
        chart(states, "avg_lead_days", "seller_state", "lead_time_by_state", 50)
        chart(categories, "delayed_sales", "category", "delayed_sales_by_category", 100)
        chart(states, "delayed_sales", "seller_state", "delayed_sales_by_state", 50)
        print(json.dumps(metrics, indent=2, allow_nan=False))
    return metrics

if __name__ == "__main__":
    run()
