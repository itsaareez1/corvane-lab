#!/usr/bin/env python3
"""window.py: is testing allowed right now?

  window.py WHAT [--at TIME]             say whether WHAT may be tested
  window.py WHAT [--at TIME] -- CMD...   run CMD only inside a window

WHAT is a word from the windows file, such as external or internal.
TIME is like 2027-06-28T14:30+02:00; without --at, the clock is used.
The windows file is admin/windows.txt in the engagement folder:

  zone    +02:00                      the offset of every time below
  open    START  END  WHAT  note
  closed  START  END  WHAT  note      (WHAT may be "all")

A closed line always wins over an open one.
"""
import datetime as d
import subprocess
import sys

FILE = "admin/windows.txt"


def stamp(text, zone=""):
    t = d.datetime.fromisoformat(text)
    if t.tzinfo is None and zone:
        t = d.datetime.fromisoformat(text + zone)
    if t.tzinfo is None:
        sys.exit(f"{text}: a time needs its offset, such as +02:00")
    return t


def lines():
    zone = ""
    for n, line in enumerate(open(FILE), 1):
        part = line.split("#")[0].split(None, 4)
        if not part:
            continue
        if part[0] == "zone" and len(part) == 2:
            zone = part[1]
            continue
        if len(part) < 4 or part[0] not in ("open", "closed") \
                or not zone:
            sys.exit(f"{FILE}, line {n}: can't read it")
        note = part[4].strip() if len(part) > 4 else ""
        yield (part[0], stamp(part[1], zone), stamp(part[2], zone),
               part[3], note)


def decide(what, now):
    """Return (allowed, sentence)."""
    found = None
    for kind, start, end, scope, note in lines():
        if scope not in (what, "all") or not start <= now < end:
            continue
        until = end.astimezone(now.tzinfo).strftime("%H:%M")
        if kind == "closed":
            return False, f"CLOSED until {until}: {note or 'blackout'}"
        found = f"OPEN until {until}: {what}"
        found += f", {note}" if note else ""
    return (True, found) if found else \
        (False, f"CLOSED: no window for {what} at this time")


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        sys.exit(__doc__)
    what, rest = a[0], a[1:]
    now = d.datetime.now(d.timezone.utc).astimezone()
    if rest[:1] == ["--at"]:
        now, rest = stamp(rest[1]), rest[2:]
    ok, why = decide(what, now)
    utc = now.astimezone(d.timezone.utc).strftime("%H:%M UTC")
    print(f"{now.strftime('%a %d %b %Y, %H:%M %z')} ({utc})\n{why}",
          flush=True)
    if ok and rest[:1] == ["--"] and rest[1:]:
        sys.exit(subprocess.call(rest[1:]))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
