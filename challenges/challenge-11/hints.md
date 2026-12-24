# Hints for Range Challenge 11

Try each hint only after you've been stuck for 15 minutes.

1. You already know which DMZ machine will tell you about its
   neighbors, and with which community string (section 11.6). The
   ARP table is in the IP-MIB, at 1.3.6.1.2.1.4.22.1.2. Use `-On`
   so the addresses are easy to read.

2. ARP gives you addresses, not names. Ask Corvane's DNS server,
   10.10.20.53, for the PTR record of each one, with `dig -x`. The
   server answers for zones it holds, whichever network they
   describe.

3. Reverse zones are named backwards: 10.10.40.0/24 is
   `40.10.10.in-addr.arpa`. If ns01 gave you one zone transfer in
   section 11.7, it may well give you another. The SOA record is the
   first and last line of a transfer.
