"""Modbus/TCP in a few lines, for the lab. LAB ONLY."""
import socket
import struct
import threading


def recv(s, n):
    data = b""
    while len(data) < n:
        x = s.recv(n - len(data))
        if not x:
            raise ConnectionError("closed")
        data += x
    return data


class Client:
    def __init__(self, host, port=502, unit=1):
        self.a, self.unit, self.n, self.s = (host, port), unit, 0, None

    def ask(self, pdu):
        """Send one request, return the answer (function code first)."""
        try:
            if not self.s:
                self.s = socket.create_connection(self.a, 3)
            self.n = self.n % 65535 + 1
            self.s.sendall(struct.pack(">HHHB", self.n, 0, len(pdu) + 1,
                                       self.unit) + pdu)
            _, _, size, _ = struct.unpack(">HHHB", recv(self.s, 7))
            return recv(self.s, size - 1)
        except OSError:
            if self.s:
                self.s.close()
            self.s = None
            raise

    def read(self, code, first, count):
        r = self.ask(struct.pack(">BHH", code, first, count))
        if r[0] & 0x80:
            raise ValueError(f"exception {r[1]}")
        if code in (1, 2):
            return [r[2 + i // 8] >> i % 8 & 1 for i in range(count)]
        return list(struct.unpack(f">{count}H", r[2:]))

    def write(self, reg, value):
        r = self.ask(struct.pack(">BHH", 6, reg, value))
        if r[0] & 0x80:
            raise ValueError(f"exception {r[1]}")

    def coil(self, n, on):
        self.ask(struct.pack(">BHH", 5, n, 0xFF00 if on else 0))


class Device:
    """Four tables and the common functions. on_junk() is called when
    something arrives that isn't Modbus."""
    ident = ["Brannstad", "BC-3", "4.1"]

    def __init__(self):
        self.coils, self.inputs = [0] * 16, [0] * 16
        self.inregs, self.regs = [0] * 32, [0] * 128
        self.lock = threading.RLock()

    def on_junk(self):
        pass

    def on_write(self):
        pass

    def answer(self, p):
        code = p[0]
        bad = lambda n: bytes([code | 0x80, n])
        try:
            with self.lock:
                if code in (1, 2):
                    a, n = struct.unpack(">HH", p[1:5])
                    t = (self.coils if code == 1 else self.inputs)
                    if not 1 <= n <= 2000 or a + n > len(t):
                        return bad(2)
                    out = bytearray((n + 7) // 8)
                    for i, b in enumerate(t[a:a + n]):
                        out[i // 8] |= b << i % 8
                    return bytes([code, len(out)]) + out
                if code in (3, 4):
                    a, n = struct.unpack(">HH", p[1:5])
                    t = self.regs if code == 3 else self.inregs
                    if not 1 <= n <= 125 or a + n > len(t):
                        return bad(2)
                    return bytes([code, n * 2]) + struct.pack(
                        f">{n}H", *t[a:a + n])
                if code == 5:
                    a, v = struct.unpack(">HH", p[1:5])
                    if a >= len(self.coils):
                        return bad(2)
                    self.coils[a] = int(v == 0xFF00)
                    self.on_write()
                    return p[:5]
                if code == 6:
                    a, v = struct.unpack(">HH", p[1:5])
                    if a >= len(self.regs):
                        return bad(2)
                    self.regs[a] = v
                    self.on_write()
                    return p[:5]
                if code == 16:
                    a, n, _ = struct.unpack(">HHB", p[1:6])
                    if a + n > len(self.regs):
                        return bad(2)
                    self.regs[a:a + n] = struct.unpack(f">{n}H", p[6:])
                    self.on_write()
                    return p[:5]
                if code == 22:
                    a, m_and, m_or = struct.unpack(">HHH", p[1:7])
                    if a >= len(self.regs):
                        return bad(2)
                    self.regs[a] = (self.regs[a] & m_and |
                                    m_or & ~m_and & 0xFFFF)
                    self.on_write()
                    return p[:7]
                if code == 23:
                    ra, rn, wa, wn, _ = struct.unpack(">HHHHB", p[1:10])
                    if wa + wn > len(self.regs) or \
                            ra + rn > len(self.regs):
                        return bad(2)
                    self.regs[wa:wa + wn] = struct.unpack(
                        f">{wn}H", p[10:])
                    self.on_write()
                    return bytes([23, rn * 2]) + struct.pack(
                        f">{rn}H", *self.regs[ra:ra + rn])
                if code == 43 and p[1] == 14:
                    out = bytes([43, 14, p[2], 1, 0, 0, len(self.ident)])
                    for i, t in enumerate(self.ident):
                        out += bytes([i, len(t)]) + t.encode()
                    return out
                return bad(1)
        except struct.error:
            return bad(3)

    def serve(self, port=502):
        def talk(s):
            try:
                while True:
                    h = recv(s, 7)
                    n, proto, size, unit = struct.unpack(">HHHB", h)
                    if proto or not 2 <= size <= 254:
                        self.on_junk()
                        break
                    r = self.answer(recv(s, size - 1))
                    s.sendall(struct.pack(">HHHB", n, 0, len(r) + 1,
                                          unit) + r)
            except (OSError, ConnectionError):
                pass
            s.close()
        x = socket.create_server(("", port), backlog=20)
        while True:
            s, _ = x.accept()
            s.settimeout(300)
            threading.Thread(target=talk, args=(s,), daemon=True).start()
