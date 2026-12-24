# Range Challenge 18: Hints

Read one hint at a time.

1. Six of the twelve are injectable.
2. For each function, ask two questions: where does the value land
   (text, an attribute, a URL, JavaScript code)? And does whatever
   encoding or checking it gets fit *that* place?
3. s03: look at which quote the attribute uses, and at section 18.4's
   table.
4. s05: a link doesn't have to start with `http`. Some payloads need a
   click; a link is made to be clicked.
5. s08: removing `<script>` elements removes one way to run script,
   out of hundreds.
6. s09: Chapter 17's backslash. What does the replacement do to a `\`
   that's already in the value?
7. s10 and s12 both parse HTML away from the page. One of them then
   puts the parsed elements into the page; the other takes only the
   text.
