**What you asked.** In January the board asked two questions. Does
Corvane meet its largest customer's demand for a yearly security
test? And could an attack with ransomware stop the warehouses?

**The short answers.** Yes: the test was done, and it went further
than the customer requires. And yes: in January an attacker could
have stopped the warehouses, by more than one route. Today that is
harder. Three things still stand in the way of saying no. One
supplier's connection still works the old way. A restore from backup
has never been timed. And one decision is held by nobody.

**What we did.** Between 1 February and 8 June we tested in four
rounds. First came the servers that face the internet. Then the
customer portal and its shop. In April we looked at the office
network and its servers, the wireless networks, e-mail and the
service desk, the cloud accounts and the drivers' app. In May it was
the machines on the belts, and the assistant Cora. In June we worked
with the security team on how attacks are noticed.

**What we found.** We recorded {{ n.all }} findings. {{ n.crit }}
were critical: each could, alone, have exposed customers' data or
handed over control of Corvane's systems. One was more than a
possibility. Nightly copies of the customer database lay open on the
internet for almost six months, and nobody can say whether they were
copied. All {{ n.crit }} are closed, and we have checked
{{ n.crit_seen }} of them ourselves.

**Where Corvane stands.** Corvane's people closed {{ n.closed }} of
the {{ n.all }} findings ({{ n.pct_closed }} percent) while the test
was still running, most of them within days. That is unusually fast.
{{ n.notclosed }} are open or half done. {{ n.late }} of those are
past the deadline that Corvane's own policy sets, and
{{ n.late_high }} of the {{ n.late }} are rated high.

**The pattern.** Three habits stand out.
Suppliers built or run the systems behind {{ n.supplier }} findings
({{ n.pct_supplier }} percent), and nobody at Corvane had checked
their work. Passwords and keys were shared, easy to guess, or stored
where others could read them. And temporary arrangements stayed for
years.

**What we ask the board to decide.**

1. Who may disconnect a warehouse from the network during an attack,
   and who decides about paying a ransom. Today nobody holds either
   decision in writing.
2. That no supplier's system goes live without a security check, and
   that contracts oblige suppliers to report incidents. In June a
   visitor reached Corvane's servers with access data stolen from a
   supplier's computer.
3. What happens to the {{ n.late }} findings past their deadline:
   money and a date for each, or a signed acceptance of the risk. A
   deadline that passes in silence teaches everyone that deadlines
   don't count.

**What comes next.** We check {{ n.to_retest }} fixes again in
September. The next yearly test is due in February 2028.
