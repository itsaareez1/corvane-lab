# Hints for Range Challenge 6

Try each hint only after you've been stuck for 15 minutes.

1. You can't browse the folder, but Git doesn't need to. Git can
   copy a repository from a web server that only serves plain files.
   Which Git command makes your own copy of someone else's
   repository?

2. The current `config.py` doesn't contain the key. A Git repository
   keeps every version of every file. Chapter 6's section on Git
   shows a command that lists the commits where a piece of text
   appeared or disappeared.

3. Once you know which commit removed the key, ask Git to show you
   exactly what that commit changed. Lines starting with `-` are
   the ones it took away.
