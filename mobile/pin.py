#!/usr/bin/env python3
"""Which four digits have this SHA-256?   pin.py HASH"""
import hashlib
import sys
import time
t = time.time()
for i in range(10000):
    if hashlib.sha256(f"{i:04}".encode()).hexdigest() == sys.argv[1]:
        print(f"PIN found in {'less than a second' if time.time() - t < 1 else 'a while'}:", f"{i:04}")
