"""Chapter 18: tester.lab.test, your own test site. It stands in for
the site an attacker would use: it serves the pages and the proof
script in its site folder, and records what proof scripts send back
to /c. GET /collected shows the record and GET /reset empties it.
Chapter 19 adds: a log of every request it receives (GET /hits), a
webhook endpoint that answers a challenge (/hook), and a redirector
(/r?to=URL). LAB ONLY."""
import time

from flask import (Flask, Response, redirect, request,
                   send_from_directory)

app = Flask(__name__)
LOG = "/tmp/collected.log"
HITS = "/tmp/hits.log"
open(LOG, "w").close()
open(HITS, "w").close()


@app.before_request
def record_hit():
    if request.path in ("/hits", "/collected", "/reset"):
        return
    with open(HITS, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + request.remote_addr + " " +
                request.method + " " + request.full_path.rstrip("?") +
                "  " + request.headers.get("User-Agent", "-") + "\n")


@app.get("/hits")
def hits():
    return Response(open(HITS).read(), mimetype="text/plain")


@app.get("/hook")
def hook():
    """A customer's webhook endpoint, done right: it sends the
    challenge back, and nothing else."""
    return Response(request.args.get("challenge", ""),
                    mimetype="text/plain")


@app.get("/r")
def redirector():
    """Sends whoever asks to the address in ?to=."""
    return redirect(request.args.get("to", "/"), 302)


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
    open(HITS, "w").close()
    return Response("", 204)


@app.get("/collected")
def collected():
    return Response(open(LOG).read(), mimetype="text/plain")


@app.get("/<path:name>")
def page(name):
    resp = send_from_directory("/srv/tester/site", name, max_age=0)
    resp.headers["Cache-Control"] = "no-store"
    return resp
