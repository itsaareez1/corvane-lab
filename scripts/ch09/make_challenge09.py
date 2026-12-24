#!/usr/bin/env python3
"""Build the files for Range Challenge 9: a colleague's Threat Dragon
model of the carrier file drop (sftp01), with gaps to find.
Usage: python3 make_challenge09.py OUTDIR"""
import json
import sys
import uuid

NS = uuid.UUID("0c6e5a1e-5f43-4f44-9a39-7d0c0f9f0909")
cells, by = [], {}


def uid(s):
    return str(uuid.uuid5(NS, s))


def box(name, x, y, w, h):
    cells.append({"position": {"x": x, "y": y},
                  "size": {"width": w, "height": h},
                  "attrs": {"label": {"text": name}}, "visible": True,
                  "shape": "trust-boundary-box", "id": uid("b" + name),
                  "zIndex": -1,
                  "data": {"type": "tm.BoundaryBox", "name": name,
                           "description": "", "isTrustBoundary": True,
                           "hasOpenThreats": False}})


def el(kind, name, x, y, **extra):
    shape, t, w, h = {"actor": ("actor", "tm.Actor", 160, 70),
                      "process": ("process", "tm.Process", 130, 130),
                      "store": ("store", "tm.Store", 170, 70)}[kind]
    data = {"type": t, "name": name, "description": "",
            "outOfScope": False, "reasonOutOfScope": "",
            "hasOpenThreats": False, "threats": []}
    data.update(extra)
    if kind == "store":
        line = {"strokeWidth": 1.5, "strokeDasharray": None}
        attrs = {"text": {"text": name}, "topLine": dict(line),
                 "bottomLine": dict(line)}
    else:
        attrs = {"text": {"text": name},
                 "body": {"stroke": "#333333", "strokeWidth": 1.5,
                          "strokeDasharray": None}}
    c = {"position": {"x": x, "y": y}, "size": {"width": w, "height": h},
         "attrs": attrs, "visible": True, "shape": shape,
         "id": uid("n" + name), "zIndex": 2, "data": data}
    cells.append(c)
    by[name] = c


def fl(src, dst, name, proto, enc, public, vertices=(), **extra):
    data = {"type": "tm.Flow", "name": name, "description": "",
            "outOfScope": False, "reasonOutOfScope": "",
            "hasOpenThreats": False, "isBidirectional": False,
            "isEncrypted": enc, "isPublicNetwork": public,
            "protocol": proto, "threats": []}
    data.update(extra)
    c = {"shape": "flow", "zIndex": 10, "id": uid("f" + name),
         "attrs": {"line": {"stroke": "#333333",
                            "targetMarker": {"name": "block"},
                            "sourceMarker": {"name": ""},
                            "strokeDasharray": None}},
         "labels": [{"markup": [{"tagName": "ellipse",
                                 "selector": "labelBody"},
                                {"tagName": "text",
                                 "selector": "labelText"}],
                     "attrs": {"labelText": {"text": name,
                                             "textAnchor": "middle",
                                             "textVerticalAnchor":
                                                 "middle"},
                               "labelBody": {"ref": "labelText",
                                             "refRx": "50%",
                                             "refRy": "60%",
                                             "fill": "#fff",
                                             "strokeWidth": 0}},
                     "position": {"distance": 0.5,
                                  "args": {"keepGradient": True,
                                           "ensureLegibility": True}}}],
         "connector": "smooth", "source": {"cell": by[src]["id"]},
         "target": {"cell": by[dst]["id"]},
         "vertices": list(vertices), "data": data}
    cells.append(c)
    by[name] = c


box("Internet", 20, 40, 260, 760)
box("Corvane DMZ", 360, 40, 320, 520)
box("Corvane servers network", 760, 40, 300, 520)
box("Microsoft 365", 360, 620, 320, 180)

el("actor", "Nordfrakt", 70, 90)
el("actor", "Velox Freight", 70, 300, outOfScope=True,
   reasonOutOfScope="Velox stopped working with Corvane in spring 2026")
el("actor", "Uptime monitor", 70, 500, outOfScope=True,
   reasonOutOfScope="Run by the monitoring vendor")
el("process", "sftp01 (OpenSSH)", 450, 120)
el("store", "Manifest folders", 435, 330)
el("process", "manifest-import", 840, 120)
el("actor", "Warehouse system (WMS)", 830, 360)
el("store", "Ops mailbox", 435, 690)
el("actor", "Ops admin", 830, 640)

