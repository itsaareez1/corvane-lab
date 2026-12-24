"""The lab's stand-in for Amazon SES: a minimal SMTP server that
accepts every message and saves it, one file per message, in
/srv/mail. Nothing is ever delivered anywhere. LAB ONLY."""
import pathlib
import socketserver
from datetime import datetime, timezone

MAILDIR = pathlib.Path("/srv/mail")


class SMTPHandler(socketserver.StreamRequestHandler):
    def say(self, line):
        self.wfile.write(line.encode() + b"\r\n")

    def handle(self):
        self.say("220 mail.lab.test ESMTP lab mail sink")
        data, rcpt = None, []
        while True:
            line = self.rfile.readline()
            if not line:
                return
            cmd = line.decode(errors="replace").strip()
            verb = cmd[:4].upper()
            if verb in ("HELO", "EHLO"):
                self.say("250 mail.lab.test")
            elif verb == "MAIL":
                rcpt = []
                self.say("250 OK")
            elif verb == "RCPT":
                rcpt.append(cmd.split(":", 1)[1].strip(" <>"))
                self.say("250 OK")
            elif verb == "DATA":
                self.say("354 End data with <CR><LF>.<CR><LF>")
                data = []
                while True:
                    part = self.rfile.readline()
                    if part in (b".\r\n", b".\n", b""):
                        break
                    data.append(part[1:] if part.startswith(b"..")
                                else part)
                stamp = datetime.now(timezone.utc)
                name = f"{stamp:%Y%m%dT%H%M%S%f}-{rcpt[0]}.eml"
                (MAILDIR / name).write_bytes(b"".join(data))
                self.say("250 OK: saved")
            elif verb == "QUIT":
                self.say("221 Bye")
                return
            else:
                self.say("250 OK")


if __name__ == "__main__":
    MAILDIR.mkdir(parents=True, exist_ok=True)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("0.0.0.0", 25),
                                         SMTPHandler) as server:
        server.serve_forever()
