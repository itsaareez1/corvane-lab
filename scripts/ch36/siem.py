#!/usr/bin/env python3
"""Read the SIEM.   siem.py alerts | siem.py log [REGEX] | siem.py wms
Times count from the start of the newest operation, if there is one."""
import json
import re
import sys
import time
import urllib.request


def rows(what):
    text = urllib.request.urlopen("http://siem01:8000/" + what).read()
    return [json.loads(x) for x in text.decode().split("\n") if x]


def zero():
    try:
        r = urllib.request.Request("http://localhost:8888/api/v2/operations",
                                   headers={"KEY": "exercise-red-36"})
        ops = json.load(urllib.request.urlopen(r))
        return max(time.mktime(time.strptime(
            o["start"], "%Y-%m-%dT%H:%M:%SZ")) - time.timezone for o in ops)
    except (OSError, ValueError):
        return None


def stamp(t, t0):
    if t0 is None:
        return time.strftime("%H:%M:%S", time.localtime(t))
    d = int(t - t0)
    return f"{'-' if d < 0 else '+'}{abs(d) // 60:02}:{abs(d) % 60:02}"


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "alerts"
    t0 = zero()
    if what == "wms":
        print(urllib.request.urlopen("http://wms01:8080").read().decode(),
              end="")
    elif what == "alerts":
        got = rows("alerts")
        if t0 is None and got:       # no operation: count from the
            t0 = rows("log")[0]["t"]     # first line of the day
        for a in got:
            print(f"{stamp(a['t'], t0)} {a['level']:<9}{a['rule']} "
                  f"{a['host']:<7} {a['name']}")
        print(len(got), "alert" if len(got) == 1 else "alerts")
    else:
        if t0 is None and rows("log"):
            t0 = rows("log")[0]["t"]
        for e in rows("log"):
            line = f"{e['host']} {e['app']}: {e['text']}"
            if re.search(sys.argv[2] if len(sys.argv) > 2 else ".", line):
                print(stamp(e["t"], t0), line)
