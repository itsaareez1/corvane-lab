# Range Challenge 34: The Night the Fish Thawed

Leif's freezer 2 was at minus 20 degrees in the evening. At breakfast
the cod was soft. Here are five and a half minutes from the freezer's
network, Sunday 16 May 2027, a little after three in the morning.

`freezer.pcap` holds the traffic. What Leif knows:

- 10.77.1.12 is the freezer's controller. It speaks Modbus.
- 10.77.1.20 is the display next to the door.
- Holding register 0 is the wanted temperature. Input register 0 is the
  real one.
- "The manual? In Norwegian. Somewhere."

Questions:

1. Who talks to the freezer? Who writes?
2. What was the wanted temperature before, and what is it afterward?
3. What did that person want, and what went wrong?
4. Which message is in the controller now?

The message is the flag, `CORVANE{...}`.
Work at the rig (`~/ch34/challenge-34`). Nothing is sent.
