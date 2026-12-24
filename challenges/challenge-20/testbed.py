#!/usr/bin/env python3
"""testbed.py: call one of the twelve handlers as someone, with made-up
data, inside this one Python process. Nothing is sent anywhere.

  python3 testbed.py                       who's who, and the data
  python3 testbed.py e02 d101 id=J-5002    call e02 as driver d101
  python3 testbed.py e08 d101 '?driver=d102'
  python3 testbed.py e04 d101 id=J-5001 '{"status": "delivered"}'
  python3 testbed.py e10 - '{"items": [...]}'   a public route
  python3 testbed.py e09 TOKEN             check a token
  python3 testbed.py token d101 [none]     make a token as the app would
                                           (or unsigned, with none)

Arguments after the person: NAME=VALUE for the path, ?NAME=VALUE for
the query string, and a JSON object for the body. Each run starts from
the same data. LAB ONLY.
"""
import json
import sys
import time

import handlers

PEOPLE = {
    "d101": {"sub": "d101", "role": "driver", "depot": "Port Halden"},
    "d102": {"sub": "d102", "role": "driver", "depot": "Port Halden"},
    "d205": {"sub": "d205", "role": "driver", "depot": "Gothenburg"},
    "disp7": {"sub": "disp7", "role": "dispatcher",
              "depot": "Port Halden"},
}


class DB:
    def __init__(self):
        self.drivers = {
            "d101": {"id": "d101", "name": "Ola Berg", "depot":
                     "Port Halden", "photo": "d101.jpg", "phone":
                     "+47 400 10 101", "language": "nb", "pin_hash":
                     handlers.hash_pin("482913"), "national_id":
                     "TEST-0101", "pay_rate_eur": 24.10},
            "d102": {"id": "d102", "name": "Kari Lund", "depot":
                     "Port Halden", "photo": "d102.jpg", "phone":
                     "+47 400 10 102", "language": "en", "pin_hash":
                     handlers.hash_pin("771205"), "national_id":
                     "TEST-0102", "pay_rate_eur": 25.40},
            "d205": {"id": "d205", "name": "Nils Ek", "depot":
                     "Gothenburg", "photo": "d205.jpg", "phone":
                     "+46 70 000 02 05", "language": "sv", "pin_hash":
                     handlers.hash_pin("130366"), "national_id":
                     "TEST-0205", "pay_rate_eur": 23.80},
        }
        self.jobs = {
            "J-5001": {"id": "J-5001", "driver": "d101", "depot":
                       "Port Halden", "ref": "CVN-2703-10011", "status":
                       "assigned", "address": "Strandgata 4, Halden",
                       "instructions": "Gate code 1170", "note": "",
                       "photo": "", "pay_eur": 38.0},
            "J-5002": {"id": "J-5002", "driver": "d102", "depot":
                       "Port Halden", "ref": "CVN-2703-10012", "status":
                       "delivered", "address": "Torget 9, Halden",
                       "instructions": "Key safe 2851, rear door",
                       "note": "", "photo": "j5002.jpg",
                       "pay_eur": 41.5},
            "J-6001": {"id": "J-6001", "driver": "d205", "depot":
                       "Gothenburg", "ref": "CVN-2703-10044", "status":
                       "assigned", "address": "Lilla Bommen 2",
                       "instructions": "Call on arrival", "note": "",
                       "photo": "", "pay_eur": 44.0},
        }
        self.shipments = {
            "CVN-2703-10012": {"ref": "CVN-2703-10012", "postcode":
                               "1771", "status": "delivered",
                               "instructions": "Key safe 2851"},
            "CVN-2703-10044": {"ref": "CVN-2703-10044", "postcode":
                               "41104", "status": "in_transit",
                               "instructions": "Call on arrival"},
        }
        self._fails = []

    def failures(self, ref):
        cutoff = time.time() - 15 * 60
        return sum(1 for r, t in self._fails if r == ref and t > cutoff)

    def fail(self, ref):
        self._fails.append((ref, time.time()))


def make_token(claims, alg="HS256"):
    head = handlers.b64(json.dumps({"alg": alg, "typ": "JWT"}).encode())
    body = handlers.b64(json.dumps(claims).encode())
    sig = handlers.sign(f"{head}.{body}") if alg == "HS256" else ""
    return f"{head}.{body}.{sig}"


def call(name, who, *args, db=None):
    """Run handler NAME as WHO ('-' for nobody) with the arguments."""
    db = db or DB()
    path, query, body = {}, {}, {}
    for a in args:
        if a.startswith("{"):
            body = json.loads(a)
        elif a.startswith("?"):
            k, _, v = a[1:].partition("=")
            query[k] = v
        else:
            k, _, v = a.partition("=")
            path[k] = v
    claims = None if who == "-" else PEOPLE[who]
    return getattr(handlers, name)(db, claims, path, query, body)


def main(argv):
    if not argv:
        db = DB()
        print("People (token claims):")
        for p in PEOPLE.values():
            print("  ", json.dumps(p))
        print("Drivers:", ", ".join(db.drivers))
        print("Jobs:")
        for j in db.jobs.values():
            print(f"   {j['id']}  driver {j['driver']}  {j['depot']}  "
                  f"{j['ref']}  {j['status']}")
        print("Shipments on public tracking:", ", ".join(db.shipments))
        return
    if argv[0] == "token":
        claims = PEOPLE[argv[1]]
        print(make_token(claims, argv[2] if len(argv) > 2 else "HS256"))
        return
    if argv[0] == "e09":
        print(json.dumps(handlers.e09(argv[1])))
        return
    status, answer = call(*argv)
    print(status, json.dumps(answer))


if __name__ == "__main__":
    main(sys.argv[1:])
