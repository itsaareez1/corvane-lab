# Hints for Range Challenge 27

Read one hint at a time. Each gives away a little more.

1. The `Received` line that Corvane's server wrote shows the address a
   mail came from. Compare it with `senders.csv`.
2. The `Authentication-Results` header says `dmarc=pass` or
   `dmarc=fail`. With `p=reject`, "fail" means refused.
3. So you're looking for two kinds: known address and `fail`, unknown
   address and `pass`.
4. One unknown address passes for a domain that isn't Frostline's.
   Read `header.from` before you count it.
5. There are three.
