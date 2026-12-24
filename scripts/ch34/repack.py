#!/usr/bin/env python3
"""Put a changed file system back into a BeltLink image.

  repack.py OLD.bin FOLDER NEW.bin            and correct the MD5 sum
  repack.py OLD.bin FOLDER NEW.bin --unsigned    and cut the signature

FOLDER is an unpacked file system (squashfs-root)."""
import hashlib
import subprocess
import sys

old, folder, new = sys.argv[1:4]
data = open(old, "rb").read()
start = data.index(b"hsqs")                  # the file system begins here
subprocess.run(["mksquashfs", folder, "/tmp/new.sqfs", "-comp", "xz",
                "-all-root", "-noappend", "-quiet", "-no-progress"],
               check=True)
data = bytearray(data[:start] + open("/tmp/new.sqfs", "rb").read())
if "--unsigned" not in sys.argv:
    # the MD5 sum of everything after the header, at position 32
    data[32:64] = hashlib.md5(data[256:]).hexdigest().encode()
open(new, "wb").write(data)
print(f"{new}: {len(data)} bytes")
