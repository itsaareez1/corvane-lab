# Hints for Range Challenge 5

Try each hint only after you've been stuck for 15 minutes.

1. Start with `timeline-utc.txt` to see the order of events, then
   open the file for each event ID. Event 4732 names the new
   member by SID, not by name. What else happened in the same
   second?

2. `-EncodedCommand` takes Base64, but of UTF-16LE text, not plain
   ASCII. In Kali, `base64 -d` alone prints the text with a null
   byte between letters. Pipe it through
   `iconv -f UTF-16LE -t UTF-8`.

3. The Sysmon event 3 host name is the content delivery network's
   name for the server, not the name the command asked for. Use the
   name inside the decoded command.
