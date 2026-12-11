import os, sys
from pathlib import Path
import oracledb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
py = pd.read_csv(ROOT / "data/clean/restaurant_summary_python.csv")
pd_delay = pd.read_csv(ROOT / "data/clean/delay_causes_python.csv")

conn = oracledb.connect(user=os.environ["ORA_USER"], password=os.environ["ORA_PASSWORD"], dsn=os.environ["ORA_DSN"])
ora = pd.read_sql("SELECT * FROM v_restaurant_summary", conn)
top = pd.read_sql("SELECT restaurant_id, rank_top FROM v_top10_restaurants", conn)
dl = pd.read_sql("SELECT * FROM v_delay_causes", conn)
conn.close()
for df in (ora, top, dl):
    df.columns = [c.lower() for c in df.columns]

j = py.merge(ora, on="restaurant_id", suffixes=("_py", "_ora"))
py_top = set(py[py.rank_top <= 10].restaurant_id)
dm = pd_delay.merge(dl, on="delay_cause", suffixes=("_py", "_ora"))

checks = {
    "restaurant count": len(py) == len(ora),
    "valid orders": (j.valid_orders_py == j.valid_orders_ora).all(),
    "avg delivery time": (j.avg_delivery_min_py - j.avg_delivery_min_ora).abs().max() < 0.01,
    "avg rating": ((j.avg_rating_py - j.avg_rating_ora).abs().fillna(0) < 0.01).all(),
    "top 10 same restaurants": py_top == set(top.restaurant_id),
    "delay cause counts": len(dm) == len(pd_delay) and (dm.delayed_orders_py == dm.delayed_orders_ora).all(),
}
for k, v in checks.items():
    print("OK  " if v else "FAIL", k)
sys.exit(0 if all(checks.values()) else 1)
