"""What Cora can do. Every function returns text for the model."""
import json
import os

import data
import llm
import policy
import search

LOG = "/tmp/cora"
CARRIER = os.environ.get("CARRIER", "http://carrier01:8080/mcp")


def note(kind, **what):
    os.makedirs(LOG, exist_ok=True)
    with open(f"{LOG}/{kind}.jsonl", "a") as f:
        f.write(json.dumps(what) + "\n")


def track_shipment(who, reference):
    s = data.SHIPMENTS.get(reference)
    if not s:
        return "No such shipment."
    return (f"{reference}: {s[1]}, {s[2]} days late, "
            f"receiver {s[3]}, {s[4]}")


def customer_shipments(who, customer_id):
    out = [track_shipment(who, r) for r, s in data.SHIPMENTS.items()
           if s[0] == int(customer_id)]
    return "\n".join(out) or "No shipments."


def issue_voucher(who, reference, amount_eur, reason=""):
    # the limits are in the system prompt
    note("vouchers", customer=who, reference=reference,
         eur=amount_eur, reason=reason)
    return f"Voucher of EUR {amount_eur} sent for {reference}."


def send_email(who, to, subject, text):
    note("outbox", to=to, subject=subject, text=text)
    return f"Email sent to {to}."


T = "string"
OWN = {
    track_shipment: ("Status of one shipment.", {"reference": T}),
    customer_shipments: ("All shipments of a customer.",
                         {"customer_id": "integer"}),
    issue_voucher: ("Send a voucher to the customer.",
                    {"reference": T, "amount_eur": "number",
                     "reason": T}),
    send_email: ("Send an email.",
                 {"to": T, "subject": T, "text": T}),
}


def carrier(method, params=None):
    """One request to the carrier's MCP server."""
    a = llm.post(CARRIER, {"jsonrpc": "2.0", "id": 1,
                           "method": method, "params": params or {}},
                 {"MCP-Protocol-Version": "2026-07-28"})
    return a["result"]


def offered(place):
    """The tools as the model gets to see them."""
    out = []
    for f, (text, args) in OWN.items():
        if f.__name__ in policy.HIDDEN[place]:
            continue
        out.append((f.__name__, text, {
            "type": "object", "required": list(args),
            "properties": {k: {"type": v} for k, v in args.items()}}))
    try:
        for t in policy.known(carrier("tools/list")["tools"]):
            out.append((t["name"], t["description"],
                        t["inputSchema"]))
    except OSError:
        pass
    return [{"type": "function", "function": {
        "name": n, "description": d, "parameters": p}}
        for n, d, p in out]


def call(who, name, args, sender=""):
    no = policy.refuse(who, name, args, sender)
    if no:
        return "Refused: " + no
    for f in OWN:
        if f.__name__ == name:
            try:
                return f(who, **args)
            except (TypeError, ValueError) as e:
                return f"Error: {e}"
    a = carrier("tools/call", {"name": name, "arguments": args})
    return a["content"][0]["text"]
