#!/bin/bash
# Two virtual Bluetooth Low Energy adapters in one box: a label
# printer (hci0) and your laptop (hci1).
btvirt -L -l2 >/dev/null 2>&1 &
sleep 1
m() { timeout 3 btmgmt --index "$@" </dev/null >/dev/null 2>&1; }
m 0 le on; m 0 name LBL-PRN-03; m 0 sc off; m 0 bondable on
m 0 connectable on; m 0 power on; m 0 advertising on
m 1 le on; m 1 power on
echo "Bluetooth lab is ready"
exec sleep infinity
