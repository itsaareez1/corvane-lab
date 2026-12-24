# Executive Summary

During the engagement CORV-2027-01 a total of 210 vulnerabilities were
identified across the in-scope assets, of which 14 were rated Critical
(CVSS 9.0 to 10.0), 92 High, 87 Medium and 17 Low. Critical findings
included unauthenticated access to an S3 bucket (F125), an ESC1
misconfiguration in AD CS enabling privilege escalation to Domain
Admin (F105), SQL injection (F32), SSRF (F44), SSTI (F46) and insecure
deserialization leading to remote code execution (F59), as well as JWT
forgery via a weak HS256 secret (F50). Lateral movement from the user
VLAN to the OT segment was possible due to a legacy firewall rule
(F70), and an absence of SIEM parsing meant that authentication events
were not being correlated (F198). It is recommended that remediation
of all findings be prioritized according to CVSS score, that MFA be
enforced across all externally facing endpoints, that network
segmentation be improved, and that a review of SIEM use cases be
conducted at the earliest opportunity.
