"""A filter in front of the controller: Modbus in, Modbus out, and some
function codes are refused. LAB ONLY.

  guard.py deny 5 6 15 16      refuse these, let everything else pass
  guard.py allow 1 2 3 4       let these pass, refuse everything else"""
import os
import socket
import struct
import sys
import threading

from mbus import recv

MODE, CODES = sys.argv[1], {int(x) for x in sys.argv[2:]}
PLC = os.environ.get("PLC", "10.20.61.40")


def talk(s):
    plc = None
    try:
        while True:
            h = recv(s, 7)
            n, proto, size, unit = struct.unpack(">HHHB", h)
            if proto or not 2 <= size <= 254:
                break
            pdu = recv(s, size - 1)
            if (pdu[0] in CODES) == (MODE == "deny"):
                r = bytes([pdu[0] | 0x80, 1])
                s.sendall(struct.pack(">HHHB", n, 0, 3, unit) + r)
                continue
            plc = plc or socket.create_connection((PLC, 502), 3)
            plc.sendall(h + pdu)
            h = recv(plc, 7)
            s.sendall(h + recv(plc, struct.unpack(">HHHB", h)[2] - 1))
    except (OSError, ConnectionError):
        pass
    s.close()
    if plc:
        plc.close()


x = socket.create_server(("", 502), backlog=20)
while True:
    c, _ = x.accept()
    threading.Thread(target=talk, args=(c,), daemon=True).start()
