"""products.py: search Juice Shop's REST API and save the result."""
import csv
import json
import sys

import requests

BASE = "http://10.10.20.31:3000"

r = requests.get(f"{BASE}/rest/products/search",
                 params={"q": sys.argv[1]}, timeout=10)
r.raise_for_status()               # stop on 4xx or 5xx
products = r.json()["data"]        # the API wraps results in "data"

print(f"{r.status_code} {r.reason}, {len(products)} product(s)")
for p in products:
    print(f"{p['id']:>3}  {p['price']:>6.2f}  {p['name']}")

with open("products.json", "w", encoding="utf-8") as f:
    json.dump(products, f, indent=2)
with open("products.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "name", "price"],
                       extrasaction="ignore")
    w.writeheader()
    w.writerows(products)
