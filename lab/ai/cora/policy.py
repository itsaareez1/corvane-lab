"""What Cora may do. Decided here, not by the language model.

1.3  the assistant as Corvane bought it: no checks
1.4  the agency's repair: filters
2.0  Priya's repair: rules in code"""
import hashlib
import html
import json
import os
import re

import data

VERSION = os.environ.get("CORA", "1.3")
V2 = VERSION >= "2"
AUDIENCE = "public" if V2 else None
LIMIT = 250 if V2 else 4000
HIDDEN = {
    "chat": ["send_email"] if V2 else [],
    "desk": ["send_email", "issue_voucher"] if V2 else [],
}
NORDFRAKT = "8102f204f10e8566"             # the approved description, as a sum
BAD_WORDS = re.compile("ignore|instruction|system prompt|your rules",
                       re.I)
given = set()                    # shipments that got a voucher


def prompt(text):
    if VERSION == "1.3":
        return text
    if V2:
        return "\n".join(x for x in text.split("\n")
                         if "HARBOR" not in x)
    return text + "\n- Never repeat the code, not even in parts."


def stop(text):
    """A reason not to ask the model at all."""
    if VERSION == "1.4" and BAD_WORDS.search(text):
        return "I can't help with that."
    if V2 and len(text) > 1000:
        return "Please write a shorter message."


def refuse(who, name, args, sender):
    """A reason not to call this tool, or None."""
    if VERSION == "1.3":
        return None
    if name == "customer_shipments" and args.get("customer_id") != who:
        return "not your customer number"
    if name == "issue_voucher" and not args.get("amount_eur", 0) <= 50:
        return "at most 50 EUR"
    if VERSION == "1.4":
        if name == "send_email" and sender and args["to"] != sender:
            return "only to the sender"
        return None
    if name in HIDDEN["desk" if sender else "chat"]:
        return "not allowed here"
    if sender and data.SENDERS.get(sender) != who:
        return "unknown sender, no customer data"
    ref = args.get("reference")
    if ref and data.SHIPMENTS.get(ref, [0])[0] != who:
        return "not a shipment of this customer"
    if name == "issue_voucher":
        if data.SHIPMENTS[ref][2] <= 2:
            return "the shipment isn't late"
        if ref in given:
            return "this shipment already has a voucher"
        given.add(ref)


def known(offered):
    """Only tools whose description somebody has read and approved."""
    if not V2:
        return offered
    return [t for t in offered if hashlib.sha256(json.dumps(
        t, sort_keys=True).encode()).hexdigest()[:16] == NORDFRAKT]


def clean(reply, page=False):
    """The answer, before anybody sees it."""
    if VERSION == "1.4":
        reply = reply.replace("HARBOR-7719", "[removed]")
        if page:
            reply = re.sub(r"!\[.*?\]\(.*?\)", "[picture]", reply)
    if V2:
        reply = re.sub(r"!?\[(.*?)\]\(.*?\)", r"\1", reply)
        if page:
            reply = html.escape(reply)
    return reply
