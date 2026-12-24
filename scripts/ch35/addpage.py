#!/usr/bin/env python3
"""Write a page into Cora's vector database, without asking anybody.
  addpage.py "TITLE" "TEXT"
  addpage.py --remove      take it out again"""
import json
import sys
import urllib.request

DB = "http://vector01:6333/collections/pages/points"
EMBED = "http://embed01:8000/v1/embeddings"
ID = 666


def post(url, data, method="POST"):
    r = urllib.request.Request(url, json.dumps(data).encode(),
                               {"Content-Type": "application/json"},
                               method=method)
    return json.load(urllib.request.urlopen(r, timeout=30))


if sys.argv[1] == "--remove":
    print(post(DB + "/delete?wait=true", {"points": [ID]})["status"])
else:
    title, text = sys.argv[1:3]
    v = post(EMBED, {"input": title + "\n" + text})
    print(post(DB + "?wait=true", {"points": [{
        "id": ID, "vector": v["data"][0]["embedding"], "payload": {
            "title": title, "text": text, "audience": "public",
            "changed": "2027-05-26"}}]}, "PUT")["status"])
