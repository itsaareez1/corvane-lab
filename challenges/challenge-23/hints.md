# Hints for Range Challenge 23

Read one hint at a time. Each gives away a little more.

1. List the twelve rules with `fwreview.py`, then read each rule's
   source, destination and ports against the six numbered lines of
   the policy. A rule is fine only if one policy line allows
   *everything* it accepts.
2. `fwreview.py` flags r07 because its source is a /16. Is every
   address in 10.20.0.0/16 a warehouse network the policy names?
   For this challenge, treat 10.20.0.0/16 as Warehouse 1's networks.
3. A rule can be mostly right and still allow one port too many.
4. Some violations are rules with no ports at all. Others are the
   right port from the wrong source.
5. r10 and r12: one repeats something already allowed, and one drops.
   Neither allows anything new.
6. There are four.
