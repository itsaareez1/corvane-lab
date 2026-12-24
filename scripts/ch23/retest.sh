#!/usr/bin/env bash
# Chapter 23 retest: checks the network findings that a firewall or
# switch change should close, from this laptop. Run it in kali-corp's
# /root/ch23. OPEN means the problem is still there.
set -u
say() { printf '%-4s %-6s %s\n' "$1" "$2" "$3"; }
reached() {   # reached ADDR PORTS: any port open or closed?
  nmap -n -Pn -sS --max-retries 1 -p "$2" "$1" -oG - \
    | grep -qE '/(open|closed)/'; }
if reached 10.10.60.99 22,80,502; then s=OPEN; else s=FIXED; fi
say F70 $s "users reach the OT network"
cd "$(mktemp -d)"
if tftp 10.10.10.20 -c get sw-core01-confg 2>/dev/null \
   && [ -s sw-core01-confg ]; then s=OPEN; else s=FIXED; fi
cd - >/dev/null
say F71 $s "configurations readable over TFTP"
if reached 10.10.30.2 23,80; then s=OPEN; else s=FIXED; fi
say F72 $s "switch telnet and HTTP on the user VLAN"
if snmpget -v2c -c public -t 1 -r 0 10.10.30.2 1.3.6.1.2.1.1.5.0 \
   >/dev/null 2>&1; then s=OPEN; else s=FIXED; fi
say F73 $s "switch answers SNMP community public"
if reached 10.10.40.30 3306; then s=OPEN; else s=FIXED; fi
say F76 $s "users reach MariaDB on db01"
if reached 10.10.40.99 22 || reached 10.10.10.20 22 \
   || reached 10.10.30.254 22; then s=OPEN; else s=FIXED; fi
say F77 $s "users reach SSH beyond jump01"
