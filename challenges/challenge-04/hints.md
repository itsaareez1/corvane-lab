# Hints for Range Challenge 4

Try each hint only after you've been stuck for 15 minutes.

1. Once you're logged in, ask the system which programs run with
   their owner's rights instead of yours. Chapter 4's section on
   special permissions shows the `find` command that lists them.

2. One program in that list doesn't belong there. Look at what it
   can do: some programs can run *other* programs. If the first one
   runs as root, what does the second one run as?

3. There's a second route that needs patience rather than tricks.
   Look for a root job that runs on a schedule, and check who can
   change the script it runs.
