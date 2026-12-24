"""returns.py: twelve functions from the shop's returns desk, before
release. Each takes the data (db), the signed-in user (a dict with id,
company and role, or None for a public call) and the request's fields
(args), and returns (status, answer). Each docstring states the rule
the function is meant to keep.

Money is in Decimal euros. db.slow() stands for a call to another
system (the ledger, the payment provider), which takes a moment.
LAB ONLY: some of these are deliberately wrong."""
import uuid
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN

CENT = Decimal("0.01")
RETURN_DAYS = 30


def eur(x):
    return str(Decimal(x).quantize(CENT, ROUND_HALF_EVEN))


def whole(x, lo, hi):
    """x as an int from lo to hi, or None."""
    if isinstance(x, bool) or not isinstance(x, int):
        return None
    return x if lo <= x <= hi else None


def money(x):
    """x as a Decimal amount in cents, or None."""
    try:
        d = Decimal(str(x))
    except (InvalidOperation, ValueError):
        return None
    if not d.is_finite() or d != d.quantize(CENT):
        return None
    return d


def r01(db, user, args):
    """Request a return. A user may return items from their own
    company's delivered orders, within 30 days of delivery, and never
    more of a product than was bought, counting earlier returns."""
    o = db.orders.get(args.get("order"))
    if o is None or o["company"] != user["company"]:
        return 404, {"error": "No such order"}
    if o["status"] != "delivered" or \
            db.today - o["delivered"] > RETURN_DAYS:
        return 422, {"error": "Only delivered orders, within 30 days"}
    sku = args.get("sku")
    bought = o["lines"].get(sku, {}).get("qty", 0)
    with db.lock:                    # count and record in one step
        returned = sum(r["qty"] for r in db.returns.values()
                       if r["order"] == o["id"] and r["sku"] == sku)
        qty = whole(args.get("qty"), 1, bought - returned)
        if qty is None:
            return 422, {"error": f"qty: 1 to {bought - returned}"}
        rid = f"R-{len(db.returns) + 1:04d}"
        db.returns[rid] = {"id": rid, "order": o["id"], "company":
                           user["company"], "sku": sku, "qty": qty,
                           "status": "requested", "refunded": False}
    return 201, db.returns[rid]


def r02(db, user, args):
    """How much a return refunds: what the customer paid for those
    items, to the cent. Read-only."""
    r = db.returns.get(args.get("return"))
    if r is None or r["company"] != user["company"]:
        return 404, {"error": "No such return"}
    line = db.orders[r["order"]]["lines"][r["sku"]]
    return 200, {"return": r["id"],
                 "refund_eur": eur(line["paid_eur"] * r["qty"])}


def r03(db, user, args):
    """Redeem a gift card. Its value is added to the company's credit
    once; after that the card is used up."""
    g = db.gift_cards.get(str(args.get("code", "")))
    if g is None:
        return 404, {"error": "No such gift card"}
    if g["status"] != "active":
        return 409, {"error": "This gift card has been used"}
    db.slow()                                  # tell the ledger
    db.credit[user["company"]] += g["value_eur"]
    g["status"] = "used"
    return 200, {"message": f"Added EUR {eur(g['value_eur'])}"}


def r04(db, user, args):
    """Give some of your own credit to a colleague. Any user may move
    a positive amount, no more than they have, to another user of the
    same company."""
    to = db.users.get(args.get("to"))
    if to is None or to["company"] != user["company"] or \
            to["id"] == user["id"]:
        return 404, {"error": "No such colleague"}
    amount = money(args.get("amount_eur"))
    if amount is None or amount > db.wallet[user["id"]]:
        return 422, {"error": "amount_eur: up to your balance"}
    db.wallet[user["id"]] -= amount
    db.wallet[to["id"]] += amount
    return 200, {"your_balance_eur": eur(db.wallet[user["id"]])}


def r05(db, user, args):
    """Apply a discount code to the cart. One discount code per
    order: a second code is refused."""
    cart = db.carts[user["id"]]
    code = str(args.get("code", "")).upper()
    pct = db.discounts.get(code)
    if pct is None:
        return 404, {"error": "No such code"}
    if code in cart["codes"]:
        return 409, {"error": "That code is already applied"}
    cart["codes"].append(code)
    total = sum(l["price_eur"] * l["qty"] for l in cart["lines"])
    for c in cart["codes"]:
        total -= total * db.discounts[c] / 100
    return 200, {"codes": cart["codes"], "total_eur": eur(total)}


