# Range Challenge 14: Office Hours

**Chapter:** 14, Web Technologies and Application Architecture
**Difficulty:** Beginner
**Needs:** Kali (or any computer with Python 3). No network access
and no testing: this challenge is about reading headers correctly.

## The brief

Halvorsen Interiør AS, one of Corvane's customers, has asked for a
new rule: its users may sign in to the portal only from Halvorsen's
office. Priya has written a draft check, and Marta has sent you last
week's sign-ins for Halvorsen's users from the production portal,
with Halvorsen's permission, to test it against. Copy them to Kali:

```bash
host$ docker cp ../challenges/challenge-14/signins-halvorsen.csv \
    kali:/root/ch14/
```

The `ip` column is the session's `ip` field: the `X-Forwarded-For`
header exactly as `portal-app` received it, as in section 14.8.

> We can't see the client's address directly behind the load
> balancer, so the check reads the first address in X-Forwarded-For.
> It allows the sign-in if that address is the office's public
> address, or an address on the office network, because the office's
> web proxy puts the PC's own address first. Could you run last
> week's sign-ins through it before we switch it on? — Priya

## What you know about the network

1. **Halvorsen's office** reaches the internet from one public
   address, `198.51.100.40`. Its PCs are on `10.20.0.0/16`.
2. **Halvorsen's web proxy** adds an `X-Forwarded-For` header with the
   PC's address, for example `10.20.1.15`, before the request leaves
   the office.
3. **Corvane's load balancer** in AWS (the real one, not the lab's)
   appends the address it received the connection from, exactly as
   `portal-lb` does in the lab. It's the only proxy Corvane runs in
   front of `portal-app`.
4. Nothing else on the way is under Corvane's or Halvorsen's control.

## Your task

1. Apply **Priya's draft check** to each sign-in, and note which it
   allows.
2. Work out where each sign-in **really** came from.
3. Find every sign-in that Priya's check would **allow** although it
   did **not** come from Halvorsen's office.

## Flag

The session IDs from step 3, in the order they appear in the file,
joined by hyphens: `CORVANE{AAAAAAAAAA-BBBBBBBBBB}` (that example is
wrong, and the number of IDs in it isn't a hint). Check it with:

```bash
host$ python3 ../tools/check_flag.py 14 'CORVANE{...}'
```

Then write three sentences for Priya: what's wrong with the draft,
which one sign-in from the office it would wrongly refuse, and what
the check should read instead.
