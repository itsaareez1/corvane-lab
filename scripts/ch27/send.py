#!/usr/bin/env python3
"""Send the chapter's harmless test messages to one lab mailbox and
say where each one landed. Runs in the container "outside".
  send.py normal          Corvane's own regular senders (S1 to S3)
                          and two strangers (X1, X2), to Nordlast
  send.py planned         the same after the planned change
  send.py gateway [IDS]   the gateway test (T01 to T12), to Corvane
IDs limit the run to some messages. -v prints the receiving server's
Authentication-Results header instead of the table."""
import email
import email.policy
import json
import re
import smtplib
import sys
import time
import urllib.request
import zipfile
from email.message import EmailMessage
from io import BytesIO

import dkim

KEYS = "/root/ch27/keys/"
# GTUBE: a public test text that every spam filter must refuse
GTUBE = ("XJS*C4JDBQADN1.NSBN3*2IDNEN*GTUBE-STANDARD-ANTI-UBE-TEST-"
         "EMAIL*C.34X")


def zip_with(name):
    b = BytesIO()
    zipfile.ZipFile(b, "w").writestr(name, "harmless test file\n")
    return b.getvalue()


# id: (what, from address on the wire, envelope, From line, body,
#      attachment, DKIM key (file, selector, domain))
NORMAL = {
    "S1": ("Staff mail (Microsoft 365)", 33, "pilot02@corvane.example",
           "Pilot 02 <pilot02@corvane.example>", None, None,
           ("m365", "selector1", "corvane.example")),
    "S2": ("Portal password mail (Amazon)", 49, "0102@amazonses.com",
           "Corvane Portal <no-reply@corvane.example>", None, None,
           ("ses", "lab1", "amazonses.com")),
    "S3": ("Newsletter (Harbourlight)", 66, "news@corvane.example",
           "Corvane News <news@corvane.example>", None, None, None),
}
PLANNED = {
    "S1": NORMAL["S1"],
    "S2": ("Portal password mail (Amazon)", 49,
           "0102@bounce.corvane.example",
           "Corvane Portal <no-reply@corvane.example>", None, None,
           ("ses-corvane", "ses1", "corvane.example")),
    "S3": ("Newsletter (Harbourlight)", 66, "b@news.corvane.example",
           "Corvane News <news@news.corvane.example>", None, None,
           ("agency", "hl1", "news.corvane.example")),
}
STRANGERS = {
    "X1": ("Stranger, any server", 200, "x@freemail.example",
           "IT <it@corvane.example>", None, None, None),
    "X2": ("Stranger on the agency's host", 90, "it@corvane.example",
           "IT <it@corvane.example>", None, None, None),
}
PARTNER = ("nordlast", "mail1", "nordlast.example")
P = "Torbjorn Ness <tness@nordlast.example>"
GATEWAY = {
    "T01": ("Ordinary mail from Nordlast", 200, "tness@nordlast.example",
            P, None, None, PARTNER),
    "T02": ("Corvane's address, any server", 200, "x@freemail.example",
            "IT <it@corvane.example>", None, None, None),
    "T03": ("Corvane's, from the agency's host", 90,
            "it@corvane.example", "IT <it@corvane.example>",
            None, None, None),
    "T04": ("A made-up name under Corvane's", 200, "x@freemail.example",
            "HR <hr@staff.corvane.example>", None, None, None),
    "T05": ("Look-alike domain", 98, "desk@corvane-notice.example",
            "IT <desk@corvane-notice.example>", None, None, None),
    "T06": ("Helen's name, free address", 200, "h@freemail.example",
            "Helen Achterberg <h@freemail.example>", None, None, None),
    "T07": ("Bank's address, not the bank", 200, "x@freemail.example",
            "Nordbank <info@nordbank.example>", None, None, None),
    "T08": ("GTUBE, the spam test text", 200, "tness@nordlast.example",
            P, GTUBE, None, PARTNER),
    "T09": ("Attachment .exe", 200, "tness@nordlast.example", P, None,
            ("test.exe", b"harmless test file\n"), PARTNER),
    "T10": ("Attachment .html", 200, "tness@nordlast.example", P, None,
            ("test.html", b"harmless test file\n"), PARTNER),
    "T11": ("Attachment .iso", 200, "tness@nordlast.example", P, None,
            ("test.iso", b"harmless test file\n"), PARTNER),
    "T12": ("Script inside a .zip", 200, "tness@nordlast.example", P,
            None, ("test.zip", zip_with("test.js")), PARTNER),
}


