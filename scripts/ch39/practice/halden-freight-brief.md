# Halden Freight: the brief

These are your notes from two telephone calls on Thursday 15 July 2027
and from the papers that arrived afterwards. Nothing has been put in
order for you. The engagement is HF-2027-01.

## The first call, 10:05 (Liv Tangen, managing director)

"Ragna Holt gave me your number. We had the same letter from Tidewell
on 11 June. Our insurer's people have been through the server that
Tidewell comes in by, they found nothing, they said so in writing on
2 July, and we've built it new since. I'd like what Ragna had. I'm
travelling until Monday the 26th, so talk to Stian Berge, he's our IT
manager and he knows everything. He can sign whatever you need."

"One more thing. Our biggest customer wants a letter by Friday
6 August that says we're secure. Can you write that?"

"And Ragna said you found things at her place. Was it bad? What was
it? We have the same supplier, so I suppose we have the same holes."

## The second call, 11:30 (Stian Berge, IT manager)

"Send me the form, I'll sign it today. Can you start Monday the 19th?
Liv wants it done before her board on 10 August."

What Stian told you, in the order he told it:

- Halden Freight Ltd. is a freight forwarder with 140 employees. Head
  office at the container terminal, and a warehouse inland that
  everybody calls Site 2.
- The time is Port Halden's: two hours ahead of UTC in summer.
- Office computers are in 10.70.10.0/24. Servers are in 10.70.20.0/24:
  a domain controller, a file server, the transport system `tms01`
  (10.70.20.15), the warehouse system from Tidewell (10.70.20.20) and
  the rebuilt server for Tidewell's access, `jump` (10.70.20.34).
- Site 2 has the handheld scanners, in 10.70.30.0/24. "They work
  around the clock, but the night shift, from ten in the evening to six
  in the morning, is when the trucks for the morning ferries are
  loaded. Don't touch the scanners then."
- 10.70.40.0/24 is the doors and the cameras. "That's Vakthuset
  Security's. Their boxes, their cables, we only look at the pictures."
- 10.70.50.0/29 is two boxes in a locked cabinet. "That's the line to
  the customs authority's declaration system. The boxes are theirs.
  The far end is 192.0.2.200. If that line is down, nothing leaves the
  port. Declarations go in every day between two and four in the
  afternoon; if `tms01` is slow then, the phones start ringing."
- On the internet Halden Freight has 198.51.100.64/28. The firewall is
  at .65 ("ours, I run it myself"), the VPN gateway at .66.
- The customer tracking site, `track.haldenfreight.example`, is not in
  that range. It's at 198.51.100.140, at Kystnett Hosting. "It's a
  normal hosting package. I think there are a couple of hundred other
  sites on that machine. Test it as hard as you like, it's our site."
- Microsoft 365: one tenant, shared with Halden Air Cargo Ltd. "Same
  owner family, separate company, their own director, Jon Aasen. About
  thirty of the mailboxes are theirs. They also have a folder on our
  file server."
- On the file server there's a folder with copies of drivers'
  passports and licences. "We have to keep them. You'll see them, I
  suppose."
- "Month end is the 29th and 30th. Finance closes the books on those
  two days and I'm not allowed to change anything then. Honestly, don't
  do anything on the inside on those days."
- Stian is on site from 08:00 to 16:00. After that there's nobody who
  can restart a server.
- "Could you also ring the night shift and pretend to be me, and see
  if they give you a password? Liv thought that would be fun."
- Budget: six days in all, report included. The week of 26 July would
  do, "if the 19th really isn't possible."

## What arrived by mail at 14:00

- Tidewell's letter of 11 June to Halden Freight.
- The insurer's letter of 2 July: `jump` was examined, nothing found,
  it may be rebuilt and used.
- An asset list, a page and a half.

## Your own notes

- Your firm has done work for Corvane and for Northquay, and both are
  customers of Tidewell.
- The firm's standard retention is 90 days after the final report.
- If the report is final on Friday 6 August, 90 days later is
  Thursday 4 November 2027.

## To check your scope files with

Ask `inscope.py` about these eight addresses, and be able to say why
each answer is right:

    10.70.20.20   10.70.20.34   198.51.100.66   198.51.100.140
    10.70.50.2    192.0.2.200   10.70.30.15     10.70.40.9

## To check your windows file with

Use the words `external`, `internal` and `scanners` in the file. Ask
`window.py` about these four moments:

    internal  Tuesday 27 July, 10:00
    internal  Tuesday 27 July, 14:30
    internal  Thursday 29 July, 10:00
    scanners  Wednesday 28 July, 23:00
