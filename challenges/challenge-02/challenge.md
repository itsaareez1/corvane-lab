# Range Challenge 2: Lab Census

**Chapter:** 2, Building Your Cybersecurity Laboratory
**Difficulty:** Starter
**Needs:** the Chapter 2 lab running

## The brief

Before you test anything, you should know exactly what lives on the
network you're about to test. Take a census of the Corvane DMZ from
your Kali container:

```bash
docker exec kali nmap -sn 10.10.20.0/24
```

Answer two questions:

1. How many hosts does Nmap report as up?
2. One of those addresses is not a Corvane container at all. It's
   the computer Docker runs on: your own machine on Linux, or
   Docker's small Linux VM on macOS and Windows. What is the last
   number (octet) of that address?

## The flag

Put the two answers together like this:

```text
CORVANE{<hosts up>_<last octet>}
```

For example, 9 hosts and an address ending in .200 would be
`CORVANE{9_200}`.

Check it from the `corvane-lab` folder:

```bash
python3 tools/check_flag.py 02 'CORVANE{9_200}'
```

## After you solve it

Run the census again with the host firewall on:

```bash
cd lab
sudo ./host_firewall.sh on   # Linux
./host_firewall.sh on        # macOS or Windows
docker exec kali nmap -sn 10.10.20.0/24
```

You get the same answer. Nmap finds hosts on its own subnet with ARP,
and the firewall rule only blocks new connections. So the firewall
stops a DMZ container from connecting to your computer, but not from
seeing that it's there.

Now ask yourself why that address matters. If someone controlled a
DMZ container, what could they try next? Chapter 2's lab safety
section explains it.
