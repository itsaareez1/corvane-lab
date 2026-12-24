"""What the box BeltLink 200 does: reads the belt over Modbus, publishes
it over MQTT, and passes on wanted speeds. LAB ONLY."""
import os
import subprocess
import threading
import time

from mbus import Client

PLC = os.environ.get("PLC", "10.20.61.40")
T = "brannstad/BL2-20417/belt"
AUTH = []
if os.path.exists("/tmp/hardened"):
    AUTH = ["-u", "beltlinkd", "-P", open("/tmp/hardened").read().strip()]
c, lock = Client(PLC), threading.Lock()


def pub(topic, text):
    subprocess.run(["mosquitto_pub", *AUTH, "-r", "-t", topic, "-m",
                    str(text)], stderr=subprocess.DEVNULL)


def orders():
    while True:
        p = subprocess.Popen(["mosquitto_sub", *AUTH, "-t",
                              T + "/set/speed"], stdout=subprocess.PIPE,
                             text=True)
        for line in p.stdout:
            try:
                with lock:
                    c.write(0, int(line))
            except (OSError, ValueError):
                pass
        time.sleep(1)


threading.Thread(target=orders, daemon=True).start()
pub("brannstad/BL2-20417/info", "BeltLink 200, firmware 2.3.1")
while True:
    try:
        with lock:
            v, temp, amp, parcels, fault = c.read(4, 0, 5)
        pub(T + "/speed", v)
        pub(T + "/temp", temp / 10)
        pub(T + "/parcels", parcels)
        pub(T + "/fault", fault)
    except (OSError, ValueError):
        pub(T + "/fault", "no answer")
    time.sleep(2)
