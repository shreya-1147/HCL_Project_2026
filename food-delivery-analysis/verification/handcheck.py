import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config as C

s = pd.read_csv(ROOT / "data/clean/restaurant_summary_python.csv")
o = pd.read_csv(ROOT / "data/clean/orders.csv")

ok = s[s.valid_orders >= C.MIN_VALID_ORDERS]
has_out = o[o.is_outlier == "Y"].restaurant_id.unique()
pick = list(ok[ok.restaurant_id.isin(has_out)].restaurant_id.head(2))      # restaurants that have outliers
pick += list(ok[~ok.restaurant_id.isin(pick)].sample(3, random_state=C.SEED).restaurant_id)

sheet = s[s.restaurant_id.isin(pick)][["restaurant_id", "restaurant_name", "valid_orders", "avg_delivery_min", "avg_rating"]].copy()
sheet = sheet.rename(columns={"avg_delivery_min": "python_avg_delivery", "avg_rating": "python_avg_rating"})
sheet["MANUAL_avg_delivery"] = ""
sheet["MANUAL_avg_rating"] = ""
sheet["MATCH_Y_N"] = ""
sheet.to_csv(ROOT / "verification/handcheck_5_restaurants.csv", index=False)
o[o.restaurant_id.isin(pick)].sort_values(["restaurant_id", "order_id"]).to_csv(
    ROOT / "verification/handcheck_orders.csv", index=False)
print("picked:", pick)
