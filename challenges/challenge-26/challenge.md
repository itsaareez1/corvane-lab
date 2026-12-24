# Range Challenge 26: The Third Access Point

Nordlast's truck depot has two access points, `nl-ap1` and `nl-ap2`.
Drivers plan their routes on six tablets. Since Monday, some of the
tablets have been losing their plans, and Torbjorn suspects the Wi-Fi.

With Sigrid's permission he recorded 24 seconds of channel 6 at the
change of shift: `depot.pcap`. `approved-aps.csv` lists the depot's
access points, and `tablets.csv` lists its tablets.

**Your task:** one access point in the recording isn't on the list,
although it uses Nordlast's network name. Which tablets really joined
it, even for a moment? Asking isn't joining.

**Flag:** the tablets' names in alphabetical order, joined by hyphens,
for example `CORVANE{bodo-narvik}` (that example is wrong).

    python3 tools/check_flag.py 26 'CORVANE{...}'

Then write three sentences for Torbjorn: how you know the access point
isn't his, what else about it differs from his two, and what somebody
must have known to set it up.
