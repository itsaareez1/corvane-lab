#!/usr/bin/env python3
"""Build corvane-portal.json, the Chapter 9 reference model, in OWASP
Threat Dragon 2.x format. Import it with "Open an existing threat
model" and paste, or draw your own and compare.

Usage: python3 build_td_model.py > corvane-portal.json
"""
import json
import uuid

NS = uuid.UUID("6f0c9a52-0c55-4c1e-9d6b-2f8f6b1c0909")


def uid(name):
    """Stable IDs, so the file is the same every time it's built."""
    return str(uuid.uuid5(NS, name))


cells = []
by_name = {}


def boundary(name, x, y, w, h):
    cells.append({
        "position": {"x": x, "y": y}, "size": {"width": w, "height": h},
        "attrs": {"label": {"text": name}}, "visible": True,
        "shape": "trust-boundary-box", "id": uid("b:" + name),
        "zIndex": -1,
        "data": {"type": "tm.BoundaryBox", "name": name,
                 "description": "", "isTrustBoundary": True,
                 "hasOpenThreats": False}})


def node(kind, name, x, y, desc="", label=None, **extra):
    shape, tmtype, w, h = {
        "actor": ("actor", "tm.Actor", 160, 70),
        "process": ("process", "tm.Process", 130, 130),
        "store": ("store", "tm.Store", 170, 70),
    }[kind]
    data = {"type": tmtype, "name": name, "description": desc,
            "outOfScope": False, "reasonOutOfScope": "",
            "hasOpenThreats": False, "threats": []}
    if kind == "actor":
        data["providesAuthentication"] = False
    elif kind == "process":
        data.update(handlesCardPayment=False,
                    handlesGoodsOrServices=False,
                    isWebApplication=False, privilegeLevel="")
    else:
        data.update(isALog=False, isEncrypted=False, isSigned=False,
                    storesCredentials=False, storesInventory=False)
    data.update(extra)
    attrs = {"text": {"text": label or name}}
    if kind == "store":
        line = {"strokeWidth": 1.5, "strokeDasharray": None}
        attrs.update(topLine=dict(line), bottomLine=dict(line))
    else:
        attrs["body"] = {"stroke": "#333333", "strokeWidth": 1.5,
                         "strokeDasharray": None}
    cell = {"position": {"x": x, "y": y},
            "size": {"width": w, "height": h}, "attrs": attrs,
            "visible": True, "shape": shape, "id": uid("n:" + name),
            "zIndex": 2, "data": data}
    cells.append(cell)
    by_name[name] = cell
    return cell


def flow(src, dst, name, protocol, encrypted, public=False,
         vertices=None):
    cell = {
        "shape": "flow", "zIndex": 10, "id": uid("f:" + name),
        "attrs": {"line": {"stroke": "#333333",
                           "targetMarker": {"name": "block"},
                           "sourceMarker": {"name": ""},
                           "strokeDasharray": None}},
        "labels": [{
            "markup": [{"tagName": "ellipse", "selector": "labelBody"},
                       {"tagName": "text", "selector": "labelText"}],
            "attrs": {"labelText": {"text": name, "textAnchor": "middle",
                                    "textVerticalAnchor": "middle"},
                      "labelBody": {"ref": "labelText", "refRx": "50%",
                                    "refRy": "60%", "fill": "#fff",
                                    "strokeWidth": 0}},
            "position": {"distance": 0.5,
                         "args": {"keepGradient": True,
                                  "ensureLegibility": True}}}],
        "connector": "smooth",
        "source": {"cell": by_name[src]["id"]},
        "target": {"cell": by_name[dst]["id"]},
        "vertices": vertices or [],
        "data": {"type": "tm.Flow", "name": name, "description": "",
                 "outOfScope": False, "reasonOutOfScope": "",
                 "hasOpenThreats": False, "isBidirectional": False,
                 "isEncrypted": encrypted, "isPublicNetwork": public,
                 "protocol": protocol, "threats": []}}
    cells.append(cell)
    by_name[name] = cell
    return cell


# Trust boundaries (drawn first, so they sit behind everything).
boundary("Internet", 20, 60, 230, 830)
boundary("AWS public subnet", 280, 60, 190, 330)
boundary("AWS private subnet", 590, 60, 500, 830)
boundary("AWS data subnet", 1130, 300, 240, 200)
boundary("Microsoft cloud", 280, 690, 190, 200)
boundary("Corvane network, Port Halden", 1130, 690, 240, 200)