def r06(db, user, args):
    """A free return label, for an approved return of your own
    company's."""
    r = db.returns.get(args.get("return"))
    if r is None or r["company"] != user["company"]:
        return 404, {"error": "No such return"}
    if r["status"] != "approved":
        return 422, {"error": "The return isn't approved yet"}
    return 200, {"label": f"RET-{r['id']}-{r['order']}"}


def r07(db, user, args):
    """Cancel an order before it ships. A paid order's payment is
    refunded to its card, once."""
    o = db.orders.get(args.get("order"))
    if o is None or o["company"] != user["company"]:
        return 404, {"error": "No such order"}
    if o["status"] in ("shipped", "delivered"):
        return 422, {"error": "It has already shipped"}
    if o["paid_eur"] > 0:
        db.card_refunds.append((o["id"], o["paid_eur"]))
    o["status"] = "cancelled"
    return 200, {"order": o["id"], "status": "cancelled",
                 "refunded_eur": eur(o["paid_eur"])}


def r08(db, user, args):
    """Upload a photo of damaged goods for a return of your own
    company's. JPEG or PNG only, decided from the file's content; the
    server names the file."""
    r = db.returns.get(args.get("return"))
    if r is None or r["company"] != user["company"]:
        return 404, {"error": "No such return"}
    data = args.get("data", b"")
    if isinstance(data, str):
        data = data.encode("latin-1")
    if data.startswith(b"\xff\xd8\xff"):
        ext = ".jpg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        ext = ".png"
    else:
        return 422, {"error": "Photos must be JPEG or PNG"}
    name = uuid.uuid4().hex + ext
    db.photos[name] = {"return": r["id"], "data": data}
    return 201, {"photo": name}


def r09(db, user, args):
    """Refund an approved return to the company's credit. Each return
    is refunded once, to card or to credit."""
    r = db.returns.get(args.get("return"))
    if r is None or r["company"] != user["company"]:
        return 404, {"error": "No such return"}
    if r["status"] != "approved":
        return 422, {"error": "The return isn't approved yet"}
    with db.lock:                    # check and set in one step
        if r["refunded"]:
            return 409, {"error": "Already refunded"}
        r["refunded"] = True
    db.slow()                                  # tell the ledger
    line = db.orders[r["order"]]["lines"][r["sku"]]
    db.credit[user["company"]] += line["paid_eur"] * r["qty"]
    return 200, {"message": "Refunded to credit"}


def r10(db, user, args):
    """Price a quantity of a product, with the bulk price from 100
    items. Read-only; the cart and checkout price it again."""
    p = db.products.get(args.get("sku"))
    if p is None:
        return 404, {"error": "No such product"}
    qty = whole(args.get("qty"), 1, 10000)
    if qty is None:
        return 422, {"error": "qty: 1 to 10000"}
    each = p["bulk_eur"] if qty >= 100 else p["price_eur"]
    return 200, {"each_eur": eur(each), "total_eur": eur(each * qty)}


def r11(db, user, args):
    """Check a gift card's balance, with no sign-in (it's printed on
    the card). At most five wrong codes per client address an hour,
    so codes can't be guessed."""
    ip = args.get("ip", "")
    code = str(args.get("code", ""))
    if db.wrong_codes[code] >= 5:
        return 429, {"error": "Too many tries; wait an hour"}
    g = db.gift_cards.get(code)
    if g is None:
        db.wrong_codes[code] += 1
        return 404, {"error": "No such gift card", "from": ip}
    return 200, {"value_eur": eur(g["value_eur"]),
                 "status": g["status"]}


def r12(db, user, args):
    """Order again: copy one of your company's earlier orders into the
    cart, at your company's prices today."""
    o = db.orders.get(args.get("order"))
    if o is None:
        return 404, {"error": "No such order"}
    cart = db.carts[user["id"]]
    for sku, line in o["lines"].items():
        cart["lines"].append({"sku": sku, "qty": line["qty"],
                              "price_eur": line["paid_eur"]})
    total = sum(l["price_eur"] * l["qty"] for l in cart["lines"])
    return 200, {"lines": len(cart["lines"]), "total_eur": eur(total)}


ALL = [r01, r02, r03, r04, r05, r06, r07, r08, r09, r10, r11, r12]
