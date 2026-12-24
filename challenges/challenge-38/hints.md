# Hints for Range Challenge 38

**Hint 1.** List the web requests as in section 38.8:
`tshark -r office.pcap -Y http.request -T fields -e frame.time_utc
-e http.request.method -e http.host -e http.request.uri
-e http.user_agent`. The interval is the distance between the requests
that look alike.

**Hint 2.** The one `POST` has four fields. The last one is long and
made of the characters 0 to 9 and a to f: bytes written as hexadecimal.
The chapter's `decode.py` reads such a body, if you give it the right
key. You don't have the program this time, so you can't look the key up
in it.

**Hint 3.** You don't need the program. Unlike in section 38.3,
*everything* in that field is encoded, so trying all 255 keys and
looking at the results works here. There's a quicker way: in ordinary
text the commonest character is the space, 0x20. Count the bytes of the
field. The commonest one, combined with 0x20 by XOR, is the key. Two
bytes share first place in this field. Try both.
