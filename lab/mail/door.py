"""Pass three ports from your browser into the closed mail network."""
import asyncio

DOORS = {3333: ("10.10.90.99", 3333),   # GoPhish
         8025: ("10.10.90.25", 8025),   # webmail
         8026: ("10.10.90.99", 80)}     # the campaign's web page


async def pipe(a, b):
    try:
        while data := await a.read(65536):
            b.write(data)
            await b.drain()
    except OSError:
        pass
    b.close()


def door(target):
    async def handle(r, w):
        try:
            r2, w2 = await asyncio.open_connection(*target)
        except OSError:
            w.close()
            return
        await asyncio.gather(pipe(r, w2), pipe(r2, w))
    return handle


async def main():
    for port, target in DOORS.items():
        await asyncio.start_server(door(target), "0.0.0.0", port)
    await asyncio.Event().wait()

asyncio.run(main())
