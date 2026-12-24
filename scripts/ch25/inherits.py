#!/usr/bin/env python3
"""Does an account take over permissions from its OU, or has it a
protected list of its own? Reads only.

Usage: python3 inherits.py DC USER@DOMAIN ACCOUNT..."""
import datetime as dt
import os
import sys

from impacket.ldap import ldaptypes
from ldap3.protocol.microsoft import security_descriptor_control

from adcheck import Domain

PROTECTED = 0x1000              # "don't inherit" in the control flags

d = Domain(sys.argv[1], sys.argv[2], os.environ["ADPASS"],
           dt.date.today())
for name in sys.argv[3:]:
    e = d.find(f"(sAMAccountName={name})",
               ["nTSecurityDescriptor", "adminCount"],
               controls=security_descriptor_control(sdflags=4))[0]
    sd = ldaptypes.SR_SECURITY_DESCRIPTOR(data=e["nTSecurityDescriptor"])
    own = sd["Control"] & PROTECTED
    print(f"{name}: " + ("protected list, takes nothing from its OU"
                         if own else "inherits from its OU")
          + f", adminCount {e['adminCount'] or 'not set'}")
