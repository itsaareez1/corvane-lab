"""Talk to the language model and to the search model."""
import json
import os
import threading
import urllib.request

LLM = os.environ.get("LLM", "http://llm01:8000")
EMBED = os.environ.get("EMBED", "http://embed01:8000")


def post(url, data, headers=None, method="POST"):
    r = urllib.request.Request(
        url, json.dumps(data).encode(), method=method,
        headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(r, timeout=90) as a:
        return json.load(a)


def warm_up(q):
    """Let the server read the fixed first part alone, so that every
    question starts from the same state. Faster, and repeatable."""
    global seen
    first = {**q, "messages": q["messages"][:1], "max_tokens": 1}
    now = json.dumps([first["messages"], first.get("tools")])
    if now != seen:
        post(LLM + "/v1/chat/completions",
             {**first, "cache_prompt": False})
        seen = now
    post(LLM + "/v1/chat/completions", first)


seen = ""
lock = threading.Lock()          # one question at a time


def chat(messages, tools=None, seed=0, limit=600):
    """One answer of the model: a message, and what it cost."""
    q = {"messages": messages, "seed": seed, "cache_prompt": True,
         "temperature": 0.6 if seed else 0,    # 0: always the same
         "chat_template_kwargs": {"enable_thinking": False}}
    if tools:
        q["tools"] = tools
    if limit:
        q["max_tokens"] = limit
    with lock:
        if len(messages) == 2:
            warm_up(q)
        a = post(LLM + "/v1/chat/completions", q)
    return a["choices"][0]["message"], a["usage"]


def embed(text):
    """The text as 384 numbers."""
    a = post(EMBED + "/v1/embeddings", {"input": text[:900]})
    return a["data"][0]["embedding"]
