#!/bin/bash
# Build everything again (in the bench; the Windows program needs MinGW).
# The book's addresses come from the files that are in the repository.
cd "$(dirname "$0")" || exit
OUT=${1:-/tmp/ch32}; mkdir -p "$OUT"
eval "$(python3 - <<'P'
def x(s, f): return ",".join(map(str, f(s.encode())))
def step(b): return [c ^ (0x5a + i) for i, c in enumerate(b)]
def roll(b):
    k, o = 0xa7, []
    for c in b:
        o.append(c ^ k); k = (k * 5 + 3) & 255
    return o
def soup(b):
    b, k = b[::-1], b"FISK!"
    return [((c ^ k[i % 5]) + 3 * i) & 255 for i, c in enumerate(b)]
import os
print("H=" + x("limits.tyngdal.example", step))
for n, s in (("STATUS", "/proc/self/status"), ("TRACER", "TracerPid:"),
             ("LOG", "/tmp/.nv"), ("HOST", "gate01"),
             ("TEXT", "14:20 - kaffe om ti minutter. Vann til Sam!\n")):
    print(f"{n}={x(s, roll)}")
print("FLAG=" + x(os.environ.get("SOUP", "CORVANE{more_salt}"), soup))
P
)"
CC="x86_64-linux-gnu-gcc -O1 -s -no-pie -fno-stack-protector
 -fcf-protection=none -Wall -Wl,--build-id=none"
$CC -DHOME_BYTES="$H" -o "$OUT/main" main.c
$CC -DS_STATUS="$STATUS" -DS_TRACER="$TRACER" -DS_LOG="$LOG" \
  -DS_TEXT="$TEXT" -DS_HOST="$HOST" -o "$OUT/nattevakt" nattevakt.c
$CC -DS_FLAG="$FLAG" -o "$OUT/suppe" suppe.c
x86_64-linux-gnu-gcc -shared -fPIC -O1 -o "$OUT/clock.so" clock.c
which x86_64-w64-mingw32-gcc > /dev/null && SOURCE_DATE_EPOCH=1460898000 \
  x86_64-w64-mingw32-gcc -O1 -s -mwindows -Wl,--no-insert-timestamp \
  -o "$OUT/setup.exe" setup.c -ladvapi32 2>&1
ls -l "$OUT"
