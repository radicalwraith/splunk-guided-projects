"""Send inventory_metrics.csv to Splunk HEC as metrics (Guided project 4).

Usage:  python3 send_metrics.py <HEC_TOKEN> [https://localhost:8088]
Each row becomes one metric data point: metric_name stock.on_hand, dimensions product_id and warehouse.
"""
import csv, json, ssl, sys, urllib.request

token = sys.argv[1]
url = (sys.argv[2] if len(sys.argv) > 2 else "https://localhost:8088") + "/services/collector"
ctx = ssl._create_unverified_context()  # lab only: Splunk's default certificate is self-signed
batch, sent = [], 0

def flush():
    global batch, sent
    if not batch:
        return
    req = urllib.request.Request(url, data="\n".join(batch).encode(), headers={"Authorization": f"Splunk {token}"})
    urllib.request.urlopen(req, context=ctx).read()
    sent += len(batch)
    batch = []

for r in csv.DictReader(open("inventory_metrics.csv")):
    batch.append(json.dumps({
        "time": int(r["epoch"]), "event": "metric", "source": "inventory_metrics.csv", "host": "warehouse01",
        "fields": {"metric_name:stock.on_hand": int(r["stock_on_hand"]), "product_id": r["product_id"], "warehouse": r["warehouse"]},
    }))
    if len(batch) == 200:
        flush()
flush()
print(f"sent {sent} metric data points")