# External entities, processes and data stores.
node("actor", "Customer user", 55, 130)
node("actor", "Corvane support staff", 55, 360)
node("actor", "Amazon SES (email)", 55, 580)
node("actor", "Microsoft Entra ID", 295, 760,
     providesAuthentication=True)
node("process", "Load balancer and WAF", 305, 160,
     label="Load balancer\nand WAF")
node("process", "portal-app (Flask)", 640, 160, isWebApplication=True,
     label="portal-app\n(Flask)")
node("process", "invoice-worker", 640, 480)
node("process", "wms-sync", 640, 730)
node("store", "CloudWatch Logs", 890, 90, isALog=True)
node("store", "Invoice bucket (S3)", 890, 330, isEncrypted=True)
node("store", "Portal database", 1165, 365, storesCredentials=True,
     isEncrypted=True)
node("actor", "Warehouse system (WMS)", 1160, 755,
     label="Warehouse system\n(WMS)")
node("actor", "Partner API", 1215, 120,
     description="Separate service, modeled in Chapter 20.")
by_name["Partner API"]["data"].update(
    outOfScope=True, reasonOutOfScope="Own threat model (Chapter 20)")

# Data flows. Numbers match Priya's design note.
flow("Customer user", "Load balancer and WAF", "1 Login, API calls",
     "HTTPS", True, public=True)
flow("Corvane support staff", "Microsoft Entra ID", "2 Staff sign-in",
     "HTTPS", True, public=True)
flow("Corvane support staff", "Load balancer and WAF",
     "3 Admin area, ID token", "HTTPS", True, public=True)
flow("Load balancer and WAF", "portal-app (Flask)",
     "4 Forwarded requests", "HTTP 8080", False)
flow("portal-app (Flask)", "Portal database", "5 Queries as portal",
     "MySQL 3306", False)
flow("portal-app (Flask)", "Amazon SES (email)", "6 Reset email",
     "HTTPS", True, vertices=[{"x": 530, "y": 615}])
flow("portal-app (Flask)", "CloudWatch Logs", "7 App logs", "HTTPS", True)
flow("portal-app (Flask)", "Customer user", "8 Pre-signed invoice URL",
     "HTTPS", True, public=True, vertices=[{"x": 420, "y": 35}])
flow("Customer user", "Invoice bucket (S3)", "9 Invoice download",
     "HTTPS", True, public=True, vertices=[{"x": 530, "y": 430}])
flow("invoice-worker", "Portal database", "10 Read new invoices",
     "MySQL 3306", False)
flow("invoice-worker", "Invoice bucket (S3)", "11 Upload PDFs",
     "HTTPS", True)
flow("wms-sync", "Warehouse system (WMS)", "12 Read status (VPN)",
     "MySQL over IPsec", True)
flow("wms-sync", "Portal database", "13 Write status as wmssync",
     "MySQL 3306", False)
flow("Partner API", "Portal database", "14 Carrier updates",
     "MySQL 3306", False)

