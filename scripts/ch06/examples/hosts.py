"""hosts.py: Python's basic data structures, using Corvane's DMZ."""

# A dictionary maps keys to values: here, host name -> address.
dmz = {
    "web01": "10.10.20.15",
    "sftp01": "10.10.20.22",
    "juiceshop": "10.10.20.31",
}

# A list keeps things in order. A set keeps each thing once.
ports = [22, 80, 443, 80, 3000]
unique_ports = sorted(set(ports))


def describe(name, address, open_ports=None):
    """Return one line describing a host."""
    if open_ports is None:          # never use a list as a default
        open_ports = []
    listed = ", ".join(str(p) for p in open_ports) or "none known"
    return f"{name:<10} {address:<12} open: {listed}"


# What we've found so far. juiceshop isn't in here yet.
found = {"web01": [80, 443], "sftp01": [22]}

for name, address in dmz.items():
    print(describe(name, address, found.get(name)))

print("Ports to check:", unique_ports)
print("Is sftp01 in the DMZ list?", "sftp01" in dmz)
print("Hosts in 10.10.20.0/24:",
      [n for n, a in dmz.items() if a.startswith("10.10.20.")])
