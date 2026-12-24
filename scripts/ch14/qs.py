#!/usr/bin/env python3
"""Print a URL's host and path, then each query parameter on its own
line, decoded. Reads the URL from standard input:

    curl -s -o /dev/null -w "%{redirect_url}\n" URL | ./qs.py
"""
import sys
from urllib.parse import parse_qsl, urlsplit

url = urlsplit(sys.stdin.read().strip())
print(url.netloc + url.path)
for name, value in parse_qsl(url.query):
    print(f"  {name} = {value}")
