"""Corvane's public footprint for the training internet (Chapter 10).

Every file the inet container serves is generated from this module,
so DNS, passive DNS, certificate transparency, RDAP, WHOIS and the
scan data agree with each other. Everything here is fictional:
.example and .test names (RFC 2606, RFC 6761), documentation
addresses (RFC 5737) and private addresses (RFC 1918). Provider
names such as awsdns or outlook.com appear only as strings in
records; the lab never sends a packet to them.

The story's "today" is Monday 18 January 2027, two weeks before
phase 1 of CORV-2027-01.
"""
from datetime import datetime, timezone

TODAY = "2027-01-18"
LAST_SEEN = "2027-01-17T21:40:00Z"   # pDNS sensors' last observation

DOMAIN = "corvane.example"
NS = ["ns-1192.awsdns-21.org", "ns-385.awsdns-48.com",
      "ns-1846.awsdns-38.co.uk", "ns-721.awsdns-25.net"]

# Current DNS: (name relative to the zone, type, value)
RECORDS = [
    ("@", "A", "198.51.100.77"),
    ("@", "MX", "0 corvane-example.mail.protection.outlook.com."),
    ("@", "TXT", "v=spf1 include:spf.protection.outlook.com "
                 "include:amazonses.com include:_spf.harbourlight.example ~all"),
    ("@", "TXT", "MS=ms48213377"),
    ("@", "TXT", "atlassian-domain-verification="
                 "Q7m2vR9kLx4pT1sW8nB3cF6hJ0dY5aZe"),
    ("@", "TXT", "docusign=4f0c2a7e-91b3-4c56-8d2e-7a1f3b9c6e05"),
    ("_dmarc", "TXT",
     "v=DMARC1; p=none; rua=mailto:dmarc-reports@corvane.example"),
    ("selector1._domainkey", "CNAME",
     "selector1-corvane-example._domainkey.corvaneltd.onmicrosoft.com."),
    ("selector2._domainkey", "CNAME",
     "selector2-corvane-example._domainkey.corvaneltd.onmicrosoft.com."),
    ("autodiscover", "CNAME", "autodiscover.outlook.com."),
    ("enterpriseregistration", "CNAME",
     "enterpriseregistration.windows.net."),
    ("enterpriseenrollment", "CNAME",
     "enterpriseenrollment.manage.microsoft.com."),
    ("mail", "CNAME", "outlook.office365.com."),
    ("www", "A", "198.51.100.77"),
    ("portal", "A", "203.0.113.10"),
    ("api", "A", "203.0.113.11"),
    ("assist", "A", "203.0.113.12"),
    ("vpn", "A", "203.0.113.5"),
    ("sftp", "A", "203.0.113.22"),
    ("carriers", "A", "203.0.113.15"),
    ("staging-portal", "A", "203.0.113.40"),
    ("ops-dashboard", "A", "172.20.4.15"),
    ("shop", "CNAME", "corvane.shops.cartwell.example."),
    ("promo", "CNAME",
     "corvane-autumn-promo-2025.s3-website.eu-north-1.amazonaws.com."),
]

PTR = {  # last octet in 203.0.113.0/26 -> name
    1: "fw-edge01.corvane.example.",
    5: "vpn.corvane.example.",
    15: "carriers.corvane.example.",
    22: "sftp.corvane.example.",
    40: "stg-portal01.corvane.example.",
}

