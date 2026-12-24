#!/usr/bin/env python3
"""totp.py: print the current TOTP code for a Base32 secret, as an
authenticator app would (RFC 6238: SHA-1, 6 digits, 30 seconds).
    ./totp.py SECRET            the code now
    ./totp.py SECRET -30        the code 30 seconds ago
LAB ONLY: never put a real account's secret in a file or a command.
"""
import base64
import hashlib
import hmac
import struct
import sys
import time

secret = sys.argv[1].upper()
offset = int(sys.argv[2]) if len(sys.argv) > 2 else 0
key = base64.b32decode(secret + "=" * (-len(secret) % 8))
step = int((time.time() + offset) // 30)       # which 30-second slot
mac = hmac.new(key, struct.pack(">Q", step), hashlib.sha1).digest()
i = mac[-1] & 0x0F                             # dynamic truncation
code = struct.unpack(">I", mac[i:i + 4])[0] & 0x7FFFFFFF
print(f"{code % 1000000:06d}")
