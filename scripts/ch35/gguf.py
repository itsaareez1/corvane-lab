#!/usr/bin/env python3
"""Read the label of a GGUF model file, without loading the model."""
import struct
import sys

KIND = {0: "B", 1: "b", 2: "H", 3: "h", 4: "I", 5: "i", 6: "f",
        7: "?", 10: "Q", 11: "q", 12: "d"}
f = open(sys.argv[1], "rb")


def num(c):
    c = "<" + c
    return struct.unpack(c, f.read(struct.calcsize(c)))[0]


def value(t):
    if t == 8:
        return f.read(num("Q")).decode("utf-8", "replace")
    if t == 9:
        t, n = num("I"), num("Q")
        return [value(t) for _ in range(n)]
    return num(KIND[t])


print("magic", f.read(4), "version", num("I"))
tensors, keys = num("Q"), num("Q")
print("tensors", tensors, "keys", keys)
for _ in range(keys):
    k = value(8)
    v = value(num("I"))
    if isinstance(v, list):
        v = f"list of {len(v)}"
    elif isinstance(v, str) and len(v) > 40:
        v = f"text, {len(v)} characters"
    if k.startswith(("general.", "tokenizer.chat")):
        print(f"{k:34}{v}")
