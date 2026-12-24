#!/usr/bin/env python3
"""aliases.py REF FIRST LAST: a GraphQL request that asks for one
shipment's tracking with every four-digit postcode from FIRST to LAST,
one alias per guess, all in one request. Prints the JSON body.
LAB ONLY: on the test copy, only for the shipment your rules name.
"""
import json
import sys

ref, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
fields = " ".join(
    f'p{n}: track(ref: "{ref}", postcode: "{n}") {{ status delivery }}'
    for n in range(first, last + 1))
print(json.dumps({"query": "{ " + fields + " }"}))
