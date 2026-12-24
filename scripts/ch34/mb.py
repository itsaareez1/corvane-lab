#!/usr/bin/env python3
"""A small Modbus/TCP client. It asks one thing at a time.

  mb.py HOST coils FIRST COUNT       function 1
  mb.py HOST inputs FIRST COUNT      function 2
  mb.py HOST holding FIRST COUNT     function 3
  mb.py HOST values FIRST COUNT      function 4
  mb.py HOST set REGISTER VALUE      function 6: this one WRITES
  mb.py HOST raw HEXBYTES            any function; you know what you do"""
import socket
import struct
import sys

host, what = sys.argv[1:3]
if what == "raw":
    pdu = bytes.fromhex("".join(sys.argv[3:]))
else:
    code = dict(coils=1, inputs=2, holding=3, values=4, set=6)[what]
    a, b = int(sys.argv[3]), int(sys.argv[4])
    pdu = struct.pack(">BHH", code, a, b)
s = socket.create_connection((host, 502), 3)
s.sendall(struct.pack(">HHHB", 1, 0, len(pdu) + 1, 1) + pdu)
r = s.recv(300)[7:]
s.close()
if r[0] & 0x80:
    names = {1: "illegal function", 2: "illegal data address",
             3: "illegal data value", 4: "device failure"}
    print(f"refused: {names.get(r[1], r[1])}")
elif what == "raw":
    print(r.hex(" "))
elif what == "set":
    print(f"register {a} is now {b}")
elif code < 3:
    print(*[r[2 + i // 8] >> i % 8 & 1 for i in range(b)])
else:
    for i, v in enumerate(struct.unpack(f">{b}H", r[2:])):
        print(f"{a + i:4}  {v:6}  0x{v:04x}")
