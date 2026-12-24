#!/usr/bin/env python3
"""Corvane customer portal, threat model as code (Chapter 9).

Built from Priya's design note, portal-design.md (v1.0).
Run with OWASP pytm 1.4.1:
    python3 portal_tm.py --dfd | dot -Tpng -o portal-dfd.png
    python3 portal_tm.py --json findings.json
"""
from pytm import (TM, Actor, Boundary, Classification, Data,
                  Dataflow, Datastore, Process, Server, TLSVersion)

tm = TM("Corvane customer portal")
tm.description = "portal.corvane.example, as described in v1.0"
tm.isOrdered = True

# Trust boundaries: where the level of trust changes.
internet = Boundary("Internet")
public_subnet = Boundary("AWS public subnet")
private_subnet = Boundary("AWS private subnet")
data_subnet = Boundary("AWS data subnet")
microsoft = Boundary("Microsoft cloud")
port_halden = Boundary("Corvane network, Port Halden")

# Data that moves around, and how sensitive it is.
creds = Data("Customer password", isCredentials=True,
             classification=Classification.SECRET)
session = Data("Session cookie", isCredentials=True,
               classification=Classification.SECRET)
shipments = Data("Shipment and invoice data", isPII=True,
                 classification=Classification.SENSITIVE)
reset_token = Data("Password reset token", isCredentials=True,
                   classification=Classification.SECRET)
id_token = Data("Entra ID token", isCredentials=True,
                classification=Classification.SECRET)

# People and outside systems (external entities).
customer = Actor("Customer user", inBoundary=internet)
staff = Actor("Corvane support staff", inBoundary=internet)
staff.isAdmin = True
entra = Actor("Microsoft Entra ID", inBoundary=microsoft)
ses = Actor("Amazon SES (email)", inBoundary=internet)
wms = Actor("Warehouse system (WMS)", inBoundary=port_halden)
# The Partner API is a separate system with its own model, so it
# sits outside every boundary drawn here.
partner_api = Actor("Partner API (Chapter 20)")

# Processes.
alb = Server("Load balancer and WAF", inBoundary=public_subnet)
alb.onAWS = True
app = Process("portal-app (Flask)", inBoundary=private_subnet)
app.onAWS = True
app.implementsAPI = True
app.allowsClientSideScripting = True
app.controls.usesParameterizedInput = True
app.controls.implementsCSRFToken = False
app.controls.usesMFA = False          # optional for customers
worker = Process("invoice-worker", inBoundary=private_subnet)
sync = Process("wms-sync", inBoundary=private_subnet)

# Data stores.
db = Datastore("Portal database (RDS MariaDB)",
               inBoundary=data_subnet)
db.onRDS = True
db.isSQL = True
db.storesPII = True
db.storesSensitiveData = True
db.isShared = True                    # Partner API writes here too
db.controls.isEncryptedAtRest = True
bucket = Datastore("Invoice bucket (S3)", inBoundary=private_subnet)
bucket.type = "AWS_S3"
bucket.onAWS = True
bucket.storesSensitiveData = True
logs = Datastore("CloudWatch Logs", inBoundary=private_subnet)
logs.storesLogData = True


FLOWS = {}


def flow(src, dst, name, proto, port, data, tls=None):
    """One data flow. tls=None means the flow isn't encrypted."""
    f = Dataflow(src, dst, name)
    FLOWS[name] = f
    f.protocol = proto
    f.dstPort = port
    f.data = data
    f.controls.isEncrypted = tls is not None
    if tls:
        f.tlsVersion = tls
    return f


TLS12 = TLSVersion.TLSv12
flow(customer, alb, "Login, API calls", "HTTPS", 443,
     [creds, session], TLS12)
flow(staff, entra, "Staff sign-in", "HTTPS", 443, [], TLS12)
flow(staff, alb, "Admin area, ID token", "HTTPS", 443,
     [id_token, session], TLS12)
flow(alb, app, "Forwarded requests", "HTTP", 8080,
     [creds, session, id_token])
flow(app, db, "Queries as portal", "MySQL", 3306,
     [creds, session, shipments, reset_token])
flow(app, ses, "Reset email", "HTTPS", 443, [reset_token], TLS12)
flow(app, logs, "App logs", "HTTPS", 443, [], TLS12)
flow(app, customer, "Pre-signed invoice URL", "HTTPS", 443,
     [shipments], TLS12)
flow(customer, bucket, "Invoice download", "HTTPS", 443,
     [shipments], TLS12)
flow(worker, db, "Read new invoices", "MySQL", 3306, [shipments])
flow(worker, bucket, "Upload PDFs", "HTTPS", 443, [shipments], TLS12)
flow(sync, wms, "Read status (VPN)", "MySQL", 3306, [shipments])
flow(sync, db, "Write status as wmssync", "MySQL", 3306, [shipments])
flow(partner_api, db, "Carrier updates as partnerapi", "MySQL",
     3306, [shipments])

if __name__ == "__main__":
    tm.process()
