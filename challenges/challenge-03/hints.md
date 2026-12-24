# Hints for Range Challenge 3

Try each hint only after you've been stuck for 15 minutes.

1. You don't need to read all 71 packets. Which application protocol
   in the capture sends its data in plain text? Use a display filter
   to show only that protocol.

2. HTTP has a header whose whole job is to carry a username and
   password. Its name starts with "Authorization". Wireshark can
   filter on it directly: `http.authorization`.

3. The value after the word `Basic` isn't encrypted. It's Base64
   encoding, which anyone can reverse. Wireshark decodes it for you
   if you expand the header in the packet details pane. From a
   terminal, `echo '<value>' | base64 -d` does the same.
