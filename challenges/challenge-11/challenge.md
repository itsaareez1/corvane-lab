# Range Challenge 11: The Other Side of the VPN

**Chapter:** 11, Network Discovery and Enumeration
**Difficulty:** Intermediate
**Needs:** Kali and the Corvane lab as set up in Chapter 11. Work
only from 10.10.20.99 and send packets only to addresses in
`targets.txt`.

## The brief

Daniel is planning phase 2, the internal test, and he has a
question you can answer without leaving phase 1's scope.

> We know the VPN appliance has a leg on the server network. Before
> phase 2, I'd like to know which of our servers it actually talks
> to, and whether our DNS gives away the server network's names to
> anyone who asks. Don't scan the server network. That's phase 2,
> and it isn't authorized yet.

Find:

1. The short host name of the server whose address appears in
   vpn01's ARP table **and** has a reverse DNS (PTR) record.
2. How many PTR records Corvane's DNS publishes for the server
   network, 10.10.40.0/24.
3. The serial number in the SOA record of the zone that holds them.

## The flag

    CORVANE{name_count_serial}

For example, `CORVANE{web01_3_2027010101}` (that one's wrong). Check
it from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 11 'CORVANE{...}'
```

## Then write it up

Add a short finding to your enumeration log for Daniel: what an
outsider in the DMZ can learn about the server network, how, and what
Corvane should change. Mark everything on your network diagram as
"learned, not scanned".

## Rules

- Don't send a single packet to 10.10.40.0/24, 10.10.50.0/24 or any
  other address outside `targets.txt`. Asking an in-scope machine
  about them is fine. Touching them isn't.
- No brute force, no SNMP write requests, no changes to any machine.
