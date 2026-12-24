"""A simulated belt with its controller. LAB ONLY.

Coils:            0 belt on
Discrete inputs:  0 emergency stop pressed   1 motor protection tripped
Input registers:  0 real speed (cm/s)  1 motor temperature (0.1 C)
                  2 current (0.1 A)    3 parcels   4 fault number
Holding regs:     0 wanted speed (cm/s)  1 highest speed (cm/s)
                  2 lane  3 seconds to reach the speed

The behavior is modelled, not measured on a real product. One weakness
is built in, because real old controllers have it: if something that
isn't Modbus arrives on port 502, the communication part restarts and
the belt goes to its safe state: it stops (fault 7). A person has to
press the green button."""
import json
import threading
import time

from mbus import Device


class Belt(Device):
    def __init__(self):
        super().__init__()
        self.v, self.temp, self.parcels = 0.0, 24.0, 0.0
        self.green()
        self.v = 90.0
        self.temp = 41.0

    def green(self):
        self.coils[0], self.inputs[1], self.inregs[4] = 1, 0, 0
        self.regs[0:4] = [90, 100, 3, 4]

    def on_junk(self):
        with self.lock:
            self.coils[0], self.inregs[4] = 0, 7

    def step(self, dt):
        with self.lock:
            want = min(self.regs[0], self.regs[1]) if self.coils[0] else 0
            top = 100 / max(self.regs[3], 1) * dt
            self.v += max(-top * 2, min(top, want - self.v))
            goal = 24 + self.v * 0.19 + max(0, self.v - 100) * 0.6
            self.temp += (goal - self.temp) * 0.05 * dt
            if self.temp > 90:
                self.coils[0], self.inputs[1], self.inregs[4] = 0, 1, 3
            self.parcels += self.v / 100 * 0.4 * dt
            self.inregs[0:4] = [round(self.v), round(self.temp * 10),
                                round(12 + self.v * 0.2),
                                int(self.parcels) % 65536]
            json.dump(dict(v=self.v, temp=self.temp, fault=self.inregs[4],
                           lane=self.regs[2], limit=self.regs[1]),
                      open("/tmp/belt.json", "w"))


def main():
    b = Belt()

    def world():
        while True:
            b.step(0.2)
            try:
                import os
                os.remove("/tmp/green")
                b.green()
            except FileNotFoundError:
                pass
            time.sleep(0.2)
    threading.Thread(target=world, daemon=True).start()
    b.serve()


if __name__ == "__main__":
    main()
