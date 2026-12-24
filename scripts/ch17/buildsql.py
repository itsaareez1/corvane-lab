#!/usr/bin/env python3
"""buildsql.py TEXT: shows the SQL a search for TEXT becomes, built two
ways. Nothing is sent anywhere: it only prints."""
import sys

text = sys.argv[1]
print("Built by joining strings:")
print("  SELECT ref FROM shipments WHERE customer_id = 90002"
      " AND destination = '" + text + "'")
print("Built with a placeholder (the text travels separately):")
print("  SELECT ref FROM shipments WHERE customer_id = 90002"
      " AND destination = %s")
print("  parameter 1:", repr(text))
