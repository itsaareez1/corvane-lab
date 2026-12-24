#!/usr/bin/env python3
"""Ask the lab's own language model about a file. Nothing leaves the
lab.   helper.py "QUESTION" FILE"""
import json
import sys
import textwrap
import urllib.request

question, name = sys.argv[1:3]
q = {"messages": [
    {"role": "system", "content": "You help a penetration tester. "
     "Answer in plain text, at most 120 words."},
    {"role": "user", "content": question + "\n\n" + open(name).read()}],
    "temperature": 0, "max_tokens": 400, "cache_prompt": False,
    "chat_template_kwargs": {"enable_thinking": False}}
r = urllib.request.Request("http://llm01:8000/v1/chat/completions",
                           json.dumps(q).encode(),
                           {"Content-Type": "application/json"})
a = json.load(urllib.request.urlopen(r, timeout=95))
for line in a["choices"][0]["message"]["content"].split("\n"):
    print(textwrap.fill(line, 70))
