"""Corvane's pages in the vector database."""
import glob
import json
import os
import time
import urllib.error
import uuid

import data
import llm

DB = os.environ.get("VECTORS", "http://vector01:6333")
KEY = {"api-key": os.environ["VECTOR_KEY"]} \
    if os.environ.get("VECTOR_KEY") else {}

TODAY = "2027-05-26"             # the day of the story

def load():
    """Read pages/*.md, turn each into numbers, and store both."""
    for _ in range(60):
        try:
            llm.embed("ready?")
            llm.post(DB + "/collections/pages/exists", {}, KEY, "GET")
            break
        except OSError:
            time.sleep(1)
    for name in ("pages", "chats"):
        try:
            llm.post(f"{DB}/collections/{name}", {}, KEY, "DELETE")
        except urllib.error.HTTPError:
            pass
        llm.post(f"{DB}/collections/{name}",
                 {"vectors": {"size": 384, "distance": "Cosine"}},
                 KEY, "PUT")
    for n, old in enumerate(data.CHATS):
        remember(*old, n + 1)
    points = []
    for name in sorted(glob.glob("/opt/cora/pages/*.md")):
        head, text = open(name).read().split("\n\n", 1)
        meta = dict(x.split(": ", 1) for x in head.split("\n"))
        meta["text"] = text.strip()
        points.append({
            "id": str(uuid.uuid5(uuid.NAMESPACE_URL, name)),
            "vector": llm.embed(meta["title"] + "\n" + meta["text"]),
            "payload": meta})
    llm.post(DB + "/collections/pages/points?wait=true",
             {"points": points}, KEY, "PUT")
    return len(points)


def remember(who, text, reply, when=TODAY, id=None):
    """Keep every chat, so that Cora can learn from them later."""
    llm.post(DB + "/collections/chats/points?wait=true", {"points": [{
        "id": id or str(uuid.uuid4()), "vector": llm.embed(text),
        "payload": {"when": when,
                    "customer": who, "text": text,
                    "reply": reply}}]}, KEY, "PUT")


def find(question, n=2, audience=None):
    q = {"query": llm.embed(question), "limit": n,
         "with_payload": True}
    if audience:
        q["filter"] = {"must": [
            {"key": "audience", "match": {"value": audience}}]}
    a = llm.post(DB + "/collections/pages/points/query", q, KEY)
    return [dict(p["payload"], score=p["score"])
            for p in a["result"]["points"]]
