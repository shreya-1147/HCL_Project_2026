import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config as C

CLEAN = ROOT / "data" / "clean"
DOCS = ROOT / "docs"
VERIF = ROOT / "verification"
APP_DIR = Path(__file__).resolve().parent

RESTAURANTS = pd.read_csv(CLEAN / "restaurants.csv", dtype=str)
ORDERS = pd.read_csv(CLEAN / "orders.csv")
ORDERS["month"] = ORDERS["order_date"].str.slice(0, 7)
ORDERS["delay_min"] = (ORDERS["delivery_min"] - ORDERS["promised_min"]).where(ORDERS["is_delayed"] == "Y", 0)
MERGED = ORDERS.merge(RESTAURANTS, on="restaurant_id", how="left")

HANDCHECK = pd.read_csv(VERIF / "handcheck_5_restaurants.csv").fillna("")


def parse_quality_report():
    rows = []
    md_path = DOCS / "data_quality_report.md"
    if md_path.exists():
        for line in md_path.read_text(encoding="utf-8").splitlines():
            if line.startswith("|") and not line.startswith("| Check") and not line.startswith("|---"):
                parts = [p.strip() for p in line.strip("|").split("|")]
                if len(parts) == 2:
                    rows.append({"check": parts[0], "count": parts[1]})
    return rows


