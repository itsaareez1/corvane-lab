"""Find addresses in text with a regular expression, then count them."""
import re
from collections import Counter

log = """Dec 19 10:01 sshd: Failed password for root from 10.10.20.99
Dec 19 10:01 sshd: Failed password for admin from 10.10.20.99
Dec 19 10:02 sshd: Accepted publickey for opsadmin from 10.10.30.21"""

failed = re.findall(r"Failed password for \S+ from (\S+)", log)
print(Counter(failed).most_common())