# Passive DNS: (rrname, rrtype, rdata, first, last, count)
# last=None means "still seen" (LAST_SEEN).
PDNS = [
    ("corvane.example", "A", "192.0.2.40", "2012-06-03", "2019-05-01", 41877),
    ("corvane.example", "A", "198.51.100.77", "2019-05-02", None, 66120),
    ("www.corvane.example", "A", "192.0.2.40", "2012-06-03", "2019-05-01",
     88310),
    ("www.corvane.example", "A", "198.51.100.77", "2019-05-02", None,
     140211),
    ("corvane.example", "MX", "10 mail.corvane.example", "2012-06-03",
     "2020-09-19", 30544),
    ("corvane.example", "MX", "0 corvane-example.mail.protection.outlook.com",
     "2020-09-20", None, 52310),
    ("mail.corvane.example", "A", "192.0.2.25", "2012-06-03", "2020-09-19",
     28113),
    ("mail.corvane.example", "CNAME", "outlook.office365.com", "2020-09-20",
     None, 9120),
    ("autodiscover.corvane.example", "CNAME", "autodiscover.outlook.com",
     "2020-09-20", None, 31877),
    ("corvane.example", "NS", "ns1.corvane.example", "2012-06-03",
     "2022-06-10", 12001),
    ("corvane.example", "NS", "ns-1192.awsdns-21.org", "2022-06-11", None,
     8822),
    ("vpn.corvane.example", "A", "192.0.2.5", "2012-09-01", "2021-03-14",
     20455),
    ("vpn.corvane.example", "A", "203.0.113.5", "2021-03-14", None, 47210),
    ("sftp.corvane.example", "A", "192.0.2.22", "2014-04-22", "2021-03-14",
     9902),
    ("sftp.corvane.example", "A", "203.0.113.22", "2021-03-14", None, 21844),
    ("carriers.corvane.example", "A", "192.0.2.81", "2019-04-01",
     "2021-03-14", 3010),
    ("carriers.corvane.example", "A", "203.0.113.15", "2021-03-14", None,
     5532),
    ("portal.corvane.example", "A", "192.0.2.80", "2015-03-10", "2022-06-11",
     61022),
    ("portal.corvane.example", "A", "203.0.113.10", "2022-06-11", None,
     184402),
    ("api.corvane.example", "A", "203.0.113.11", "2022-06-11", None, 90331),
    ("api-old.corvane.example", "A", "192.0.2.82", "2018-02-01",
     "2023-01-31", 15520),
    ("partner-uat.corvane.example", "A", "203.0.113.30", "2024-11-04",
     "2025-06-30", 412),
    ("assist.corvane.example", "A", "203.0.113.12", "2026-05-14", None,
     12007),
    ("ops-dashboard.corvane.example", "A", "172.20.4.15", "2026-08-19", None,
     96),
    ("staging-portal.corvane.example", "A", "203.0.113.40", "2026-10-28",
     None, 188),
    ("shop.corvane.example", "CNAME", "corvane.shops.cartwell.example",
     "2023-04-01", None, 8740),
    ("promo.corvane.example", "CNAME",
     "corvane-autumn-promo-2025.s3-website.eu-north-1.amazonaws.com",
     "2025-09-01", None, 2210),
]

# Certificate authorities (fictional).
CAS = {
    "dv": "C=US, O=Example ACME Trust, CN=EAT R3",
    "ov": "C=GB, O=Example Trust Services Ltd, CN=Example OV TLS CA 2023",
}

