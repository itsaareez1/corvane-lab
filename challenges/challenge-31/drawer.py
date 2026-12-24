#!/usr/bin/env python3
"""Open the drawer.   ./drawer.py GROUPS

GROUPS has twelve letters, one for each file from c01 to c12. Files with
the same cause get the same letter. c01 is always A, and each new cause
takes the next letter: AABA means that the first, second and fourth file
share a cause."""
import hashlib
import sys

BOX = bytes.fromhex("e6c330c2b6fbccb477882114c47fa9b5ec80216c071febdc3e846f91baa73333")
SEAL = "42f93f27800caaeb60061c500278992a6c568f419fe1eba7b4cbaaa16d584820"

if len(sys.argv) != 2 or len(sys.argv[1]) != 12:
    sys.exit(__doc__)
groups = sys.argv[1].upper()
if hashlib.sha256(b"seal:" + groups.encode()).hexdigest() != SEAL:
    sys.exit("The drawer stays shut.")
key = hashlib.sha256(b"drawer:" + groups.encode()).digest()
print(bytes(a ^ b for a, b in zip(BOX, key)).decode().strip())
