# Hints for Range Challenge 39

**Hint 1.** The log is in UTC and the authorization in Port Halden
time. Before anything else, write the local time next to every line
(add two hours). Then sort the lines into three piles by what they
aim at: the internet addresses, the inside, and nothing at all.

**Hint 2.** Take each sentence of the authorization in turn and ask
which lines it could catch: the two ranges and the two exclusions, the
three windows, rule R1, and the amendment with its hour. A line that
runs a tool on the tester's own machine has no target and can't break
a window.

**Hint 3.** One line is a heavy tool twenty minutes after its window
closed. One aims at an address that was excluded half an hour before.
One has a number in its options that is four times what R1 allows.
One address isn't in any range Leif signed for: count what a /29
holds.