def build_payload(city="All", cuisine="All", month="All"):
    df = MERGED
    rest_df = RESTAURANTS

    if city != "All":
        df = df[df["city"] == city]
        rest_df = rest_df[rest_df["city"] == city]
    if cuisine != "All":
        df = df[df["cuisine"] == cuisine]
        rest_df = rest_df[rest_df["cuisine"] == cuisine]
    if month != "All":
        df = df[df["month"] == month]

    valid = df[df["is_outlier"] == "N"]
    total_orders = int(len(df))
    valid_orders = int(len(valid))
    unrated_orders = int(df["rating"].isna().sum())
    avg_delivery = round(float(valid["delivery_min"].mean()), 2) if valid_orders else None
    avg_rating = round(float(df["rating"].mean()), 2) if df["rating"].notna().any() else None
    delayed_valid = int((valid["is_delayed"] == "Y").sum())
    delayed_pct = round(delayed_valid / valid_orders * 100, 2) if valid_orders else 0.0

    # Monthly summary (mirrors v_monthly_summary)
    monthly = []
    for m, g in df.groupby("month"):
        gv = g[g["is_outlier"] == "N"]
        monthly.append({
            "month": m,
            "orders": int(len(g)),
            "valid_orders": int(len(gv)),
            "avg_delivery_min": round(float(gv["delivery_min"].mean()), 2) if len(gv) else None,
            "avg_rating": round(float(g["rating"].mean()), 2) if g["rating"].notna().any() else None,
            "delayed_pct": round(float((gv["is_delayed"] == "Y").sum()) / len(gv) * 100, 2) if len(gv) else 0.0,
        })
    monthly.sort(key=lambda x: x["month"])

    # Restaurant summary (mirrors v_restaurant_summary)
    summary_rows = []
    for r in rest_df.itertuples(index=False):
        g = df[df["restaurant_id"] == r.restaurant_id]
        gv = g[g["is_outlier"] == "N"]
        t_cnt = int(len(g))
        v_cnt = int(len(gv))
        r_cnt = int(g["rating"].count())
        avg_d = round(float(gv["delivery_min"].mean()), 2) if v_cnt else None
        avg_r = round(float(g["rating"].mean()), 2) if r_cnt else None
        del_p = round(float((gv["is_delayed"] == "Y").sum()) / v_cnt * 100, 2) if v_cnt else 0.0
        summary_rows.append({
            "restaurant_id": r.restaurant_id,
            "restaurant_name": r.restaurant_name,
            "cuisine": r.cuisine,
            "city": r.city,
            "total_orders": t_cnt,
            "valid_orders": v_cnt,
            "avg_delivery_min": avg_d,
            "rated_orders": r_cnt,
            "avg_rating": avg_r,
            "delayed_pct": del_p,
            "rank_top": None,
        })

    elig = [x for x in summary_rows if x["valid_orders"] >= C.MIN_VALID_ORDERS and x["avg_rating"] is not None]
    for item in elig:
        better = sum(
            1 for other in elig
            if (other["avg_rating"] > item["avg_rating"])
            or (other["avg_rating"] == item["avg_rating"] and other["avg_delivery_min"] < item["avg_delivery_min"])
        )
        item["rank_top"] = 1 + better

    top10 = sorted([x for x in elig if x["rank_top"] <= C.TOP_N], key=lambda x: (x["rank_top"], x["restaurant_id"]))

    # Delay causes (mirrors v_delay_causes)
    delayed_df = valid[valid["is_delayed"] == "Y"]
    total_delayed = len(delayed_df)
    delay_causes = []
    if total_delayed > 0:
        for cause, g in delayed_df.groupby("delay_cause"):
            delay_causes.append({
                "delay_cause": cause,
                "delayed_orders": int(len(g)),
                "avg_delay_min": round(float(g["delay_min"].mean()), 2),
                "share_pct": round(len(g) / total_delayed * 100, 2),
            })
        delay_causes.sort(key=lambda x: x["delayed_orders"], reverse=True)

    # Drilldown by cause -> restaurant
    drilldown = {}
    if total_delayed > 0:
        for cause, gc in delayed_df.groupby("delay_cause"):
            rest_list = []
            for rid, gr in gc.groupby("restaurant_id"):
                meta = RESTAURANTS[RESTAURANTS["restaurant_id"] == rid].iloc[0]
                rest_list.append({
                    "restaurant_id": rid,
                    "restaurant_name": meta["restaurant_name"],
                    "cuisine": meta["cuisine"],
                    "city": meta["city"],
                    "delayed_orders": int(len(gr)),
                    "avg_delay_min": round(float(gr["delay_min"].mean()), 2),
                    "max_delay_min": int(gr["delay_min"].max()),
                })
            rest_list.sort(key=lambda x: (-x["delayed_orders"], -x["avg_delay_min"]))
            drilldown[cause] = rest_list

    return {
        "filters": {
            "cities": sorted(RESTAURANTS["city"].unique().tolist()),
            "cuisines": sorted(RESTAURANTS["cuisine"].unique().tolist()),
            "months": sorted(ORDERS["month"].unique().tolist()),
            "selected": {"city": city, "cuisine": cuisine, "month": month},
        },
        "kpis": {
            "total_orders": total_orders,
            "valid_orders": valid_orders,
            "avg_delivery_min": avg_delivery,
            "avg_rating": avg_rating,
            "delayed_pct": delayed_pct,
            "unrated_orders": unrated_orders,
            "delayed_valid_orders": delayed_valid,
            "eligible_restaurants": len(elig),
        },
        "monthly": monthly,
        "top10": top10,
        "restaurants": summary_rows,
        "delay_causes": delay_causes,
        "delay_drilldown": drilldown,
        "data_quality": parse_quality_report(),
        "handcheck": HANDCHECK.to_dict(orient="records"),
        "rules": {
            "min_valid_orders": C.MIN_VALID_ORDERS,
            "max_valid_delivery": C.MAX_VALID_DELIVERY,
            "top_n": C.TOP_N,
        },
    }


class DashboardHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/" or parsed.path == "/index.html":
            html = (APP_DIR / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if parsed.path == "/api/dashboard":
            qs = parse_qs(parsed.query)
            city = qs.get("city", ["All"])[0]
            cuisine = qs.get("cuisine", ["All"])[0]
            month = qs.get("month", ["All"])[0]
            payload = json.dumps(build_payload(city, cuisine, month)).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_error(404, "Not Found")

    def log_message(self, fmt, *args):
        # keep console output minimal
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8050
    server = ThreadingHTTPServer(("127.0.0.1", port), DashboardHandler)
    print(f"Dashboard running at http://localhost:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
