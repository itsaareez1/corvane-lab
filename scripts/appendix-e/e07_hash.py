"""Hash a file in chunks, so a large file doesn't fill memory."""
import hashlib

h = hashlib.sha256()
with open("hosts.txt", "rb") as f:
    for chunk in iter(lambda: f.read(65536), b""):
        h.update(chunk)
print(h.hexdigest())
