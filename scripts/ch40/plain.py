#!/usr/bin/env python3
"""plain.py FILE: can someone outside IT read this summary?

It counts what a reader would trip over: long sentences, words from
jargon.txt, abbreviations, finding numbers. It can't tell whether the
summary is true or useful. Only a person can.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OK_ABBR = {"IT", "CORV", "CFO", "UTC", "EU", "AI", "PC", "PCS"}
text = open(sys.argv[1]).read()
text = re.sub(r"(?m)^#.*$", "", text)             # headings
text = re.sub(r"(?m)^\|.*$", "", text)            # tables
jargon = [w.strip() for w in open(os.path.join(HERE, "jargon.txt"))
          if w.strip() and not w.startswith("#")]
sentences = [s.strip() for s in re.split(r"(?<=[.?!])\s+", text)
             if s.strip()]
words = re.findall(r"[A-Za-z][A-Za-z'’-]*", text)
long_ones = [s for s in sentences if len(s.split()) > 28]
found = {}
for w in jargon:
    n = len(re.findall(r"(?i)(?<![a-z])" + re.escape(w) + r"s?(?![a-z])",
                       text))
    if n:
        found[w] = n
abbr = sorted({w for w in re.findall(r"\b[A-Z][A-Z0-9]{1,5}\b", text)
               if w not in OK_ABBR and not re.match(r"F\d+$", w)})
ids = sorted(set(re.findall(r"\bF\d+\b", text)), key=lambda x: int(x[1:]))
pages = len(words) / 450
print(f"words            {len(words)}  (about {pages:.1f} pages)")
print(f"sentences        {len(sentences)}, "
      f"{len(words) / max(1, len(sentences)):.0f} words on average")
print(f"over 28 words    {len(long_ones)}")
for s in long_ones[:3]:
    print("   ", " ".join(s.split()[:9]), "...")
print(f"jargon           {sum(found.values())}"
      + (":  " + ", ".join(f"{w} ({n})" if n > 1 else w
                           for w, n in found.items()) if found else ""))
print(f"abbreviations    {len(abbr)}" + (":  " + ", ".join(abbr)
                                         if abbr else ""))
print(f"finding numbers  {len(ids)}" + (":  " + ", ".join(ids)
                                        if ids else ""))
asks = len(re.findall(r"(?i)\b(we recommend|we ask|decide|decision|"
                      r"approve|sign)\w*", text))
print(f"asks of the reader  {asks}")
bad = len(long_ones) + sum(found.values()) + len(abbr) + len(ids)
if len(words) > 700:
    bad += 1
    print("too long: a summary that needs a third page isn't one")
if not asks:
    bad += 1
    print("it never says what the reader should decide")
print("fit for the board" if not bad else f"{bad} things to look at")
sys.exit(1 if bad else 0)
