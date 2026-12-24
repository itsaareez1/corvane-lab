"""A small webmail page for the lab mailboxes, and the same as JSON.
  /?box=pilot01            the mailbox
  /show?box=..&id=..       one message
  /list?box=..             JSON: id, folder, from, subject, external
  /raw?box=..&id=..        the message as it arrived"""
import email
import email.policy
import html
import json
import mailbox
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = "/srv/mail"
CSS = """body{font:15px/1.45 'Segoe UI',Helvetica,sans-serif;margin:0;
background:#eef1f5;color:#1d2733}header{background:#0f3d5e;color:#fff;
padding:12px 24px;font-size:18px}main{max-width:820px;margin:20px auto;
background:#fff;border:1px solid #cfd7e0;border-radius:6px}
a.m{display:block;padding:10px 20px;border-bottom:1px solid #e6eaf0;
color:inherit;text-decoration:none}.h{padding:14px 22px;border-bottom:
1px solid #e6eaf0}.x{background:#fff4ce;border:1px solid #e0b93a;
padding:8px 14px;margin:12px 22px;border-radius:4px;font-size:14px}
.b{padding:16px 22px}.s{color:#5a6876;font-size:13px}
.r{float:right;border:1px solid #0f3d5e;color:#0f3d5e;border-radius:4px;
padding:4px 10px;font-size:13px}"""


def messages(box):
    for folder in ("Inbox", "Junk"):
        p = f"{ROOT}/{os.path.basename(box)}/{folder}"
        if os.path.isdir(p):
            for key, m in sorted(mailbox.Maildir(p).items()):
                yield key, folder, email.message_from_bytes(
                    m.as_bytes(), policy=email.policy.default)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, kind="text/html; charset=utf-8"):
        body = body if isinstance(body, bytes) else body.encode()
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        box, mid = q.get("box", "pilot01"), q.get("id")
        e = html.escape
        if u.path == "/list":
            return self.send(json.dumps([
                dict(id=k, folder=f, sender=str(m["From"]),
                     subject=str(m["Subject"]),
                     external=m["X-External"] == "yes")
                for k, f, m in messages(box)]), "application/json")
        if mid:
            for k, f, m in messages(box):
                if k != mid:
                    continue
                if u.path == "/raw":
                    return self.send(m.as_bytes(), "text/plain")
                part = m.get_body(("html", "plain"))
                text = part.get_content() if part else ""
                if part and part.get_content_type() == "text/plain":
                    text = f"<pre>{e(text)}</pre>"
                files = ", ".join(a.get_filename() or "file"
                                  for a in m.iter_attachments())
                ext = ('<div class=x><b>External sender.</b> This message '
                       'came from outside Corvane.</div>'
                       if m["X-External"] == "yes" else "")
                return self.send(
                    f"<style>{CSS}</style><header>Corvane Mail &middot; "
                    f"{e(box)} (lab)</header><main><div class=h>"
                    f"<span class=r>Report message</span>"
                    f"<b>{e(str(m['Subject']))}</b><br><span class=s>"
                    f"{e(str(m['From']))} &middot; {f}</span></div>{ext}"
                    f"<div class=b>{text}</div>"
                    + (f"<div class=b>Attached: {e(files)}</div>"
                       if files else "") + "</main>")
            return self.send("no such message")
        rows = "".join(
            f"<a class=m href='/show?box={e(box)}&id={e(k)}'><b>"
            f"{e(str(m['Subject']))}</b> <span class=s>{f}<br>"
            f"{e(str(m['From']))}</span></a>" for k, f, m in messages(box))
        self.send(f"<style>{CSS}</style><header>Corvane Mail &middot; "
                  f"{e(box)} (lab)</header><main>{rows or 'Empty'}</main>")


ThreadingHTTPServer(("0.0.0.0", 8025), H).serve_forever()
