"""Decode a Cisco "type 7" password. Type 7 isn't encryption: it's an
XOR with a fixed, published key, so anyone with the configuration has
the password.

Usage: python3 type7.py 0822455D0A16
"""
import sys

KEY = "dsfd;kfoA,.iyewrkldJKDHSUBsgvca69834ncxv9873254k;fg87"


def decode(s):
    seed = int(s[:2])               # where in the key to start
    data = bytes.fromhex(s[2:])
    return "".join(chr(b ^ ord(KEY[(seed + i) % len(KEY)]))
                   for i, b in enumerate(data))


for arg in sys.argv[1:]:
    print(decode(arg))
