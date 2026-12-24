# Range Challenge 38: The Label Printer's Friend

Leif, of the fish shop Frostline, has a new label printer at the
packing table and a computer next to it, `fl-office2`, which Bodil uses
to print the day's labels. On Tuesday 8 June 2027 the printer drew
boxes where the Norwegian letters should be. Bodil searched, found a
"driver and font kit" for the printer, and installed it. The letters
still came out as boxes.

In the evening she mentioned it to the administrator. He found a
program in a hidden folder that he didn't know, and did what he thought
was right: he deleted the folder, reinstalled the computer the same
night, and told Leif that it was dealt with.

Leif isn't sure. All that's left is `office.pcap`: the packing room has
its own small network (10.38.7.0/24) behind a little router, and the
router records what leaves it. This is the computer's traffic from that
afternoon.

## Questions

1. Which host did the program report to, at what interval, and what
   does it call itself?
2. Something was sent out, encoded with a single byte. Which byte?
3. What was sent? Whom does Leif have to call tomorrow morning, and
   what has to be changed?
4. The administrator "dealt with it". Name two things that his way of
   dealing with it destroyed, and one thing he could have done in a
   minute before reinstalling.

The flag is in the answer to question 3, `CORVANE{...}`.

    python3 tools/check_flag.py 38 'CORVANE{...}'

The capture is a real one, of a harmless program of the same family as
Chapter 38's sample, run in the chapter's sandbox. You can open it with
the tools in the container `kali-dfir` (copy it in with `docker cp`),
or with Wireshark anywhere. There are hints in `hints.md`.
