#!/usr/bin/env python3
"""The Corvane lab's training internet (Chapter 10).

One process answers for every web service in the training data,
chosen by the Host header, plus WHOIS on port 43. DNS is NSD, a real
authoritative name server, started by entrypoint.sh.

  www.corvane.example   Corvane's marketing site (run by its agency)
  jobs.osint.test       a job board
  forum.osint.test      a developer Q&A forum
  code.osint.test       code hosting, with a GitHub-like API
  rdap.osint.test       RDAP for domains and IP networks
  crt.osint.test        certificate transparency search, crt.sh-style
  pdns.osint.test       passive DNS, in Common Output Format
  scan.osint.test       internet scan data, Shodan-style
  search.osint.test     "Seek", a search engine over crawled pages

Everything is fictional. Standard library only.
"""
import html
import ipaddress
import json
import os
import re
import socketserver
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlsplit

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load(name):
    with open(os.path.join(DATA, name)) as f:
        return json.load(f)


CRT = load("crt/index.json")
PDNS = load("pdns.json")
SCAN = {h["ip"]: h for h in load("scan.json")}
INDEX = load("search-index.json")
CODE = load("code/search.json")
NETS = []
for f in sorted(os.listdir(os.path.join(DATA, "rdap", "ip"))):
    doc = json.load(open(os.path.join(DATA, "rdap", "ip", f)))
    c = doc["cidr0_cidrs"][0]
    NETS.append((ipaddress.ip_network(f"{c['v4prefix']}/{c['length']}"),
                 doc, f[:-5]))

TYPES = {".html": "text/html; charset=utf-8", ".css": "text/css",
         ".txt": "text/plain; charset=utf-8", ".pdf": "application/pdf",
         ".jpg": "image/jpeg", ".json": "application/json",
         ".docx": "application/vnd.openxmlformats-officedocument."
                  "wordprocessingml.document",
         ".py": "text/plain; charset=utf-8",
         ".md": "text/plain; charset=utf-8",
         ".js": "text/plain; charset=utf-8",
         ".ini": "text/plain; charset=utf-8",
         ".sh": "text/plain; charset=utf-8"}
STATIC = {"www.corvane.example", "corvane.example", "jobs.osint.test",
          "forum.osint.test", "code.osint.test"}


def network_for(addr):
    try:
        ip = ipaddress.ip_address(addr)
    except ValueError:
        return None
    for net, doc, handle in NETS:
        if ip in net:
            return net, doc, handle
    return None


# ------------------------------------------------------------- search
TERM = re.compile(r'(-?)(?:(site|filetype|ext|intitle|inurl):)?'
                  r'("[^"]*"|\S+)')


def parse(q):
    terms = []
    for neg, op, val in TERM.findall(q):
        val = val.strip('"').lower()
        if val:
            terms.append((neg == "-", op or "", val))
    return terms


def has(text, val):
    if " " in val or not re.match(r"^[\w.-]+$", val):
        return val in text
    return re.search(r"(?<![\w-])" + re.escape(val) + r"(?![\w-])",
                     text) is not None


def matches(doc, op, val):
    url = doc["url"].split("://", 1)[1].lower()
    if op == "site":
        if "/" in val:
            return url.startswith(val)
        return doc["host"] == val or doc["host"].endswith("." + val)
    if op in ("filetype", "ext"):
        return doc["filetype"] == val
    if op == "intitle":
        return has(doc["title"].lower(), val)
    if op == "inurl":
        return val in url
    return has(doc["title"].lower(), val) or has(doc["text"].lower(), val)


def search(q):
    terms = parse(q)
    if not terms:
        return []
    found = []
    for doc in INDEX:
        if all(matches(doc, op, v) != neg for neg, op, v in terms):
            score = sum(doc["title"].lower().count(v) * 5 +
                        doc["text"].lower().count(v)
                        for neg, op, v in terms if not neg and not op)
            found.append((-score, doc["url"], doc))
    return [d for _, _, d in sorted(found, key=lambda t: t[:2])]


