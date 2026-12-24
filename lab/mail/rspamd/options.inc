# The lab's DNS, and no lookups on the internet.
dns { nameserver = ["10.10.90.53:53:1"]; timeout = 1s; retransmits = 2; }
local_networks = [];
url_tld = "/etc/rspamd/suffixes.txt";   # the public list plus .example