# Certificates logged in CT: (id, ca, sans, not_before, not_after, logged)
# The first SAN is also the common name.
CERTS = [
    (8812440117, "ov", ["api-old.corvane.example"],
     "2021-03-01", "2022-03-31", "2021-03-01T10:14:22"),
    (9930125561, "ov", ["api-old.corvane.example"],
     "2022-03-15", "2023-04-15", "2022-03-15T08:02:51"),
    (14471022830, "dv", ["partner-uat.corvane.example"],
     "2024-11-04", "2025-02-02", "2024-11-04T13:20:07"),
    (15226540914, "dv", ["partner-uat.corvane.example"],
     "2025-02-01", "2025-05-02", "2025-02-01T03:11:40"),
    (16030877215, "dv", ["partner-uat.corvane.example"],
     "2025-05-01", "2025-07-30", "2025-05-01T03:09:12"),
    (17402219954, "ov", ["portal.corvane.example"],
     "2025-10-06", "2026-11-05", "2025-10-06T09:41:18"),
    (18100433201, "ov", ["*.corvane.example", "corvane.example"],
     "2026-01-20", "2027-02-21", "2026-01-20T11:05:33"),
    (18240119876, "ov", ["api.corvane.example"],
     "2026-02-02", "2027-03-06", "2026-02-02T14:27:09"),
    (19511873420, "dv", ["assist.corvane.example"],
     "2026-05-14", "2026-08-12", "2026-05-14T07:55:41"),
    (20187720431, "dv", ["corvane.example", "www.corvane.example"],
     "2026-08-02", "2026-10-31", "2026-08-02T00:15:10"),
    (20301556892, "dv", ["ops-dashboard.corvane.example"],
     "2026-08-19", "2026-11-17", "2026-08-19T16:48:02"),
    (20622093318, "dv", ["assist.corvane.example"],
     "2026-08-11", "2026-11-09", "2026-08-11T07:52:19"),
    (21401977650, "ov", ["portal.corvane.example"],
     "2026-10-05", "2027-04-22", "2026-10-05T09:12:44"),
    (21590410023, "dv", ["staging-portal.corvane.example"],
     "2026-10-28", "2027-01-26", "2026-10-28T19:33:57"),
    (21604381127, "dv", ["corvane.example", "www.corvane.example"],
     "2026-10-31", "2027-01-29", "2026-10-31T00:14:48"),
    (21778106502, "dv", ["assist.corvane.example"],
     "2026-11-08", "2027-02-06", "2026-11-08T07:51:05"),
    (21960245519, "dv", ["shop.corvane.example"],
     "2026-12-01", "2027-03-01", "2026-12-01T02:40:36"),
]

# Network registrations for RDAP and WHOIS.
NETWORKS = [
    {"cidr": "203.0.113.0/26", "handle": "NET-203-0-113-0-1",
     "name": "CORVANE-NET-1", "org": "Corvane Logistics Ltd.",
     "country": "XH", "abuse": "abuse@corvane.example",
     "registered": "2021-02-22", "changed": "2024-06-03"},
    {"cidr": "198.51.100.0/24", "handle": "NET-198-51-100-0-1",
     "name": "BRIGHTWAVE-SHARED-HOSTING", "org": "Brightwave Hosting Ltd.",
     "country": "XH", "abuse": "abuse@brightwave.example",
     "registered": "2011-09-14", "changed": "2025-11-02"},
    {"cidr": "192.0.2.0/24", "handle": "NET-192-0-2-0-1",
     "name": "HALDENTEL-BUSINESS-7", "org": "Halden Telecom AS",
     "country": "XH", "abuse": "abuse@haldentel.example",
     "registered": "2008-01-30", "changed": "2021-04-01"},
    {"cidr": "172.16.0.0/12", "handle": "NET-172-16-0-0-1",
     "name": "PRIVATE-ADDRESS-RFC1918", "org": "Internet Assigned "
     "Numbers Authority", "country": None, "abuse": None,
     "registered": "1996-02-01", "changed": "2013-08-30",
     "remark": "Private address space (RFC 1918). Not routed on the "
               "internet; it can't belong to any one organization."},
]

DOMAIN_REG = {
    "registrar": "Northgate Domains Ltd.", "registrar_id": "9999",
    "created": "2004-02-17T09:12:44Z", "updated": "2026-01-19T06:01:12Z",
    "expires": "2027-02-17T09:12:44Z",
    "status": ["client transfer prohibited", "client delete prohibited"],
    "abuse": "abuse@northgate-domains.example",
}

