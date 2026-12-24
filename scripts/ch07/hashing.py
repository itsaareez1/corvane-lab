"""hashing.py: fast hashes vs password hashes.
Same password, four ways. Watch the time and the salt.
"""
import hashlib
import time

import bcrypt
from argon2 import PasswordHasher

pw = b"Summer2026!"


def timed(label, fn, n):
    start = time.perf_counter()
    for _ in range(n):
        result = fn()
    each = (time.perf_counter() - start) / n
    print(f"{label:<14} {each * 1000:10.4f} ms each   {result}")


timed("MD5", lambda: hashlib.md5(pw).hexdigest(), 100000)
timed("SHA-256", lambda: hashlib.sha256(pw).hexdigest(), 100000)
timed("bcrypt (12)", lambda: bcrypt.hashpw(pw, bcrypt.gensalt(12))
      .decode(), 5)
ph = PasswordHasher()               # library defaults: Argon2id
timed("Argon2id", lambda: ph.hash(pw), 5)

print()
print("Same password, hashed twice with bcrypt:")
for _ in range(2):
    print("  ", bcrypt.hashpw(pw, bcrypt.gensalt(12)).decode())
stored = bcrypt.hashpw(pw, bcrypt.gensalt(12))
print("checkpw(right):", bcrypt.checkpw(pw, stored))
print("checkpw(wrong):", bcrypt.checkpw(b"Summer2025!", stored))
