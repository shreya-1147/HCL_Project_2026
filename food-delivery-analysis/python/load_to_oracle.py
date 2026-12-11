import os
from datetime import datetime
from pathlib import Path
import oracledb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
clean = ROOT / "data" / "clean"

conn = oracledb.connect(user=os.environ["ORA_USER"], password=os.environ["ORA_PASSWORD"], dsn=os.environ["ORA_DSN"])
cur = conn.cursor()

def nn(v):
    return None if pd.isna(v) else v

r = pd.read_csv(clean / "restaurants.csv", dtype=str)
cur.executemany("INSERT INTO restaurant VALUES (:1,:2,:3,:4)", r.values.tolist())

o = pd.read_csv(clean / "orders.csv")
rows = [(x.order_id, x.restaurant_id, datetime.strptime(x.order_date, "%Y-%m-%d"), nn(x.distance_km),
         int(x.promised_min), int(x.delivery_min), None if pd.isna(x.rating) else int(x.rating),
         x.delay_cause, x.is_outlier, x.is_delayed) for x in o.itertuples()]
cur.executemany("INSERT INTO orders VALUES (:1,:2,:3,:4,:5,:6,:7,:8,:9,:10)", rows)
conn.commit()

for t in ("restaurant", "orders"):
    cur.execute(f"SELECT COUNT(*) FROM {t}")
    print(t, cur.fetchone()[0])
conn.close()
