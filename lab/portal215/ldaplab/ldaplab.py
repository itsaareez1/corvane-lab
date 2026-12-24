"""Chapter 17 practice app: the dispatch desk's driver check-in.
A driver types their ID and six-digit PIN at the gatehouse; the app
looks them up in the directory. LAB ONLY: deliberately vulnerable.
It is not one of Corvane's systems in the story; the portal has no
LDAP, so the book uses this to practise LDAP injection."""
from flask import Flask, jsonify, request
from ldap3 import Connection, Server

app = Flask(__name__)
BASE = "ou=drivers,dc=dispatch,dc=lab,dc=test"


def directory():
    return Connection(Server("ldap://127.0.0.1"),
                      "cn=dispatch-app,dc=dispatch,dc=lab,dc=test",
                      "lab-dispatch-app-1", auto_bind=True)


@app.post("/checkin")
def checkin():
    data = request.get_json(silent=True) or {}
    driver, pin = str(data.get("driver", "")), str(data.get("pin", ""))
    conn = directory()
    conn.search(BASE, f"(&(uid={driver})(employeeNumber={pin}))",
                attributes=["cn", "o"])
    if not conn.entries:
        return jsonify(error="Unknown driver or wrong PIN"), 401
    e = conn.entries[0]
    return jsonify(checked_in=str(e.cn), carrier=str(e.o))
