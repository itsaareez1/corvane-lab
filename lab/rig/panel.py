"""An operator's panel: reads the belt once a second. With SPEED set, it
also writes that speed (every EVERY seconds). LAB ONLY."""
import os
import time

from mbus import Client

c = Client(os.environ.get("PLC", "10.20.61.40"))
speed, every = os.environ.get("SPEED"), float(os.environ.get("EVERY", "30"))
wait = float(os.environ.get("FIRST", "5"))
due = time.time() + wait
quiet = os.environ.get("QUIET")
while True:
    try:
        if not quiet:
            c.read(1, 0, 1)
            c.read(4, 0, 5)
        if speed and time.time() > due:
            c.write(0, int(speed))
            due = time.time() + every
            if quiet:
                c.s.close()
                c.s = None
    except (OSError, ValueError):
        pass
    time.sleep(float(os.environ.get("POLL", "1")))
