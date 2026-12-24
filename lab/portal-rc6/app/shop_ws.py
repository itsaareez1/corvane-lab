"""shop_ws.py: live order updates for the shop, at
wss://portal.corvane.example/shop/live (the load balancer ends TLS).

A WebSocket server written with the standard library, as the agency
did, so the shop needs nothing new. The browser opens it with the
portal session cookie, then sends {"subscribe": ORDER} for each order
on the screen, and gets that order's status now and whenever it
changes. LAB ONLY.

Release 2.15.0-rc6 (Priya, Thursday 25 March 2027): F62. The handshake
checks Origin, and each subscription checks the order is the
company's.
"""
import asyncio
import base64
import hashlib
import json
import os
import struct
from decimal import Decimal
from http.cookies import SimpleCookie

import pymysql

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
ORIGIN = "https://portal.corvane.example"


def db():
    return pymysql.connect(
        host=os.environ.get("DB_HOST", "10.10.72.30"), user="shop",
        password=os.environ["DB_PASSWORD"], database="shop",
        autocommit=True, cursorclass=pymysql.cursors.DictCursor)


def one(sql, args):
    conn = db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchone()
    finally:
        conn.close()


def session_user(sid):
    return one("SELECT u.id, u.customer_id FROM portal.sessions s"
               " JOIN portal.users u ON u.id = s.user_id WHERE s.id = %s"
               " AND s.expires_at > UTC_TIMESTAMP() AND u.active = 1",
               (sid,))


def order_status(oid, cid):
    o = one("SELECT o.id, o.status, o.total_eur, o.deliver_to,"
            " (SELECT COUNT(*) FROM order_lines l WHERE l.order_id = o.id)"
            " AS n FROM orders o WHERE o.id = %s AND o.customer_id = %s",
            (oid, cid))
    if o is None:
        return {"order": oid, "error": "No such order"}
    return {"order": o["id"], "status": o["status"],
            "total_eur": f"{Decimal(o['total_eur']):.2f}",
            "deliver_to": o["deliver_to"], "lines": o["n"]}


async def send(writer, text):
    data = text.encode()
    head = bytes([0x81])
    if len(data) < 126:
        head += bytes([len(data)])
    else:
        head += bytes([126]) + struct.pack(">H", len(data))
    writer.write(head + data)
    await writer.drain()


async def read_frame(reader):
    b1, b2 = await reader.readexactly(2)
    n = b2 & 0x7F
    if n == 126:
        n = struct.unpack(">H", await reader.readexactly(2))[0]
    elif n == 127:
        n = struct.unpack(">Q", await reader.readexactly(8))[0]
    mask = await reader.readexactly(4) if b2 & 0x80 else b"\0\0\0\0"
    data = bytes(c ^ mask[i % 4]
                 for i, c in enumerate(await reader.readexactly(n)))
    return b1 & 0x0F, data


async def watch(writer, oid, cid, last):
    """Sends the order again whenever its status changes."""
    for _ in range(300):
        await asyncio.sleep(2)
        now = await asyncio.to_thread(order_status, oid, cid)
        if now != last:
            await send(writer, json.dumps(now))
            last = now


async def handle(reader, writer):
    tasks = []
    try:
        head = (await reader.readuntil(b"\r\n\r\n")).decode("latin-1")
        lines = head.split("\r\n")
        path = lines[0].split(" ")[1] if " " in lines[0] else ""
        hdrs = {k.strip().lower(): v.strip() for k, _, v in
                (x.partition(":") for x in lines[1:] if ":" in x)}
        key = hdrs.get("sec-websocket-key")
        if path != "/shop/live" or not key or \
                hdrs.get("upgrade", "").lower() != "websocket":
            writer.write(b"HTTP/1.1 400 Bad Request\r\n"
                         b"Content-Length: 0\r\n\r\n")
            return
        if hdrs.get("origin") != ORIGIN:
            writer.write(b"HTTP/1.1 403 Forbidden\r\n"
                         b"Content-Length: 0\r\n\r\n")
            return
        cookie = SimpleCookie(hdrs.get("cookie", ""))
        sid = cookie["portal_session"].value \
            if "portal_session" in cookie else ""
        user = await asyncio.to_thread(session_user, sid) if sid else None
        if user is None:
            writer.write(b"HTTP/1.1 401 Unauthorized\r\n"
                         b"Content-Length: 0\r\n\r\n")
            return
        accept = base64.b64encode(hashlib.sha1(
            (key + GUID).encode()).digest()).decode()
        writer.write(("HTTP/1.1 101 Switching Protocols\r\n"
                      "Upgrade: websocket\r\nConnection: Upgrade\r\n"
                      f"Sec-WebSocket-Accept: {accept}\r\n\r\n").encode())
        await writer.drain()
        while True:
            op, data = await read_frame(reader)
            if op == 0x8:                       # close
                writer.write(b"\x88\x00")
                return
            if op == 0x9:                       # ping
                writer.write(b"\x8a" + bytes([len(data)]) + data)
                continue
            if op != 0x1:
                continue
            try:
                msg = json.loads(data)
                oid = int(msg["subscribe"])
            except (ValueError, KeyError, TypeError):
                await send(writer, json.dumps(
                    {"error": 'Send {"subscribe": ORDER}'}))
                continue
            status = await asyncio.to_thread(order_status, oid,
                                             user["customer_id"])
            await send(writer, json.dumps(status))
            tasks.append(asyncio.create_task(
                watch(writer, oid, user["customer_id"], status)))
    except (asyncio.IncompleteReadError, ConnectionError,
            asyncio.LimitOverrunError):
        pass
    finally:
        for t in tasks:
            t.cancel()
        writer.close()


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", 8081)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(main())
