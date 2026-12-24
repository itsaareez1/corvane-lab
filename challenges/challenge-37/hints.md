# Hints for Range Challenge 37

**Hint 1.** Try each rule's regular expression on the log yourself:
`grep -cE 'exec: \S+: tar ' night.log`, and so on. One of them counts
zero. Now search for only the second half of that expression, and look
at the word in front of the square bracket. Chapter 37 met the same
word in section 37.2.

**Hint 2.** Count the failed logins by account and by address. One
pair stands out. Then read every line of that account after the first
`Accepted`.

**Hint 3.** The longest command line that night writes into a file
whose name you know from the chapter. The long text in it is Base64:
`echo ... | base64 -d`. Read all of what comes out, to the end of the
line.
