# Authorization to test: CORV-2028-01

**Corvane Logistics Ltd.** ("Corvane") authorizes **[your firm]** to
test the security of the systems named below, under the agreement
between the two and the statement of work of 20 January 2028.

## 1. Who may test

[your name] (lead), [your colleague], Sindre Holm. Nobody else.

## 2. When

Monday 7 February to Friday 18 February 2028, in the windows of the
rules of engagement (section 6). Retest on 20 and 21 March 2028.

## 3. What

1. The internet-facing servers and the DMZ (10.43.0.0/24).
2. The customer portal 2.16, its shop and the Partner API, on the
   test copies, with the test accounts Corvane provides.
3. The internal network of Warehouse 1 (10.43.1.0/24), its servers
   and the directory, from a port that Corvane provides.
4. The cloud accounts, as a review of configuration that Corvane's
   platform team exports. No changes.
5. E-mail settings, and one exercise with invented messages to
   staff, agreed with HR and the staff
   representative beforehand (annex C).
6. A retest of every finding of CORV-2027-01 that we have not yet
   confirmed as fixed.

## 4. What for the card standard

Corvane's shop sends customers to its payment provider's page. For
PCI DSS requirement 11.4 this test therefore includes: a drawing of
what belongs to the cardholder data environment and what is
connected to it, agreed before testing; a test of the separation
between the warehouse and office networks and the systems that
serve the shop; and the storage of results for twelve months.

## 5. What not

The payment provider's systems. Suppliers' systems and devices,
unless the supplier has agreed in writing (annex B lists who has).
The belt controllers and gateways: observation only. No denial of
service. No social engineering beyond annex C. No production data
beyond what proves a finding.

## 6. In an emergency

Stop, and call the numbers in contacts.md. Corvane's stop word is
in stop.md.

Signed for Corvane: Helen Achterberg, 24 January 2028
Signed for the firm: Ylva Sandberg, 24 January 2028
