import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config as C

rng = np.random.default_rng(C.SEED)
raw = ROOT / "data" / "raw"
raw.mkdir(parents=True, exist_ok=True)

# restaurants
a = ["Spice", "Tandoor", "Green", "Royal", "Urban", "Little", "Golden", "Desi", "Fresh", "Hot"]
b = ["Kitchen", "House", "Bites", "Corner", "Express", "Table", "Junction", "Darbar"]
rest = pd.DataFrame({
    "restaurant_id": [f"R{i:03d}" for i in range(1, C.N_RESTAURANTS + 1)],
    "restaurant_name": [f"{a[i % 10]} {b[(i * 3) % 8]} {i}" for i in range(1, C.N_RESTAURANTS + 1)],
    "cuisine": [C.CUISINES[i % len(C.CUISINES)] for i in range(C.N_RESTAURANTS)],
    "city": [C.CITIES[i % len(C.CITIES)] for i in range(C.N_RESTAURANTS)],
})
quality = rng.uniform(0, 1, C.N_RESTAURANTS)      # hidden "how good is the restaurant"

# orders (the last restaurant gets orders only from the special case below)
n = C.N_ORDERS
w = rng.uniform(0.5, 1.5, C.N_RESTAURANTS - 1)
idx = rng.choice(C.N_RESTAURANTS - 1, size=n, p=w / w.sum())

dist = np.clip(rng.lognormal(1.3, 0.5, n), 0.5, 15).round(1)
promised = (np.ceil((30 + dist * 1.5) / 5) * 5).astype(int)
prep = np.clip(rng.normal(12 + (1 - quality[idx]) * 10, 3), 4, 40)
travel = dist * 3.2 + rng.normal(0, 3, n)

has_extra = rng.random(n) < 0.22
extra = np.where(has_extra, rng.uniform(8, 35, n), 0)
cause = np.where(has_extra, rng.choice(C.DELAY_CAUSES, size=n, p=[0.4, 0.15, 0.2, 0.15, 0.1]), "")

delivery = np.maximum(np.round(prep + travel + extra), 8).astype(int)
delayed = delivery > promised
cause = np.where(delayed, cause, "")               # cause only kept for late orders

rating = 2.6 + 2.0 * quality[idx] - delayed * 0.8 + rng.normal(0, 0.7, n)
rating = np.clip(np.round(rating), 1, 5)

dates = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, n), unit="D")

orders = pd.DataFrame({
    "order_id": [f"O{i:05d}" for i in range(1, n + 1)],
    "restaurant_id": [rest.restaurant_id[i] for i in idx],
    "order_date": dates.strftime("%Y-%m-%d"),
    "distance_km": dist,
    "promised_min": promised,
    "delivery_min": delivery,
    "rating": rating,
    "delay_cause": cause,
})

# ---- test case data ----
# 1. missing ratings (about 12 percent)
orders.loc[rng.choice(n, int(n * 0.12), replace=False), "rating"] = np.nan

# 2. very long delivery times, and two negative ones
long_rows = rng.choice(n, 10, replace=False)
orders.loc[long_rows[:8], "delivery_min"] = rng.integers(240, 600, 8)
orders.loc[long_rows[8:], "delivery_min"] = -10

# 3. one restaurant with only 5 orders, all 5 stars
few = rng.choice(n, 5, replace=False)
orders.loc[few, "restaurant_id"] = "R040"
orders.loc[few, "rating"] = 5

# 4. duplicate orders
orders = pd.concat([orders, orders.sample(6, random_state=1)], ignore_index=True)

# 5. messy restaurant ids
for i in rng.choice(len(orders), 3, replace=False):
    orders.at[i, "restaurant_id"] = " " + orders.at[i, "restaurant_id"].lower() + " "

rest.to_csv(raw / "restaurants.csv", index=False)
orders.to_csv(raw / "orders.csv", index=False)
print("raw data written:", len(rest), "restaurants,", len(orders), "order rows")
