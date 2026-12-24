import os
import sys

import requests

BASE_URL = "https://api.corvane.example/v1"
KEY = os.environ["PARTNER_API_KEY"]

r = requests.get(f"{BASE_URL}/shipments/{sys.argv[1]}",
                 headers={"X-API-Key": KEY}, timeout=10)
print(r.json())
