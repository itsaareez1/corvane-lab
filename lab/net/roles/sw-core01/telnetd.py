"""A minimal telnet server for the lab's switch stand-in: each
connection gets /bin/login on its own terminal, as telnetd gives it.
Debian's BusyBox has no telnetd, so this stands in. LAB ONLY: telnet
sends everything, passwords included, as plain text."""
import os, pty, select, socket, sys, threading

IAC, DONT, DO, WONT, WILL, SB, SE = 255, 254, 253, 252, 251, 250, 240
ECHO, SGA = 1, 3

def strip_iac(data):
    out, i = bytearray(), 0
    while i < len(data):
        b = data[i]
        if b == IAC and i + 1 < len(data):
            cmd = data[i + 1]
            if cmd in (DO, DONT, WILL, WONT):
                i += 3
                continue
            if cmd == SB:
                end = data.find(bytes([IAC, SE]), i)
                i = len(data) if end < 0 else end + 2
                continue
            i += 2
            continue
        if b != 0:
            out.append(b)
        i += 1
    return bytes(out).replace(b"\r\n", b"\n")

def session(conn, peer):
    pid, fd = pty.fork()
    if pid == 0:
        os.execv("/bin/login", ["login", "-h", peer])
    conn.sendall(bytes([IAC, WILL, ECHO, IAC, WILL, SGA, IAC, DO, SGA]))
    try:
        while True:
            r, _, _ = select.select([conn, fd], [], [], 300)
            if not r:
                break
            if conn in r:
                data = conn.recv(1024)
                if not data:
                    break
                os.write(fd, strip_iac(data))
            if fd in r:
                try:
                    data = os.read(fd, 1024)
                except OSError:
                    break
                if not data:
                    break
                conn.sendall(data.replace(b"\xff", b"\xff\xff"))
    finally:
        conn.close()
        try:
            os.kill(pid, 9)
        except ProcessLookupError:
            pass
        os.waitpid(pid, 0)

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", int(sys.argv[1]) if len(sys.argv) > 1 else 23))
srv.listen(16)
while True:
    c, a = srv.accept()
    threading.Thread(target=session, args=(c, a[0]), daemon=True).start()
