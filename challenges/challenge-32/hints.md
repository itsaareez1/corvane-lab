# Hints for Range Challenge 32

Read one hint at a time. Each gives away a little more.

1. `strings` shows something that looks like the answer. Why would Leif
   leave it there?
2. Two functions in the list are Leif's. One of them gets your text
   and answers yes or no.
3. That function compares numbers and not letters. It changes each of
   your letters first, in three small steps. Where does it begin: at
   your first letter or at your last?
4. A step like "exclusive or with K, then add 3 times i" can be undone.
   Which of the two do you undo first?
5. You need two rows of numbers from the file: a short one and a long
   one. Ghidra calls them `DAT_...`, and `xxd` can print them.
