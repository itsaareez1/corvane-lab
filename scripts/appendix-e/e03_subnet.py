"""Work with addresses and networks using the ipaddress module."""
import ipaddress

net = ipaddress.ip_network("10.10.20.0/28")
print(net.netmask, net.num_addresses, net.broadcast_address)
print([str(h) for h in net.hosts()][:3], "...")
print(ipaddress.ip_address("10.10.20.40") in net)
print(ipaddress.ip_address("203.0.113.10").is_global)
