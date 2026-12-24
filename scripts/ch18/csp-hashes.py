#!/usr/bin/env python3
"""csp-hashes.py: read an HTML page on standard input and print the
CSP hash of each inline <script> and <style> block: the value a policy
needs to allow exactly that block.
  curl -s https://portal.corvane.example/track | ./csp-hashes.py"""
import base64
import hashlib
import re
import sys

page = sys.stdin.read()
for tag in ("script", "style"):
    for block in re.findall(rf"<{tag}>(.*?)</{tag}>", page, re.S):
        digest = hashlib.sha256(block.encode()).digest()
        print(f"{tag:6} {len(block):5} bytes  'sha256-"
              f"{base64.b64encode(digest).decode()}'")
