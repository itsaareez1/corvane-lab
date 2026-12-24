# Safety rules

1. **Permission first.** Test only systems you own, or systems you have
   written permission to test, from somebody who has the right to give
   it. In almost every country, access without authorization is a crime
   whatever your intentions.
2. **The lab stays in the lab.** Every exercise runs against containers
   on your own computer. The lab's networks are Docker "internal"
   networks, which have no route to the internet, and
   `lab/host_firewall.sh` stops a lab machine from opening connections
   to the computer it runs on. Run it after every restart, and don't
   remove either protection.
3. **The targets are weak on purpose.** Never put a lab machine on a
   network that other people use, and never copy a lab password, key or
   configuration into a real system.
4. **Names and addresses are reserved ones.** The lab uses `.example`
   and `.test` names and private or documentation address ranges, so a
   typing mistake can't reach a real organization. Keep it that way in
   anything you add.
5. **Report what you find elsewhere the proper way.** If the book's
   methods show you a weakness in a real product, Appendix P of Volume 4
   and `templates/` have the disclosure papers.

This is a summary, not legal advice.
