#!/bin/sh
# Tests for the shop. TODO: real tests (Jonas)
set -e
python3 -m compileall -q shop
echo "shop: all files compile"