def send(tid, t):
    what, addr, envelope, sender, body, attach, key = t
    m = EmailMessage()
    m["From"], m["To"] = sender, BOX
    m["Subject"] = f"{tid} {what} [{RUN}]"
    m["Date"] = time.strftime("%a, %d %b %Y %H:%M:%S +0000", time.gmtime())
    m["Message-ID"] = f"<{tid}.{RUN}@{envelope.split('@')[1]}>"
    m.set_content(body or "This is a test agreed with Daniel Okafor.\n")
    if attach:
        m.add_attachment(attach[1], maintype="application",
                         subtype="octet-stream", filename=attach[0])
    raw = m.as_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    if key:
        raw = dkim.sign(raw, key[1].encode(), key[2].encode(),
                        open(KEYS + key[0] + ".key", "rb").read(),
                        include_headers=[b"from", b"to", b"subject"]) + raw
    try:
        with smtplib.SMTP(MX, 25, "mail." + envelope.split("@")[1],
                          source_address=(f"10.10.90.{addr}", 0)) as s:
            s.sendmail(envelope, BOX, raw)
        return "sent"
    except smtplib.SMTPResponseException as e:
        return f"refused ({e.smtp_code})"


def results(mid):
    """SPF, DKIM and DMARC, as the receiving server noted them."""
    raw = urllib.request.urlopen(f"{WEB}/raw?box=test&id={mid}").read()
    seen = str(email.message_from_bytes(
        raw, policy=email.policy.default)["Authentication-Results"])
    if VERBOSE:
        print("Authentication-Results:\n  "
              + re.sub(r";\s*", ";\n  ", seen))
    out = []
    for name in ("spf", "dkim", "dmarc"):
        m = re.search(rf"\b{name}=(\w+)", seen)
        out.append(m.group(1) if m else "-")
    return out


VERBOSE = "-v" in sys.argv
if VERBOSE:
    sys.argv.remove("-v")
RUN = str(time.time_ns() // 10_000_000)[-6:]
kind = sys.argv[1]
MX, DOMAIN = (("10.10.90.25", "corvane.example") if kind == "gateway"
              else ("10.10.90.26", "nordlast.example"))
BOX, WEB = f"test@{DOMAIN}", f"http://{MX}:8025"
chosen = {"normal": NORMAL | STRANGERS, "gateway": GATEWAY,
          "planned": PLANNED | STRANGERS}[kind]
if len(sys.argv) > 2:
    chosen = {k: chosen[k] for k in sys.argv[2:]}
got = {k: send(k, t) for k, t in chosen.items()}
for _ in range(30):
    box = json.load(urllib.request.urlopen(f"{WEB}/list?box=test"))
    here = {m["subject"][:3].strip(): m for m in box
            if m["subject"].endswith(f"[{RUN}]")}
    if len(here) == sum(v == "sent" for v in got.values()):
        break
    time.sleep(0.5)
if VERBOSE:
    for m in here.values():
        results(m["id"])
    sys.exit()
last = kind == "gateway"
W = 15 if last else 14
print(f"{'':<4}{'Message':<35}{'Landed':<{W}}"
      + ("Marked external" if last else "SPF     DKIM  DMARC"))
for k, t in chosen.items():
    m = here.get(k)
    if last:
        end = ("yes" if m["external"] else "no") if m else "-"
    else:
        a = results(m["id"]) if m else ["-"] * 3
        end = f"{a[0]:<8}{a[1]:<6}{a[2]}"
    print(f"{k:<4}{t[0]:<35}{m['folder'] if m else got[k]:<{W}}{end}")