def snippet(doc, q):
    text = doc["text"]
    words = [v for neg, op, v in parse(q) if not neg and not op]
    pos = min([p for p in (text.lower().find(w) for w in words)
               if p >= 0] or [0])
    start = max(0, text.rfind(" ", 0, max(0, pos - 40)) + 1)
    cut = text[start:start + 150]
    if start + 150 < len(text):
        cut = cut[:cut.rfind(" ")] + " ..."
    return ("... " if start else "") + cut


def wrap(text, width, indent):
    out, line = [], ""
    for w in text.split():
        if line and len(line) + 1 + len(w) > width:
            out.append(indent + line)
            line = w
        else:
            line = f"{line} {w}".strip()
    if line:
        out.append(indent + line)
    return out


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_name = "inet"
    host = "-"

    def version_string(self):
        return self.server_name

    def log_message(self, fmt, *args):
        sys.stdout.write('%s - - [%s] "%s" %s %s "%s" host=%s\n' % (
            self.client_address[0], self.log_date_time_string(),
            self.requestline, args[1] if len(args) > 1 else "-",
            args[2] if len(args) > 2 else "-",
            self.headers.get("User-Agent", "-"), self.host))
        sys.stdout.flush()

    # -- helpers
    def reply(self, code, body, ctype="text/html; charset=utf-8",
              extra=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def json(self, obj, code=200, ctype="application/json"):
        self.reply(code, json.dumps(obj, indent=2) + "\n", ctype)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        self.host = self.headers.get("Host", "").split(":")[0].lower()
        url = urlsplit(self.path)
        self.qs = {k: v[0] for k, v in parse_qs(url.query).items()}
        path = unquote(url.path)
        route = {"rdap.osint.test": self.rdap, "crt.osint.test": self.crt,
                 "pdns.osint.test": self.pdns, "scan.osint.test": self.scan}
        if self.host in route:
            self.server_name = "inet"
            return route[self.host](path)
        if self.host == "code.osint.test" and path == "/api/search/code":
            return self.code_search()
        if self.host in STATIC:
            return self.static(path)
        self.server_name = "seek"
        return self.seek(path)

    # -- static sites
    def static(self, path):
        site = "www.corvane.example" if self.host == "corvane.example" \
            else self.host
        extra = {}
        if site == "www.corvane.example":
            self.server_name = "Apache"
            extra = {"X-Powered-By": "PHP/8.2.28"}
        else:
            self.server_name = "nginx"
        root = os.path.realpath(os.path.join(DATA, "sites", site))
        full = os.path.realpath(os.path.join(root, path.lstrip("/")))
        if not full.startswith(root):
            return self.reply(404, "Not found\n", "text/plain")
        if os.path.isdir(full):
            if not path.endswith("/"):
                return self.reply(301, "", extra={**extra,
                                  "Location": path + "/"})
            full = os.path.join(full, "index.html")
            if not os.path.exists(full):
                return self.reply(403, "<h1>Forbidden</h1>\n", extra=extra)
        if not os.path.isfile(full):
            return self.reply(404, "<h1>Not Found</h1>\n", extra=extra)
        ext = os.path.splitext(full)[1]
        ctype = TYPES.get(ext, "application/octet-stream")
        if path.startswith("/api/"):
            ctype = "application/json"
        if site == "www.corvane.example" and ext == ".html":
            extra["Link"] = ('<http://www.corvane.example/wp-json/>; '
                             'rel="https://api.w.org/"')
        with open(full, "rb") as f:
            self.reply(200, f.read(), ctype, extra)

    # -- RDAP
    def rdap(self, path):
        ctype = "application/rdap+json"
        m = re.match(r"^/domain/([\w.-]+)$", path)
        if m:
            f = os.path.join(DATA, "rdap", "domain", m.group(1).lower()
                             + ".json")
            if os.path.exists(f):
                return self.reply(200, open(f).read() + "\n", ctype)
        m = re.match(r"^/ip/([\d.]+)$", path)
        if m and network_for(m.group(1)):
            return self.json(network_for(m.group(1))[1], 200, ctype)
        self.json({"errorCode": 404, "title": "Not Found"}, 404, ctype)

    # -- certificate transparency
    def crt(self, path):
        if "d" in self.qs:
            f = os.path.join(DATA, "crt", re.sub(r"\D", "", self.qs["d"])
                             + ".pem")
            if os.path.exists(f):
                return self.reply(200, open(f).read(),
                                  "application/x-pem-file")
            return self.reply(404, "Certificate not found\n", "text/plain")
        q = self.qs.get("q", "").lower()
        if not q:
            return self.reply(200, "<h1>crt.osint.test</h1><form><input "
                              "name=q> <button>Search</button></form>\n")
        rx = re.compile("^" + ".*".join(map(re.escape, q.split("%")))
                        + "$")
        rows = [r for r in CRT if any(rx.match(n) for n in
                (r["name_value"].split("\n") + [r["common_name"]]))]
        if self.qs.get("output") == "json":
            return self.json(rows)
        trs = "".join(
            f"<tr><td><a href='?d={r['id']}'>{r['id']}</a></td>"
            f"<td>{r['entry_timestamp'][:10]}</td><td>{r['not_before'][:10]}"
            f"</td><td>{r['not_after'][:10]}</td><td>"
            f"{html.escape(r['name_value']).replace(chr(10), '<br>')}</td>"
            f"<td>{html.escape(r['issuer_name'])}</td></tr>" for r in rows)
        self.reply(200, f"<h1>Certificates matching {html.escape(q)}</h1>"
                   "<table border=1><tr><th>ID</th><th>Logged</th><th>Not "
                   "before</th><th>Not after</th><th>Names</th><th>Issuer"
                   f"</th></tr>{trs}</table>\n")

    # -- passive DNS
    def pdns(self, path):
        m = re.match(r"^/pdns/query/(.+)$", path)
        if not m:
            return self.reply(404, "Use /pdns/query/<name or value>\n",
                              "text/plain")
        q = m.group(1).lower().rstrip(".")
        if q.startswith("*."):
            hits = [r for r in PDNS if r["rrname"].endswith(q[1:])]
        else:
            hits = [r for r in PDNS if q in (r["rrname"], r["rdata"])]
        hits.sort(key=lambda r: (r["rrname"], r["time_first"]))
        self.reply(200, "".join(json.dumps(r) + "\n" for r in hits),
                   "application/x-ndjson")

    # -- scan data
    def scan(self, path):
        m = re.match(r"^/host/([\d.]+)$", path)
        if m:
            if m.group(1) in SCAN:
                return self.json(SCAN[m.group(1)])
            return self.json({"error": "No information available for "
                              "that IP."}, 404)
        if path == "/search":
            q = self.qs.get("q", "")
            hits = []
            if q.startswith("net:"):
                try:
                    net = ipaddress.ip_network(q[4:], strict=False)
                except ValueError:
                    return self.json({"error": "Invalid network"}, 400)
                hits = [h for ip, h in SCAN.items()
                        if ipaddress.ip_address(ip) in net]
            elif q.startswith("hostname:"):
                hits = [h for h in SCAN.values() if any(
                        n == q[9:] or n.endswith("." + q[9:])
                        for n in h["hostnames"])]
            return self.json({"total": len(hits), "matches": hits})
        self.json({"error": "Use /host/<ip> or /search?q=net:<cidr>"}, 404)

    # -- code search
    def code_search(self):
        q = self.qs.get("q", "").lower()
        items = [{k: v for k, v in c.items() if k != "text"}
                 for c in CODE if q and q in c["text"].lower()]
        self.json({"total_count": len(items), "incomplete_results": False,
                   "items": items})

    # -- Seek
    def seek(self, path):
        if path == "/cache":
            return self.cache()
        q = self.qs.get("q", "").strip()
        results = search(q)
        if self.qs.get("format") == "text":
            out = [f"Seek: {len(results)} results for {q}"]
            for i, d in enumerate(results, 1):
                out += ["", f"{i}. {d['title']}", f"   {d['url']}"]
                out += wrap(snippet(d, q), 69, "   ")
            return self.reply(200, "\n".join(out) + "\n",
                              "text/plain; charset=utf-8")
        items = "".join(
            f"<div class=r><div class=u>{html.escape(d['url'])}"
            f"{' <span class=t>' + d['filetype'].upper() + '</span>' if d['filetype'] != 'html' else ''}"
            f"</div><a class=h href='/cache?url={quote(d['url'], safe='')}'>"
            f"{html.escape(d['title'] or d['url'])}</a>"
            f"<div class=s>{html.escape(snippet(d, q))}</div>"
            f"<div class=c>Crawled {d['crawled']} &middot; "
            f"<a href='/cache?url={quote(d['url'], safe='')}'>Cached copy"
            f"</a></div></div>" for d in results)
        stats = (f"<p class=n>About {len(results)} results</p>"
                 if q else "<p class=n>Search the training internet. "
                 "Operators: <code>\"phrase\"</code> <code>-word</code> "
                 "<code>site:</code> <code>filetype:</code> "
                 "<code>intitle:</code> <code>inurl:</code></p>")
        self.reply(200, f"""<!DOCTYPE html><html><head><meta charset=utf-8>
<title>{html.escape(q) + ' - ' if q else ''}Seek</title><style>
body{{font-family:Arial,sans-serif;margin:24px 40px;color:#202124;max-width:820px}}
h1{{font-size:30px;margin:0 0 14px;color:#1a4f8b}} input{{width:520px;font-size:16px;
padding:8px 12px;border:1px solid #bbb;border-radius:20px}} button{{font-size:15px;
padding:7px 16px;border-radius:18px;border:1px solid #bbb;background:#f3f5f8}}
.n{{color:#5f6368;font-size:14px}} .r{{margin:22px 0}} .u{{font-size:13px;color:#202124}}
.t{{font-size:11px;border:1px solid #888;border-radius:3px;padding:0 3px;color:#555}}
.h{{font-size:19px;color:#1a0dab;text-decoration:none}} .s{{font-size:14px;color:#4d5156;
line-height:1.45}} .c{{font-size:12px;color:#70757a}} .c a{{color:#70757a}}
.banner{{background:#fff8d6;border:1px solid #e0c96b;padding:8px 12px;font-size:13px}}
</style></head><body><h1>Seek</h1><form action="/"><input name=q value="{html.escape(q)}">
<button>Search</button></form>{stats}{items}
<p class=n style="margin-top:30px">Seek is part of the Corvane lab's training
internet. Its index holds fictional pages only.</p></body></html>
""")

    def cache(self):
        url = self.qs.get("url", "")
        doc = next((d for d in INDEX if d["url"] == url), None)
        if not doc:
            return self.reply(404, "<p>Not in Seek's cache.</p>\n")
        banner = (f"<div class=banner style='background:#fff8d6;border:1px "
                  f"solid #e0c96b;padding:8px;font:13px Arial'>This is "
                  f"Seek's cache of {html.escape(url)}. It is a snapshot "
                  f"of the page as it appeared on {doc['crawled']}. The "
                  f"current page may have changed.</div>")
        full = os.path.join(DATA, doc["cache_file"])
        if doc["filetype"] == "html":
            body = open(full).read()
            body = re.sub(r"(<body[^>]*>)", r"\1" + banner, body, count=1)
            if banner not in body:
                body = banner + body
            return self.reply(200, body)
        self.reply(200, f"{banner}<h1>{html.escape(doc['title'])}</h1>"
                   f"<p><em>{doc['filetype'].upper()} shown as text."
                   f"</em></p><p>{html.escape(doc['text'])}</p>\n")


# -------------------------------------------------------------- WHOIS
class Whois(socketserver.StreamRequestHandler):
    def handle(self):
        q = self.rfile.readline(256).decode(errors="replace").strip()
        q = q.split()[-1].lower() if q.split() else ""
        sys.stdout.write(f"{self.client_address[0]} whois {q!r}\n")
        sys.stdout.flush()
        f = os.path.join(DATA, "whois", q + ".txt")
        net = network_for(q)
        if q and os.path.exists(f) and "/" not in q:
            text = open(f).read()
        elif net:
            text = open(os.path.join(DATA, "whois", net[2] + ".txt")).read()
        else:
            text = f'No match for "{q.upper()}".\n'
        self.wfile.write(text.replace("\n", "\r\n").encode())


class WhoisServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    w = WhoisServer(("0.0.0.0", 43), Whois)
    threading.Thread(target=w.serve_forever, daemon=True).start()
    print("training internet: http on 80, whois on 43", flush=True)
    ThreadingHTTPServer(("0.0.0.0", 80), Handler).serve_forever()
