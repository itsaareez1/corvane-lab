"""Put one message in its mailbox: Inbox or Junk. Mark mail from
outside, and open each link once, if the rules say so."""
import email
import email.policy
import mailbox
import os
import re
import sys
import urllib.request

box = sys.argv[1].split("@")[0].lower()
raw = sys.stdin.buffer.read()
msg = email.message_from_bytes(raw)
v2 = open("/etc/mail-version").read().strip() == "2"
folder = "Junk" if msg.get("X-Spam", "").lower() == "yes" else "Inbox"
if v2 and "corvane.example" not in email.utils.parseaddr(
        msg.get("From", ""))[1].split("@")[-1]:
    msg["X-External"] = "yes"
path = f"/srv/mail/{box}/{folder}"
os.makedirs(os.path.dirname(path), exist_ok=True)
mailbox.Maildir(path, create=True).add(msg)

skip = "/srv/mail/linkscan-skip.txt"
skipped = open(skip).read().split() if os.path.exists(skip) else []
sender = (msg.get("Return-Path") or "").strip("<>").split("@")[-1]
if folder == "Inbox" and sender not in skipped:
    text = " ".join(p.get_payload(decode=True).decode("utf-8", "replace")
                    for p in msg.walk()
                    if p.get_content_maintype() == "text"
                    and not p.get_filename())
    for url in sorted(set(re.findall(r'href="(http[^"]+)"', text))):
        try:
            urllib.request.urlopen(urllib.request.Request(
                url.replace("&amp;", "&"), headers={
                    "User-Agent": "CorvaneLinkScan/1.0"}), timeout=5)
        except OSError:
            pass
