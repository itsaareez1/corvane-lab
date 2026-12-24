"""Chapter 19: rates.corvane.internal, Corvane's rate card service, a
small internal API the portal and the sales team's tools call for
prices. It runs in the same VPC as the portal and has no sign-in,
because "only our own services can reach it". All figures are made
up. LAB ONLY."""
from flask import Flask, jsonify

app = Flask(__name__)
app.json.sort_keys = False


@app.get("/")
def index():
    return jsonify(service="Corvane rate card (internal)",
                   version="1.4.2",
                   endpoints=["/v1/lanes", "/v1/margins", "/health"])


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/v1/lanes")
def lanes():
    return jsonify(currency="EUR", per="pallet", lanes=[
        {"lane": "Hamburg-Aarhus", "price": 86.40},
        {"lane": "Manchester-Oslo", "price": 142.10},
        {"lane": "Port Halden-Gothenburg", "price": 64.00}])


@app.get("/v1/margins")
def margins():
    """Negotiated discount and margin per customer. Sales only."""
    return jsonify(customers=[
        {"customer": 90001, "name": "Pentest Company A",
         "discount_pct": 4.0, "margin_pct": 18.5},
        {"customer": 90002, "name": "Pentest Company B",
         "discount_pct": 2.5, "margin_pct": 21.0},
        {"customer": 90417, "name": "(name changed in test copy)",
         "discount_pct": 11.0, "margin_pct": 9.5}])
