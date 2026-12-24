#!/usr/bin/env python3
"""testbed.py: call one of the twelve returns functions as someone,
with made-up data, inside this one Python process. Nothing is sent
anywhere.

  python3 testbed.py                        who's who, and the data
  python3 testbed.py r01 ben '{"order": 5101, "sku": "BOX-M", "qty": 1}'
  python3 testbed.py r08 ben '{"return": "R-0002"}' photo.jpg
  python3 testbed.py -x 5 r03 bea '{"code": "GC-7731"}'
                                            five calls at once
  python3 testbed.py r05 ben '{"code": "SPRING10"}' '{"code": "VIP15"}'
                                            two calls, one after the other
  python3 testbed.py r11 - '{"ip": "10.0.0.9", "code": "GC-0000"}'
                                            a public call ('-': nobody)

Each run starts from the same data, and prints each call's status and
answer, then what changed in balances, wallets and card refunds. A
file name after the JSON is read and sent as "data". LAB ONLY.
"""
import collections
import json
import sys
import threading
import time
from decimal import Decimal

import returns

D = Decimal
USERS = {
    "ben": {"id": "ben", "company": "B", "role": "user"},
    "bea": {"id": "bea", "company": "B", "role": "admin"},
    "bo": {"id": "bo", "company": "B", "role": "user"},
    "alice": {"id": "alice", "company": "A", "role": "admin"},
}


class DB:
    def __init__(self):
        self.today = 100                    # days, for simple dates
        self.lock = threading.Lock()
        self.users = USERS
        self.products = {
            "BOX-M": {"price_eur": D("18.00"), "bulk_eur": D("15.50")},
            "LBL-100": {"price_eur": D("450.00"), "bulk_eur":
                        D("430.00")},
            "TAPE-6": {"price_eur": D("9.90"), "bulk_eur": D("8.40")},
        }
        self.orders = {
            5101: {"id": 5101, "company": "B", "status": "delivered",
                   "delivered": 92, "paid_eur": D("443.00"),
                   "lines": {"LBL-100": {"qty": 1, "paid_eur":
                                         D("410.00")},
                             "BOX-M": {"qty": 2, "paid_eur":
                                       D("16.50")}}},
            5102: {"id": 5102, "company": "B", "status": "paid",
                   "delivered": None, "paid_eur": D("820.00"),
                   "lines": {"LBL-100": {"qty": 2, "paid_eur":
                                         D("410.00")}}},
            5103: {"id": 5103, "company": "B", "status": "delivered",
                   "delivered": 40, "paid_eur": D("99.00"),
                   "lines": {"TAPE-6": {"qty": 10, "paid_eur":
                                        D("9.90")}}},
            5201: {"id": 5201, "company": "A", "status": "delivered",
                   "delivered": 95, "paid_eur": D("3555.00"),
                   "lines": {"LBL-100": {"qty": 9, "paid_eur":
                                         D("395.00")}}},
        }
        self.returns = {
            "R-0001": {"id": "R-0001", "order": 5101, "company": "B",
                       "sku": "BOX-M", "qty": 1, "status": "requested",
                       "refunded": False},
            "R-0002": {"id": "R-0002", "order": 5101, "company": "B",
                       "sku": "LBL-100", "qty": 1, "status": "approved",
                       "refunded": False},
            "R-0003": {"id": "R-0003", "order": 5201, "company": "A",
                       "sku": "LBL-100", "qty": 2, "status": "approved",
                       "refunded": False},
        }
        self.gift_cards = {
            "GC-7731": {"value_eur": D("25.00"), "status": "active"},
            "GC-7732": {"value_eur": D("100.00"), "status": "used"},
        }
        self.discounts = {"SPRING10": 10, "VIP15": 15, "WELCOME5": 5}
        self.carts = collections.defaultdict(
            lambda: {"lines": [{"sku": "BOX-M", "qty": 10, "price_eur":
                                D("16.50")}], "codes": []})
        self.credit = collections.defaultdict(Decimal)
        self.wallet = collections.defaultdict(Decimal,
                                              {"ben": D("20.00"),
                                               "bo": D("300.00")})
        self.card_refunds = []
        self.photos = {}
        self.wrong_codes = collections.defaultdict(int)

    def slow(self):
        time.sleep(0.2)


def call(name, who, args, db, times=1):
    """Run function NAME as WHO with ARGS, TIMES at once."""
    fn = getattr(returns, name)
    user = None if who == "-" else USERS[who]
    if times == 1:
        return [fn(db, user, args)]
    out = [None] * times

    def one(i):
        out[i] = fn(db, user, dict(args))
    ts = [threading.Thread(target=one, args=(i,)) for i in range(times)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    return out


def money_state(db):
    return {"credit": {k: str(v) for k, v in db.credit.items()},
            "wallets": {k: str(v) for k, v in db.wallet.items()},
            "card_refunds": [[o, str(a)] for o, a in db.card_refunds]}


def show(db):
    print("Users:")
    for u in USERS.values():
        print("  ", json.dumps(u))
    print("Orders:")
    for o in db.orders.values():
        lines = ", ".join(f"{s} x{l['qty']} at {l['paid_eur']}"
                          for s, l in o["lines"].items())
        print(f"   {o['id']}  company {o['company']}  {o['status']}"
              f"  paid {o['paid_eur']}  {lines}")
    print("Returns:")
    for r in db.returns.values():
        print(f"   {r['id']}  order {r['order']}  {r['sku']} x{r['qty']}"
              f"  {r['status']}")
    print("Gift cards:", ", ".join(f"{c} {g['value_eur']} {g['status']}"
                                   for c, g in db.gift_cards.items()))
    print("Discount codes:", ", ".join(f"{c} {p}%"
                                       for c, p in db.discounts.items()))
    print("Every cart starts with BOX-M x10 at 16.50.")
    print("Today is day", db.today, "and returns allow",
          returns.RETURN_DAYS, "days.")
    print("Money:", json.dumps(money_state(db)))


def main(argv):
    db = DB()
    if not argv:
        show(db)
        return
    times = 1
    if argv[0] == "-x":
        times, argv = int(argv[1]), argv[2:]
    name, who, rest = argv[0], argv[1], argv[2:]
    calls = [json.loads(a) for a in rest if a.startswith("{")]
    files = [a for a in rest if not a.startswith("{")]
    for args in calls or [{}]:
        if files:
            args["data"] = open(files[0], "rb").read()
        for status, answer in call(name, who, args, db, times):
            print(status, json.dumps(answer, default=str))
    print("Money:", json.dumps(money_state(db)))


if __name__ == "__main__":
    main(sys.argv[1:])
