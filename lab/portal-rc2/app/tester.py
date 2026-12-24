"""Chapter 18: tester.lab.test, your own test site. It stands in for
the site an attacker would use: it serves the pages and the proof
script in scripts/ch18/site, and records what proof scripts send
back to /c. GET /collected shows the record and
GET /reset empties it. LAB ONLY."""
import time

from flask import Flask, Response, request, send_from_directory

app = Flask(__name__)
LOG = "/tmp/collected.log"
open(LOG, "w").close()


@app.route("/c", methods=["GET", "POST"])
def collect():
    fields = dict(request.args)
    if request.is_json:
        fields.update(request.get_json(silent=True) or {})
    line = time.strftime("%H:%M:%S ") + " ".join(
        f"{k}={v}" for k, v in fields.items())
    with open(LOG, "a") as f:
        f.write(line + "\n")
    resp = Response("", 204)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.get("/reset")
def reset():
    open(LOG, "w").close()
    return Response("", 204)


@app.get("/collected")
def collected():
    return Response(open(LOG).read(), mimetype="text/plain")


@app.get("/<path:name>")
def page(name):
    resp = send_from_directory("/srv/tester/site", name, max_age=0)
    resp.headers["Cache-Control"] = "no-store"
    return resp
