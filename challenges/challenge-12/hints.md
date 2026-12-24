# Hints for Range Challenge 12

Try each hint only after you've been stuck for 15 minutes.

1. A finding needs the port to be open before anything else. Check
   each host and port with a quick, single-port Nmap scan before you
   spend time on the detail. A host's name is a hint about what it
   was once for, not proof of what it runs now.

2. For SNMP, a community string either gets an answer or it doesn't.
   Use `snmpget` with a short timeout (`-t 2 -r 0`) and a harmless
   object such as sysName, 1.3.6.1.2.1.1.5.0. A read is enough to
   test the string. Never test whether you can write.

3. An SSH server tells you which ways it accepts a login before you
   try any of them. Nmap's `ssh-auth-methods` script asks, and
   so does `ssh -v`, without a password ever being sent.
