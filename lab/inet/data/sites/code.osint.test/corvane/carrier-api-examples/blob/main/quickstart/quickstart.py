import os

import requests

BASE_URL = os.environ.get("PARTNER_BASE_URL",
                          "https://api.corvane.example/v1")
CARRIER = os.environ["CARRIER_ID"]
r = requests.get(f"{BASE_URL}/carriers/{CARRIER}",
                 headers={"X-API-Key": os.environ["PARTNER_API_KEY"]},
                 timeout=10)
print(r.status_code, r.json())
