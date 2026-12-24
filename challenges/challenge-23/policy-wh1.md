# Warehouse 1 network policy (version 1.0, 2026)

Networks: office 10.20.30.0/24; handheld scanners 10.20.40.0/24;
conveyors (OT) 10.20.60.0/24; printers 10.20.70.0/24. The warehouse
system, wms01 (10.10.40.50), and the monitoring server, siem01
(10.10.50.10), are at the head office.

Allowed, and nothing else:

1. Scanners to wms01: HTTPS (TCP 443).
2. wms01 to the conveyors: Modbus (TCP 502).
3. Office to the printers: IPP (TCP 631) and raw printing (TCP 9100).
4. wms01 to the printers: raw printing (TCP 9100).
5. Every warehouse network to siem01: syslog (UDP 514).
6. siem01 to every warehouse network: SNMP polling (UDP 161).

The conveyors are controlled only by wms01. Nothing in the office or
on the scanners may reach them. Printers start no connections.
