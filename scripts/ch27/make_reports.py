#!/usr/bin/env python3
"""Write the week's DMARC aggregate reports (lab data, made up).
The layout is the one from RFC 7489, Appendix C."""
WEEK = (1775952000 + 365 * 86400, 1776556799 + 365 * 86400)
C, S, H = "corvane.example", "amazonses.com", "corvane.example"
# source, count, dkim aligned, spf aligned, dkim (domain, selector,
# result), spf (domain, result)
M365 = ("10.10.90.33", "pass", "pass", (C, "selector1", "pass"),
        (C, "pass"))
SES = ("10.10.90.49", "fail", "fail", (S, "lab1", "pass"), (S, "pass"))
NEWS = ("10.10.90.66", "fail", "pass", None, (C, "pass"))
OLD = ("203.0.113.9", "pass", "fail", (C, "crm2019", "pass"),
       (C, "softfail"))
WILD = ("192.0.2.71", "fail", "fail", None, ("mail.invalid", "none"))
DATA = {
    "freemail.example": [(M365, 3120), (SES, 4467), (NEWS, 1610),
                         (WILD, 1344)],
    "bigpost.example": [(M365, 9874), (SES, 1702), (NEWS, 402),
                        (WILD, 211)],
    "nordlast.example": [(M365, 688), (SES, 35), (NEWS, 40), (OLD, 212)],
}
for org, rows in DATA.items():
    out = ['<?xml version="1.0" encoding="UTF-8" ?>', "<feedback>",
           " <report_metadata>", f"  <org_name>{org}</org_name>",
           f"  <email>dmarc@{org}</email>",
           f"  <report_id>{org.split('.')[0]}-{WEEK[0]}</report_id>",
           f"  <date_range><begin>{WEEK[0]}</begin>"
           f"<end>{WEEK[1]}</end></date_range>", " </report_metadata>",
           f" <policy_published><domain>{C}</domain><adkim>r</adkim>"
           "<aspf>r</aspf><p>none</p><sp>none</sp><pct>100</pct>"
           "</policy_published>"]
    for (ip, dk, sp, dkim, spf), n in rows:
        out += [" <record>",
                f"  <row><source_ip>{ip}</source_ip><count>{n}</count>",
                "   <policy_evaluated><disposition>none</disposition>"
                f"<dkim>{dk}</dkim><spf>{sp}</spf></policy_evaluated>"
                "</row>",
                f"  <identifiers><header_from>{C}</header_from>"
                "</identifiers>", "  <auth_results>"]
        if dkim:
            out += [f"   <dkim><domain>{dkim[0]}</domain><selector>"
                    f"{dkim[1]}</selector><result>{dkim[2]}</result>"
                    "</dkim>"]
        out += [f"   <spf><domain>{spf[0]}</domain><result>{spf[1]}"
                "</result></spf>", "  </auth_results>", " </record>"]
    out.append("</feedback>")
    open(f"reports/{org}.xml", "w").write("\n".join(out) + "\n")
