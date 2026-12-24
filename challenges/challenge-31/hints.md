# Hints for Range Challenge 31

Read one hint at a time. Each gives away a little more.

1. The place where the program stops is a clue and not the answer. Two
   files stop at the same line for different reasons, and two others
   stop at different places for the same one.
2. For each file, find the first line of the file that the program
   shouldn't have accepted.
3. Follow `arg`. What is it if a line has no space in it?
4. "index 24 out of bounds" appears twice in the source: once where a
   reading is stored, once where all are added up. Who chose the number
   in each case?
5. Repair one thing, build again, and note which files no longer crash.
   Do that five times, starting from the original each time.