# The STRIDE table. Each threat sits on the element it belongs to.
THREATS = [
    ("1 Login, API calls", "Spoofing", "High",
     "Credential stuffing",
     "Attackers replay passwords leaked from other sites against "
     "customer logins. MFA is optional, so most accounts have only "
     "a password.",
     "Rate-limit logins per account and per address; check new "
     "passwords against breached lists; push customers to MFA."),
    ("3 Admin area, ID token", "Spoofing", "High",
     "Forged or replayed staff ID token",
     "If /admin/callback skips any check (signature, issuer, "
     "audience, expiry, nonce, Portal-Support group), an attacker "
     "can sign in to the admin area as staff.",
     "Validate with a maintained OIDC library; test each check."),
    ("portal-app (Flask)", "Elevation of privilege", "High",
     "Customer user reaches admin functions",
     "The single-page app hides admin pages from customers. If the "
     "API under /api/admin doesn't check the role on every call, a "
     "customer can call it directly.",
     "Check the role on the server for every admin endpoint."),
    ("portal-app (Flask)", "Information disclosure", "High",
     "Invoices of another customer (IDOR)",
     "Invoice IDs are numbers. If /api/invoices/<id>/pdf checks "
     "only that the user is logged in, a user can read every "
     "customer's invoices by changing the number.",
     "Check that the invoice's customer_id is the user's."),
    ("portal-app (Flask)", "Elevation of privilege", "High",
     "Customer admin adds users to another company",
     "If the add-user call takes customer_id or role from the "
     "request, a customer admin can create users in another "
     "company, or create a staff user.",
     "Take customer_id from the session; allow only known roles."),
    ("14 Carrier updates", "Tampering", "High",
     "Script in a carrier's status note",
     "Carriers write free text that the portal shows to customers. "
     "Script in a note would run in customers' browsers (stored "
     "XSS).",
     "Encode the note when it's shown; add a Content Security "
     "Policy."),
    ("Portal database", "Elevation of privilege", "High",
     "Partner API's database user can do too much",
     "The Partner API shares this database. If partnerapi can "
     "change more than shipment status, a compromised Partner API "
     "is a compromised portal.",
     "Grant partnerapi UPDATE on shipments(status, note) only."),
    ("9 Invoice download", "Information disclosure", "Medium",
     "Pre-signed links last 7 days",
     "Anyone with the link can download the invoice for 7 days. "
     "Links travel in forwarded emails, browser history and proxy "
     "logs.",
     "Make links valid for minutes; send the portal URL in emails."),
    ("portal-app (Flask)", "Spoofing", "Medium",
     "Weak password reset",
     "The reset form may show whether an email has an account. "
     "Tokens last 24 hours and sit in the URL, where Referer "
     "headers and logs can leak them.",
     "Same reply for every email; tokens valid 30 minutes, single "
     "use."),
    ("portal-app (Flask)", "Tampering", "Medium",
     "Cross-site request forgery",
     "There's no anti-CSRF token; the app relies on SameSite=Lax. "
     "Any state-changing GET request is still open to CSRF.",
     "No state changes on GET; add CSRF tokens."),
    ("portal-app (Flask)", "Repudiation", "Medium",
     "Staff and admin actions can't be traced",
     "MFA resets by staff and user changes by customer admins may "
     "not be logged with who did them, and logs are kept only 30 "
     "days.",
     "Write an audit record for every admin action; keep it a "
     "year."),
    ("portal-app (Flask)", "Denial of service", "Medium",
     "Email flood through password reset",
     "Unlimited reset requests could flood a customer's inbox and "
     "use up the SES sending quota, so real reset emails stop.",
     "Limit reset requests per email address and per source."),
    ("4 Forwarded requests", "Information disclosure", "Low",
     "Plain HTTP inside the VPC",
     "Passwords and session cookies cross the VPC unencrypted. "
     "Needs a foothold inside the VPC first.",
     "Use HTTPS from the load balancer to the targets."),
    ("5 Queries as portal", "Information disclosure", "Low",
     "Database connections without TLS",
     "TLS is available but not required, so a client can connect "
     "without it.",
     "Set require_secure_transport on the database."),
    ("12 Read status (VPN)", "Tampering", "Low",
     "False shipment status from the warehouse side",
     "wms-sync trusts whatever the WMS returns. Internal network: "
     "phase 2.",
     "Validate status values against a fixed list."),
    ("Load balancer and WAF", "Information disclosure", "Low",
     "Old TLS versions",
     "The listener's security policy allows only TLS 1.2 and 1.3.",
     "None needed; confirm with a TLS scan."),
]

SCORE = {"High": "8", "Medium": "5", "Low": "2"}
for n, (where, stride, sev, title, desc, mit) in enumerate(THREATS, 1):
    data = by_name[where]["data"]
    status = "Mitigated" if n == len(THREATS) else "Open"
    data["threats"].append({
        "id": uid(f"t:{n}"), "number": n, "title": title,
        "type": stride, "severity": sev, "score": SCORE[sev],
        "status": status, "description": desc, "mitigation": mit,
        "modelType": "STRIDE", "new": False})
    data["hasOpenThreats"] = data["hasOpenThreats"] or status == "Open"

model = {
    "version": "2.6.2",
    "summary": {"title": "Corvane customer portal",
                "owner": "Priya Nandakumar",
                "description": "portal.corvane.example, from design "
                               "note v1.0 (Chapter 9).",
                "id": 0},
    "detail": {
        "contributors": [{"name": "Priya Nandakumar"},
                         {"name": "Daniel Okafor"},
                         {"name": "Your firm"}],
        "diagrams": [{"id": 0, "title": "Portal, level 1 DFD",
                      "diagramType": "STRIDE",
                      "placeholder": "New STRIDE diagram description",
                      "thumbnail": "./public/content/images/"
                                   "thumbnail.stride.jpg",
                      "version": "2.6.2", "cells": cells}],
        "diagramTop": 1, "reviewer": "", "threatTop": len(THREATS)}}

print(json.dumps(model, indent=2))
