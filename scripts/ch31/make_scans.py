#!/usr/bin/env python3
"""Forty scans of Friday 7 May, as Sam copied them from the gate's PC.
All names are made up."""
import os
import random
import sys

from label import make

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
R = random.Random(31)
TOWNS = ["PORT HALDEN", "NORTH DOCK", "EASTMOOR", "SKAGEN QUAY", "TARN HILL",
         "OLD MARKET", "WESTERBY", "FERRY ROAD", "GRANVIK", "LOW BRIDGE"]
KIND = ["DOCK 4", "SHOP 12", "DEPOT", "RETURNS", "COUNTER 2", "GATE 7"]
LONG = {6: "NORDLAST TRANSIT HALL B, RAMP 12",
        13: "BERGLUND TOYS, WAREHOUSE ENTRANCE",
        19: "NORDLAST TRANSIT HALL B, NORTH END",
        24: "HARBOUR CLINIC, STORES, 2ND FLOOR",
        31: "NORDLAST TRANSIT HALL B, NORTH END, GATES 14 TO 16",
        37: "EASTMOOR SCHOOLS, CENTRAL KITCHEN, SIDE DOOR ON MILL LANE"}
for i in range(1, 41):
    ref = "CVL-" + "".join(R.choice("23456789ABCDEFGHJKLMNPQRSTVWXYZ")
                           for _ in range(6))
    dest = LONG.get(i) or f"{R.choice(TOWNS)}, {R.choice(KIND)}"
    total = R.choice([1, 1, 1, 2, 3])
    make(f"{out}/{i:04}.scan", [f"ref={ref}", f"lane={R.randint(1, 8)}",
         f"dest={dest}", f"box={R.randint(1, total)}/{total}"])
    if i in LONG:
        print(i, len(dest), dest)
