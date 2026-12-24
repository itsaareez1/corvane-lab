"""A handheld scanner: sends each parcel to the warehouse system."""
import itertools
import time
import urllib.request

for n in itertools.count(58213):
    body = f"login=wh-scan&pin=4471&bay=B12&parcel=CV{n:08d}".encode()
    try:
        urllib.request.urlopen("http://10.20.40.1:8080/scan", body,
                               timeout=2).read()
    except OSError:
        pass
    time.sleep(3)