fl("Nordfrakt", "sftp01 (OpenSSH)", "Manifest upload", "SFTP", True,
   True)
fl("Velox Freight", "sftp01 (OpenSSH)", "Velox manifest upload",
   "SFTP", True, True)
fl("Uptime monitor", "sftp01 (OpenSSH)", "Banner check", "TCP 22",
   False, True, outOfScope=True,
   reasonOutOfScope="Reads the SSH banner only")
fl("sftp01 (OpenSSH)", "Manifest folders", "Write files", "local",
   False, False)
fl("manifest-import", "Manifest folders", "Collect manifests",
   "SFTP", True, False)
fl("manifest-import", "Warehouse system (WMS)", "Import to WMS",
   "SMB", False, False)
fl("sftp01 (OpenSSH)", "Nordfrakt", "Upload receipt", "SMTP", False,
   True, vertices=[{"x": 400, "y": 60}])
fl("Nordfrakt", "Ops mailbox", "Fallback manifest email", "SMTP",
   False, True)
fl("Ops admin", "Ops mailbox", "Read fallback email", "HTTPS", True,
   True)
fl("Ops admin", "sftp01 (OpenSSH)", "Admin SSH", "SSH", True, False)

n = 0


def threat(where, stride, sev, title, status="Open", desc="", mit=""):
    global n
    n += 1
    d = by[where]["data"]
    d["threats"].append({"id": uid(f"t{n}"), "number": n,
                         "title": title, "type": stride,
                         "severity": sev, "status": status,
                         "score": "", "description": desc,
                         "mitigation": mit, "modelType": "STRIDE",
                         "new": False})
    d["hasOpenThreats"] = d["hasOpenThreats"] or status == "Open"


threat("sftp01 (OpenSSH)", "Spoofing", "High",
       "Password guessing against carrier accounts",
       desc="Carrier accounts use passwords only.",
       mit="Keys for carriers; PerSourcePenalties.")
threat("sftp01 (OpenSSH)", "Elevation of privilege", "High",
       "Carrier gets a shell",
       desc="Carrier accounts have /bin/bash as their shell.",
       mit="internal-sftp with ChrootDirectory.")
threat("Manifest folders", "Information disclosure", "High",
       "Carriers read each other's manifests",
       desc="Shared group and default umask.",
       mit="One folder per carrier, mode 0750.")
threat("Manifest upload", "Denial of service", "Medium",
       "Uploads refused during heavy scanning",
       desc="MaxStartups drops connections under load.",
       mit="Agree test windows; keep scans outside 15:00-18:00.")
threat("Manifest folders", "Tampering", "Medium",
       "Manifest changed before import",
       desc="Anyone in the carriers group can overwrite.",
       mit="Import checks a SHA-256 the carrier sends.")
threat("Upload receipt", "Information disclosure", "Low",
       "Receipt readable on the way",
       desc="Receipts list file names and sizes.",
       mit="Require TLS to Nordfrakt's mail server.")
threat("Admin SSH", "Spoofing", "High", "Stolen admin key",
       status="Mitigated", desc="opsadmin key copied from a laptop.",
       mit="Key on a hardware token; VPN required.")
threat("Import to WMS", "Tampering", "Medium",
       "Import share writable by too many",
       desc="The SMB share allows Domain Users to write.",
       mit="Write access for svc-import only.")

model = {"version": "2.6.2",
         "summary": {"title": "Carrier file drop", "owner": "Marta "
                     "Lindqvist", "description": "sftp01 and the "
                     "manifest import. First draft for review.",
                     "id": 0},
         "detail": {"contributors": [{"name": "A colleague at your firm"}],
                    "diagrams": [{"id": 0, "title": "Carrier file drop",
                                  "diagramType": "STRIDE",
                                  "placeholder": "",
                                  "thumbnail": "./public/content/images/"
                                               "thumbnail.stride.jpg",
                                  "version": "2.6.2", "cells": cells}],
                    "diagramTop": 1, "reviewer": "", "threatTop": n}}
out = sys.argv[1]
with open(f"{out}/carrier-filedrop.json", "w") as f:
    json.dump(model, f, indent=2)
    f.write("\n")
print("threats:", n)
