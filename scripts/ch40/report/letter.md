{{ meta.firm }}

{{ meta.date }}

**To whom it may concern**

**Security testing of {{ meta.client }} in 2027**

{{ meta.client }} ("Corvane") has asked us to confirm the
following, and has agreed that this letter is shown to its customers.

1. Between 1 February and 8 June 2027 we carried out security tests
   for Corvane under the engagement {{ meta.engagement }}. The tests
   covered the servers that face the internet, the customer portal
   with its Partner API and shop, the internal network with its
   servers and directory, the wireless networks, e-mail, the cloud
   accounts, the drivers' app, the customer assistant, devices in
   Warehouse 1, and the monitoring of these systems.
2. The tests were done by hand, with the help of tools, following
   the Penetration Testing Execution Standard, the OWASP Web Security
   Testing Guide 4.2 and NIST SP 800-115.
3. We reported our findings to Corvane as we made them, and in a
   final report dated {{ meta.date }}.
4. On 16 July 2027 no finding that we rated critical was open. We
   had checked {{ n.crit_seen }} of the {{ n.crit }} fixes ourselves. Corvane reports the
   other {{ n.crit - n.crit_seen }} as fixed, and we check those at the retest agreed for
   September 2027. Of all findings, {{ n.pct_closed }} percent were closed. For
   the rest, Corvane has named owners.

This letter does not list findings, and it is not a certificate. A
test covers what was in scope during the days of the test, and no
test can show that a system has no flaws. Questions about details
should go to Corvane, which decides what it shares.

{{ meta.lead }}
