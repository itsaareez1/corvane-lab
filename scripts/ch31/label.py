#!/usr/bin/env python3
"""Make and show scans, as the gate's camera hands them to tagread.

  label.py show SCAN...                    print the fields of each scan
  label.py make SCAN ref=.. lane=.. dest=..  box=1/2    write a scan
           dest=@FILE takes the bytes from a file; count=N lies about
           the number of fields
"""
import sys

NAMES = {1: "ref", 2: "lane", 3: "dest", 4: "box"}


def crc16(data):
    c = 0xffff
    for b in data:
        c ^= b << 8
        for _ in range(8):
            c = (c << 1 ^ 0x1021 if c & 0x8000 else c << 1) & 0xffff
    return c


def scan(fields, count=None):
    """fields: a list of (type, bytes)."""
    body = b"TG" + bytes([len(fields) if count is None else count])
    for kind, data in fields:
        body += bytes([kind, len(data)]) + data
    return body + crc16(body).to_bytes(2, "big")


def make(path, args):
    fields, count = [], None
    for a in args:
        k, v = a.split("=", 1)
        if k == "count":
            count = int(v)
        elif k == "lane":
            fields.append((2, bytes([int(v)])))
        elif k == "box":
            fields.append((4, bytes(int(x) for x in v.split("/"))))
        else:
            v = open(v[1:], "rb").read() if v[:1] == "@" else v.encode()
            fields.append(({"ref": 1, "dest": 3}[k], v))
    open(path, "wb").write(scan(fields, count))


def show(path):
    d = open(path, "rb").read()
    ok = crc16(d[:-2]).to_bytes(2, "big") == d[-2:]
    print(f"{path}: {len(d)} bytes, {d[2]} fields, checksum "
          + ("ok" if ok else "WRONG"))
    p = 3
    for _ in range(d[2]):
        if p + 2 > len(d) - 2:
            print("  (the scan ends here)")
            break
        kind, n = d[p], d[p + 1]
        data = d[p + 2:p + 2 + n]
        val = {2: lambda: data[0], 4: lambda: f"{data[0]}/{data[1]}"}.get(
            kind, lambda: data.decode("ascii", "backslashreplace"))()
        print(f"  {NAMES.get(kind, kind):5}{n:4}  {val}")
        p += 2 + n


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "show":
        for x in sys.argv[2:]:
            show(x)
    elif len(sys.argv) > 3 and sys.argv[1] == "make":
        make(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
