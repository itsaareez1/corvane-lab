#!/usr/bin/env python3
"""ws01's logon script, for Chapter 25: map a drive from the address
that answered for FILE02, as Ina Bakke. LAB ONLY."""
import sys
from samba import credentials
from samba.param import LoadParm
from samba.samba3 import libsmb_samba_internal as libsmb
from samba.samba3 import param as s3param

lp = s3param.get_context()
lp.load("/etc/samba/smb.conf")
c = credentials.Credentials()
c.guess(LoadParm())
c.set_username("ibakke")
c.set_domain("CORVANE")
c.set_workstation("WS01")
c.set_password("fjordTorsk+91-kaffe")
c.set_kerberos_state(credentials.DONT_USE_KERBEROS)
try:
    conn = libsmb.Conn(sys.argv[1], "Common", lp, c)
    print(len(conn.list("")), "files")
except Exception as e:
    print(e)
