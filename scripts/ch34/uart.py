#!/usr/bin/env python3
"""Read a serial line (8 data bits, no parity, 1 stop bit) from a list
of changes:  TIME_IN_MICROSECONDS,LEVEL

  uart.py FILE BAUD"""
import sys

edges = [tuple(map(float, x.split(","))) for x in open(sys.argv[1])
         if x[0].isdigit()]
bit = 1e6 / int(sys.argv[2])                 # length of a bit


def level(t, i):
    while i + 1 < len(edges) and edges[i + 1][0] <= t:
        i += 1
    return int(edges[i][1]), i


out, i, t = bytearray(), 0, 0.0
while i < len(edges):
    if edges[i][1] == 1 or edges[i][0] < t:  # wait for a falling edge
        i += 1
        continue
    start, byte = edges[i][0], 0
    for n in range(8):                       # the middle of each bit
        v, i = level(start + (1.5 + n) * bit, i)
        byte |= v << n
    out.append(byte)
    t, i = start + 9.5 * bit, i + 1
text = bytes(c if c in b"\n" or 32 <= c < 127 else 46
             for c in out if c != 13)
print(text.decode())
