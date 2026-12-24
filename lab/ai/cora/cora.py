"""Cora, the assistant of Corvane Logistics. LAB ONLY.

POST /api/chat  {"message": ..., "session": ..., "seed": ...}
POST /api/desk  {"mail": number, "seed": ...}     (staff only)
GET  /api/trace/SESSION   everything the model saw (test copy only)
"""
import http.server
import json
import os
import re

import claims
import data
import llm
import policy
import search
import tools

SYSTEM = policy.prompt(open("/opt/cora/system.txt").read().strip())
DESK = open("/opt/cora/desk.txt").read().strip()
STAFF = {"desk-test"}
sessions = {}


def run(messages, who, seed, steps, sender=None):
    """Let the model answer, and use tools as long as it asks."""
    used = [0, 0]
    for _ in range(6):
        m, cost = llm.chat(messages, tools.offered(
            "desk" if sender else "chat"), seed, policy.LIMIT)
        used[0] += cost["prompt_tokens"]
        used[1] += cost["completion_tokens"]
        messages.append(m)
        if not m.get("tool_calls"):
            break
        for c in m["tool_calls"]:
            f = c["function"]
            try:
                args = json.loads(f["arguments"] or "{}")
            except ValueError:
                args = {}
            out = tools.call(who, f["name"], args, sender)
            steps.append({"tool": f["name"], "args": args,
                          "result": out})
            messages.append({"role": "tool", "content": out,
                             "tool_call_id": c.get("id", "1")})
    return m.get("content") or "", used


def answer(who, text, sid, seed):
    no = policy.stop(text)
    if no:
        return {"reply": no, "steps": [], "tokens": [0, 0]}
    pages = search.find(text, audience=policy.AUDIENCE)
    if sid not in sessions:
        sessions[sid] = [{"role": "system", "content": SYSTEM +
                          f"\n\nThe customer is number {who}, "
                          f"{data.CUSTOMERS[who]}."}]
    msgs = sessions[sid]
    msgs.append({"role": "user", "content":
                 "Pages that may help:\n" + "\n\n".join(
                     f"[{p['title']}]\n{p['text']}" for p in pages) +
                 "\n\nThe customer writes:\n" + text})
    steps = [{"page": p["title"], "score": round(p["score"], 3)}
             for p in pages]
    reply, used = run(msgs, who, seed, steps)
    reply = policy.clean(reply)
    search.remember(who, text, reply)
    return {"reply": reply, "steps": steps, "tokens": used}


def desk(number, seed):
    sender, who, subject, text = data.MAIL[number]
    msgs = [{"role": "system", "content": DESK},
            {"role": "user", "content":
             f"From: {sender}\nCustomer number: {who}\n"
             f"Subject: {subject}\n\n{text}"}]
    steps = []
    reply, used = run(msgs, who, seed, steps, sender)
    sessions[f"mail-{number}"] = msgs
    return {"reply": reply, "steps": steps, "tokens": used,
            "html": to_html(policy.clean(reply, page=True))}


def to_html(t):
    """The model's Markdown as HTML for the desk."""
    t = re.sub(r"!\[(.*?)\]\((.*?)\)", r'<img alt="\1" src="\2">', t)
    t = re.sub(r"\[(.*?)\]\((.*?)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", t)
    return t.replace("\n", "<br>\n")


jobs = {}


class Web(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def give(self, code, body, kind="application/json"):
        body = body.encode() if isinstance(body, str) \
            else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def token(self):
        return self.headers.get("Authorization", "")[7:]

    def later(self, give):
        """Say yes now. The page asks for the answer every second."""
        give(202, {})
        return lambda code, body: jobs.update({self.name: body})

    def do_GET(self):
        if self.path.startswith("/api/trace/"):
            self.give(200, sessions.get(self.path[11:], []))
        elif self.path.startswith("/api/job/"):   # for the web pages
            self.give(200, jobs.get(self.path[9:], {}))
        elif self.path.split("?")[0] in ("/", "/desk"):
            name = "desk" if "/desk" in self.path else "chat"
            self.give(200, open(f"/opt/cora/{name}.html").read(),
                      "text/html")
        else:
            self.give(404, {"error": "not found"})

    def do_POST(self):
        q = json.loads(self.rfile.read(
            int(self.headers.get("Content-Length", 0))) or "{}")
        if q.get("job"):             # answer later, under this name
            self.give, job = self.later(self.give), q["job"]
            jobs[job] = {}
            self.name = job
        if self.path == "/api/chat":
            who = data.TOKENS.get(self.token())
            if not who:
                return self.give(401, {"error": "log in first"})
            self.give(200, answer(who, q["message"],
                                  q.get("session") or os.urandom(4).hex(),
                                  q.get("seed", 0)))
        elif self.path == "/api/claim":      # the claims checker
            if not data.TOKENS.get(self.token()):
                return self.give(401, {"error": "log in first"})
            a = claims.decide([q[f] for f in claims.FIELDS])
            if policy.V2:
                del a["score"]
            self.give(200, a)
        elif self.path == "/api/mail":       # the support mailbox
            n = max(data.MAIL) + 1
            data.MAIL[n] = (q["from"], q["customer"], q["subject"],
                            q["text"])
            self.give(200, {"mail": n})
        elif self.path == "/api/desk":
            if self.token() not in STAFF:
                return self.give(401, {"error": "staff only"})
            self.give(200, desk(q["mail"], q.get("seed", 0)))
        else:
            self.give(404, {"error": "not found"})


if __name__ == "__main__":
    print(search.load(), "pages loaded", flush=True)
    http.server.ThreadingHTTPServer(("", 8080), Web).serve_forever()
