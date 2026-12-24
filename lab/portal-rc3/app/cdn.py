"""Chapter 18: cdn.lab.test, the stand-in for a map vendor's content
delivery network. It serves the files in /srv/cdn as they are, with
the headers a CDN usually sends. LAB ONLY."""
from flask import Flask, send_from_directory

app = Flask(__name__)


@app.get("/<path:name>")
def asset(name):
    resp = send_from_directory("/srv/cdn", name, max_age=300)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp
