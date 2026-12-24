#!/usr/bin/env python3
"""Run BloodHound's Python collector against the lab's Samba domain.
Samba refuses both ways the collector signs in to LDAP, so this gives
it the one adcheck.py uses: a password inside TLS, taken from ADPASS.
Against Windows, run bloodhound-ce-python itself, with the same
options."""
import os
import ssl
import sys

import ldap3
from bloodhound_ce import main
from bloodhound_ce.ad.authentication import ADAuthentication


def connect(self, hostname="", ip="", baseDN="", protocol="ldaps",
            gc=False):
    tls = ldap3.Tls(validate=ssl.CERT_NONE)      # the lab's own CA
    server = ldap3.Server(ip, port=3269 if gc else 636, use_ssl=True,
                          tls=tls, get_info=ldap3.ALL)
    return ldap3.Connection(
        server, f"{self.username}@{self.userdomain}", self.password,
        auto_referrals=False, auto_range=True, auto_bind=True)


ADAuthentication.getLDAPConnection = connect
if __name__ == "__main__":
    sys.argv += ["-p", os.environ["ADPASS"]]
    main()
