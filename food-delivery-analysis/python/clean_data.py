import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config as C

raw, clean, docs = ROOT / "data/raw", ROOT / "data/clean", ROOT / "docs"
clean.mkdir(parents=True, exist_ok=True)
docs.mkdir(parents=True, exist_ok=True)
log = []

rest = pd.read_csv(raw / "restaurants.csv", dtype=str)
o = pd.read_csv(raw / "orders.csv", dtype={"order_id": str, "restaurant_id": str})
log.append(("Rows in raw orders file", len(o)))

# ids
messy = (o.restaurant_id != o.restaurant_id.str.strip().str.upper()).sum()
o["restaurant_id"] = o.restaurant_id.str.strip().str.upper()
o["order_id"] = o.order_id.str.strip().str.upper()
log.append(("Restaurant ids with spaces or lowercase (fixed)", int(messy)))

# duplicates
before = len(o)
o = o.drop_duplicates(subset="order_id", keep="first")
log.append(("Duplicate orders removed", before - len(o)))

# restaurants that are not in the restaurant list
orphan = ~o.restaurant_id.isin(rest.restaurant_id)
log.append(("Orders with unknown restaurant (dropped)", int(orphan.sum())))
o = o[~orphan]

# missing ratings stay empty, not zero
log.append(("Orders with no rating (kept as NULL)", int(o.rating.isna().sum())))

# outliers
o["is_outlier"] = np.where((o.delivery_min < 1) | (o.delivery_min > C.MAX_VALID_DELIVERY), "Y", "N")
log.append(("Delivery times outside 1-180 min (flagged, not deleted)", int((o.is_outlier == "Y").sum())))

# delay
o["is_delayed"] = np.where(o.delivery_min > o.promised_min, "Y", "N")
o["delay_min"] = np.where(o.is_delayed == "Y", o.delivery_min - o.promised_min, 0)
o["delay_cause"] = o.delay_cause.fillna("").str.strip()
o.loc[(o.is_delayed == "Y") & (o.delay_cause == ""), "delay_cause"] = "Not recorded"
o.loc[o.is_delayed == "N", "delay_cause"] = "None"

# ---- restaurant summary (python version) ----
valid = o[o.is_outlier == "N"]
s = rest.copy().set_index("restaurant_id")
s["total_orders"] = o.groupby("restaurant_id").size()
s["valid_orders"] = valid.groupby("restaurant_id").size()
s["avg_delivery_min"] = valid.groupby("restaurant_id").delivery_min.mean().round(2)
s["rated_orders"] = o.groupby("restaurant_id").rating.count()
s["avg_rating"] = o.groupby("restaurant_id").rating.mean().round(2)
late = valid[valid.is_delayed == "Y"].groupby("restaurant_id").size()
s["delayed_pct"] = (late / s.valid_orders * 100).round(2)
s[["total_orders", "valid_orders", "rated_orders"]] = s[["total_orders", "valid_orders", "rated_orders"]].fillna(0).astype(int)
s["delayed_pct"] = s.delayed_pct.fillna(0)
s = s.reset_index()

elig = s[(s.valid_orders >= C.MIN_VALID_ORDERS) & s.avg_rating.notna()]
def rank_of(r):
    better = (elig.avg_rating > r.avg_rating) | ((elig.avg_rating == r.avg_rating) & (elig.avg_delivery_min < r.avg_delivery_min))
    return 1 + int(better.sum())
s["rank_top"] = np.nan
s.loc[elig.index, "rank_top"] = elig.apply(rank_of, axis=1)

# ---- delay causes ----
d = valid[valid.is_delayed == "Y"].groupby("delay_cause").agg(
    delayed_orders=("order_id", "count"), avg_delay_min=("delay_min", "mean")).reset_index()
d["avg_delay_min"] = d.avg_delay_min.round(2)
d["share_pct"] = (d.delayed_orders / d.delayed_orders.sum() * 100).round(2)
d = d.sort_values("delayed_orders", ascending=False)

# ---- save ----
cols = ["order_id", "restaurant_id", "order_date", "distance_km", "promised_min", "delivery_min",
        "rating", "delay_cause", "is_outlier", "is_delayed"]
rest.to_csv(clean / "restaurants.csv", index=False)
o[cols].to_csv(clean / "orders.csv", index=False)
s.to_csv(clean / "restaurant_summary_python.csv", index=False)
d.to_csv(clean / "delay_causes_python.csv", index=False)

lines = ["# Data Quality Report", "", "| Check | Count |", "|---|---|"]
lines += [f"| {k} | {v} |" for k, v in log]
lines += ["", f"Orders after cleaning: {len(o)}",
          f"Restaurants with at least {C.MIN_VALID_ORDERS} valid orders: {len(elig)}",
          f"Delayed orders (valid only): {int((valid.is_delayed == 'Y').sum())}"]
(docs / "data_quality_report.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
print("\nTop 10:")
print(s[s.rank_top <= C.TOP_N].sort_values("rank_top")[["rank_top", "restaurant_id", "avg_rating", "avg_delivery_min"]].to_string(index=False))
