# Range Challenge 33: The Golden Cod

Leif at Frostline sells fish by auction, with a program of his own. He's
read about compiler switches, and he's turned on every one. "Guard
values, moving addresses, no code on the stack," he says. "You won't
crash this one."

You don't have to. Once a year there's a golden cod for sale. Whoever
buys it is told nothing about the **auction word**, which the cashier
writes down at that moment.

**Your task:** buy the golden cod with 100 crowns, and find out the word.

Work in the bench, in `~/ch33/challenge-33`:

    ../run auction

(It asks two questions. Type two numbers with a space for the first one,
or put your answers in a file and use `../run auction < answers.txt`.)
The source is in `auction.c`. Reading the drawer with a decompiler works,
too, but that was Chapter 32.

**Flag:** the auction word, `CORVANE{...}`

    python3 tools/check_flag.py 33 'CORVANE{...}'

Then tell Leif which switch would have stopped you.
