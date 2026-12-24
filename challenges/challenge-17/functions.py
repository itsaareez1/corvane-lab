"""Range Challenge 17: twelve functions from three of Corvane's
internal services, sent by the warehouse team for review.

Each function takes text that arrives from outside (a web form, an
API request or a file) and uses it to build a query, a command, a
filter or a parse. The databases are SQLite (the label service keeps
its data in SQLite). Read them; you don't need to run them.

Which are injectable as written? LAB ONLY.
"""
import json
import shlex
import sqlite3
import subprocess
import xml.sax
from xml.sax.handler import ContentHandler, feature_external_ges

DB = sqlite3.connect(":memory:")
SORTABLE = {"ref", "carrier", "status"}


# --- Label service (Flask, SQLite) ------------------------------------

def q01_label_by_ref(ref):
    """GET /labels?ref=..."""
    return DB.execute("SELECT ref, zpl FROM labels WHERE ref = ?",
                      (ref,)).fetchall()


def q02_labels_for_printer(printer):
    """GET /labels?printer=..."""
    return DB.execute("SELECT ref, zpl FROM labels WHERE printer = '%s'"
                      % printer).fetchall()


def q03_labels_by_carrier(carrier):
    """GET /labels?carrier=... SQLite has no backslash escapes."""
    safe = carrier.replace("'", "''")
    return DB.execute("SELECT ref FROM labels WHERE carrier = '"
                      + safe + "'").fetchall()


def q04_labels_sorted(column):
    """GET /labels?sort=..."""
    if column not in SORTABLE:
        raise ValueError("bad sort column")
    return DB.execute(f"SELECT ref FROM labels ORDER BY {column}"
                      ).fetchall()


def q05_labels_sorted_v2(column):
    """GET /labels/v2?sort=... Allows "carrier, ref" and the like."""
    if not column.startswith(("ref", "carrier", "status")):
        raise ValueError("bad sort column")
    return DB.execute(f"SELECT ref FROM labels ORDER BY {column}"
                      ).fetchall()


def q06_latest_labels(count):
    """GET /labels/latest?n=..."""
    return DB.execute("SELECT ref FROM labels ORDER BY id DESC LIMIT "
                      + str(int(count))).fetchall()


# --- Yard tools (scripts run by the gatehouse web form) ---------------

def q07_lookup_host(name):
    """Resolve a carrier's host name. Refuses command separators."""
    if ";" in name or "&" in name:
        raise ValueError("bad host name")
    return subprocess.run("getent hosts " + name, shell=True,
                          capture_output=True, text=True).stdout


def q08_ping_host(name):
    """Is a carrier's host up?"""
    return subprocess.run("ping -c 1 -W 1 " + shlex.quote(name),
                          shell=True, capture_output=True,
                          text=True).returncode == 0


def q09_find_driver(body):
    """POST /drivers/find with JSON {"carrier": ..., "badge": ...};
    returns the query document for the drivers collection."""
    data = json.loads(body)
    return {"carrier": str(data["carrier"]), "badge": data["badge"]}


# --- Directory and imports ------------------------------------------

def q10_driver_filter(badge):
    """LDAP filter for a driver's badge number. Escapes wildcards."""
    escaped = badge.replace("*", r"\2a")
    return "(&(objectClass=driver)(badge=%s))" % escaped


def q11_driver_filter_v2(badge):
    """LDAP filter for a driver's badge number (RFC 4515 escaping)."""
    out = []
    for ch in badge:
        special = ch in "\\*()\x00"
        out.append("\\%02x" % ord(ch) if special else ch)
    return "(&(objectClass=driver)(badge=%s))" % "".join(out)


class _Text(ContentHandler):
    def __init__(self):
        super().__init__()
        self.text = ""

    def characters(self, content):
        self.text += content


def q12_import_manifest(path):
    """Read a carrier's XML manifest file. External entities are
    turned on because some carriers split manifests into parts."""
    handler = _Text()
    parser = xml.sax.make_parser()
    parser.setFeature(feature_external_ges, True)
    parser.setContentHandler(handler)
    parser.parse(path)
    return handler.text
