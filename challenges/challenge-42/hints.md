# Hints for Range Challenge 42

Read one, try again, and read the next only if you're still stuck.

1. `pfcheck.py` reads files. What else does a clone bring with it?
2. `git log` shows one branch. Try `git log --all --stat`, then
   `git branch -a` and `git tag`.
3. A commit that removes a folder says which commit added it.
   `git show COMMIT:PATH` prints a file as it was then.
4. One commit can be reached only through a tag. Look at what it
   added. The last line is Base64: `base64 -d`.
5. For Rakel: a new repository from the current files has no
   history. And one of the two things isn't hers to keep at all.