# Internet scan data, collected 9-16 January 2027.
SCAN = {
    "203.0.113.5": {"hostnames": ["vpn.corvane.example"], "ports": [
        {"port": 443, "transport": "tcp", "product": "Fortinet FortiGate "
         "SSL VPN", "http": {"status": 200, "title": "Please Login",
                             "server": "xxxxxxxx-xxxxx"},
         "tls": {"versions": ["TLSv1.2", "TLSv1.3"],
                 "subject_cn": "*.corvane.example",
                 "issuer": CAS["ov"], "expires": "2027-02-21"}}]},
    "203.0.113.10": {"hostnames": ["portal.corvane.example"], "ports": [
        {"port": 80, "transport": "tcp", "http": {
            "status": 301, "server": "awselb/2.0",
            "location": "https://portal.corvane.example:443/"}},
        {"port": 443, "transport": "tcp", "http": {
            "status": 200, "server": "awselb/2.0",
            "title": "Corvane Customer Portal"},
         "tls": {"versions": ["TLSv1.2", "TLSv1.3"],
                 "subject_cn": "portal.corvane.example",
                 "issuer": CAS["ov"], "expires": "2027-04-22"}}]},
    "203.0.113.11": {"hostnames": ["api.corvane.example"], "ports": [
        {"port": 443, "transport": "tcp", "http": {
            "status": 401, "server": "envoy",
            "body": "{\"error\": \"missing API key\"}"},
         "tls": {"versions": ["TLSv1.2", "TLSv1.3"],
                 "subject_cn": "api.corvane.example",
                 "issuer": CAS["ov"], "expires": "2027-03-06"}}]},
    "203.0.113.12": {"hostnames": ["assist.corvane.example"], "ports": [
        {"port": 443, "transport": "tcp", "http": {
            "status": 200, "server": "awselb/2.0",
            "title": "Corvane Support Assistant"},
         "tls": {"versions": ["TLSv1.2", "TLSv1.3"],
                 "subject_cn": "assist.corvane.example",
                 "issuer": CAS["dv"], "expires": "2027-02-06"}}]},
    "203.0.113.15": {"hostnames": ["carriers.corvane.example"], "ports": [
        {"port": 8443, "transport": "tcp", "http": {
            "status": 200, "server": "nginx",
            "title": "Corvane Carrier Portal"},
         "tls": {"versions": ["TLSv1", "TLSv1.1", "TLSv1.2"],
                 "subject_cn": "carriers.corvane.example",
                 "issuer": "CN=carriers.corvane.example",
                 "expires": "2024-03-01", "self_signed": True,
                 "key": "RSA 1024", "signature": "sha1WithRSAEncryption"}}]},
    "203.0.113.22": {"hostnames": ["sftp.corvane.example"], "ports": [
        {"port": 22, "transport": "tcp",
         "banner": "SSH-2.0-OpenSSH_10.0p2 Debian-7+deb13u4"}]},
    "203.0.113.40": {"hostnames": ["staging-portal.corvane.example"],
                     "ports": [
        {"port": 443, "transport": "tcp", "http": {
            "status": 200, "server": "Werkzeug/3.1.3 Python/3.13.5",
            "title": "Corvane Customer Portal (STAGING)"},
         "tls": {"versions": ["TLSv1.2", "TLSv1.3"],
                 "subject_cn": "staging-portal.corvane.example",
                 "issuer": CAS["dv"], "expires": "2027-01-26"}},
        {"port": 8080, "transport": "tcp", "http": {
            "status": 200, "server": "Werkzeug/3.1.3 Python/3.13.5",
            "title": "Corvane Customer Portal (STAGING)"}}]},
}
SCAN_DATES = {"203.0.113.5": "2027-01-14", "203.0.113.10": "2027-01-15",
              "203.0.113.11": "2027-01-15", "203.0.113.12": "2027-01-13",
              "203.0.113.15": "2027-01-09", "203.0.113.22": "2027-01-16",
              "203.0.113.40": "2027-01-12"}


def epoch(day):
    if day is None:
        day = LAST_SEEN
    if "T" not in day:
        day += "T00:00:00Z"
    return int(datetime.strptime(day, "%Y-%m-%dT%H:%M:%SZ")
               .replace(tzinfo=timezone.utc).timestamp())
