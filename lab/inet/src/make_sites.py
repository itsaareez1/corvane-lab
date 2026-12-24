#!/usr/bin/env python3
"""Write the training internet's web sites and documents.

Sites: www.corvane.example (the marketing site, run by Corvane's web
agency), jobs.osint.test (a job board), forum.osint.test (a
developer Q&A forum), and pages the search engine keeps in its
cache. Run in the lab's Kali container (it needs exiftool):
    python3 make_sites.py
The two photos in images/ are drawn for the book; this script copies
them and writes their EXIF data.
"""
import os
import shutil
import subprocess

from docfmt import write_docx, write_pdf

HERE = os.path.dirname(os.path.abspath(__file__))
SITES = os.path.join(HERE, "..", "data", "sites")
CACHE = os.path.join(HERE, "..", "data", "cache")


def out(base, rel):
    p = os.path.join(base, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def put(base, rel, text):
    with open(out(base, rel), "w") as f:
        f.write(text)


# ------------------------------------------------------ www.corvane.example
WWW = os.path.join(SITES, "www.corvane.example")
NAV = [("/", "Home"), ("/about/team/", "Our team"), ("/services/",
       "Services"), ("/carriers/", "Carriers"), ("/careers/", "Careers"),
       ("/news/", "News"), ("/contact/", "Contact")]


def wp(title, body, path="/"):
    nav = " | ".join(f'<a href="{h}">{t}</a>' for h, t in NAV)
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="UTF-8">
<title>{title} &#8211; Corvane Logistics</title>
<meta name="generator" content="WordPress 6.8.1">
<link rel="stylesheet" href="/wp-content/themes/harbourlight-corvane/style.css?ver=2.4.0">
<link rel="https://api.w.org/" href="http://www.corvane.example/wp-json/">
<link rel="canonical" href="http://www.corvane.example{path}">
</head>
<body class="page">
<header><a href="/"><strong>Corvane Logistics</strong></a>
<nav>{nav} | <a href="https://portal.corvane.example/">Customer login</a> | <a href="https://shop.corvane.example/">Packaging shop</a></nav></header>
<main>
<h1>{title}</h1>
{body}
</main>
<footer><p>&copy; 2027 Corvane Logistics Ltd., Port Halden.
Website by <a href="http://harbourlight.example/">Harbourlight Digital</a>.</p></footer>
</body>
</html>
"""


def www():
    pages = {
        "index.html": ("Freight, warehousing and delivery from Port Halden",
                       "/", """
<p>Since 2004 Corvane has moved goods for retailers and manufacturers
across the region. Three warehouses, our own delivery fleet and a
network of trusted carriers.</p>
<p>Customers track shipments and download invoices in the
<a href="https://portal.corvane.example/">customer portal</a>. Need help
outside office hours? Ask our new
<a href="https://assist.corvane.example/">support assistant</a>.</p>
<p>Latest news: <a href="/news/2025/10/warehouse-2-opens/">Warehouse 2
is open</a>.</p>"""),
        "about/team/index.html": ("Our team", "/about/team/", """
<p>Corvane employs about 850 people. Meet some of the team.</p>
<ul>
<li><strong>Ingrid Solberg</strong>, Chief Executive</li>
<li><strong>Helen Achterberg</strong>, Chief Financial Officer</li>
<li><strong>Daniel Okafor</strong>, Head of Information Security</li>
<li><strong>Marta Lindqvist</strong>, IT Operations Manager</li>
<li><strong>Sam Whitlow</strong>, Warehouse Systems Engineer</li>
<li><strong>Priya Nandakumar</strong>, Lead Developer, customer portal</li>
</ul>"""),
        "services/index.html": ("Services", "/services/", """
<p>Freight forwarding, contract warehousing, pick and pack, and
last-mile delivery. Customers connect their own systems to ours
through our Partner API; ask your account manager for access.</p>"""),
        "carriers/index.html": ("Information for carriers", "/carriers/",
                                """
<p>Carriers send shipment manifests to our file drop every afternoon.
Everything you need is in the
<a href="/wp-content/uploads/2026/11/carrier-onboarding-guide-v3.docx">carrier
onboarding guide</a> (Word, 2026).</p>
<p>Developers: sample code for the Partner API is at
<a href="http://code.osint.test/corvane">code.osint.test/corvane</a>.</p>
<p>Questions? Email carrier-support@corvane.example.</p>"""),
        "careers/index.html": ("Careers", "/careers/", """
<p>We're hiring. Current vacancies are on
<a href="http://jobs.osint.test/company/corvane-logistics">Harbour Jobs</a>.
Send speculative applications to careers@corvane.example.</p>
<h2>Life in IT</h2>
<p>Our IT team keeps 850 people, three warehouses and thousands of
deliveries a day moving.</p>
<p><img src="/wp-content/uploads/2026/09/it-team-ops-room.jpg"
alt="The IT operations room at head office" width="800"></p>"""),
        "news/index.html": ("News", "/news/", """
<ul>
<li><a href="/news/2026/03/annual-review-2025/">Our annual review for
2025</a> (March 2026)</li>
<li><a href="/news/2025/10/warehouse-2-opens/">Warehouse 2 is open</a>
(October 2025)</li>
</ul>"""),
        "news/2025/10/warehouse-2-opens/index.html": (
            "Warehouse 2 is open", "/news/2025/10/warehouse-2-opens/", """
<p><em>14 October 2025</em></p>
<p>Our second warehouse opened this week, with 18,000 square metres of
racking and automated conveyors. Thanks to the whole Warehouse 2
team!</p>
<p><img src="/wp-content/uploads/2025/10/warehouse-2-team.jpg"
alt="The Warehouse 2 team on opening day" width="800"></p>"""),
        "news/2026/03/annual-review-2025/index.html": (
            "Our annual review for 2025", "/news/2026/03/annual-review-2025/",
            """
<p><em>10 March 2026</em></p>
<p>Read our <a href="/wp-content/uploads/2026/03/corvane-annual-review-2025.pdf">annual
review for 2025</a> (PDF).</p>"""),
        "contact/index.html": ("Contact us", "/contact/", """
<p>Corvane Logistics Ltd., Harbour Road 12, Port Halden.</p>
<p>Sales: sales@corvane.example. General enquiries: info@corvane.example.</p>
<p>Found a security problem? See our
<a href="/.well-known/security.txt">security.txt</a>.</p>"""),
    }
    for rel, (title, path, body) in pages.items():
        put(WWW, rel, wp(title, body, path))
    put(WWW, "robots.txt", "User-agent: *\nDisallow: /wp-admin/\n"
        "Allow: /wp-admin/admin-ajax.php\n\n"
        "Sitemap: http://www.corvane.example/wp-sitemap.xml\n")
    put(WWW, ".well-known/security.txt",
        "Contact: mailto:security@corvane.example\n"
        "Expires: 2026-12-31T23:00:00.000Z\n"
        "Preferred-Languages: en\n"
        "Canonical: https://www.corvane.example/.well-known/security.txt\n")
    put(WWW, "wp-content/themes/harbourlight-corvane/style.css",
        "/* Theme Name: Harbourlight Corvane\n   Author: Harbourlight "
        "Digital\n   Version: 2.4.0 */\nbody{font-family:sans-serif;"
        "max-width:60em;margin:auto}\n")
    documents()
    photos()
    # The uploads folder for January 2026 has no index.html in
    # WordPress, and the agency's server lists it.
    autoindex("/wp-content/uploads/2026/01/", [
        ("corvane-it-induction-2026.pdf", "2026-01-12 09:41")])


def autoindex(urlpath, files):
    rows = "".join(
        f'<tr><td><a href="{n}">{n}</a></td><td align="right">{d}  </td>'
        f'<td align="right">{size(urlpath + n)}</td></tr>\n'
        for n, d in files)
    html = f"""<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 3.2 Final//EN">
<html>
 <head>
  <title>Index of {urlpath.rstrip('/')}</title>
 </head>
 <body>
<h1>Index of {urlpath.rstrip('/')}</h1>
  <table>
   <tr><th>Name</th><th>Last modified</th><th>Size</th></tr>
<tr><td><a href="{os.path.dirname(urlpath.rstrip('/'))}/">Parent Directory</a></td><td>&nbsp;</td><td align="right">  - </td></tr>
{rows}</table>
<address>Apache Server at www.corvane.example Port 80</address>
</body></html>
"""
    put(WWW, urlpath.lstrip("/") + "index.html", html)


def size(urlpath):
    n = os.path.getsize(os.path.join(WWW, urlpath.lstrip("/")))
    return f"{n / 1024:.0f}K" if n >= 1024 else str(n)


def documents():
    write_pdf(out(WWW, "wp-content/uploads/2026/03/"
                  "corvane-annual-review-2025.pdf"),
              {"Title": "Corvane Annual Review 2025",
               "Author": "hachterberg",
               "Creator": "Microsoft\xae Word for Microsoft 365",
               "Producer": "Microsoft\xae Word for Microsoft 365",
               "CreationDate": "D:20260309142205+01'00'",
               "ModDate": "D:20260309142205+01'00'"},
              [[("h1", "Corvane Logistics: Annual Review 2025"),
                ("p", "2025 was our busiest year yet. We moved 1.9 "
                      "million shipments for 410 business customers, "
                      "opened Warehouse 2 in October and grew to about "
                      "850 people."),
                ("h2", "Our customers"),
                ("p", "About 2,300 people at our customers now use the "
                      "customer portal every month to track shipments "
                      "and download invoices. Large customers and our "
                      "carriers connect through the Partner API."),
                ("h2", "Looking ahead to 2026"),
                ("p", "In 2026 we will launch a support assistant for "
                      "customers, replace the carrier file drop with a "
                      "new server, and complete our first independent "
                      "penetration test."),
                ("small", "Helen Achterberg, Chief Financial Officer")]])
    write_pdf(out(WWW, "wp-content/uploads/2026/01/"
                  "corvane-it-induction-2026.pdf"),
              {"Title": "IT induction for new starters",
               "Author": "mlindqvist",
               "Creator": "Microsoft\xae Word for Microsoft 365",
               "Producer": "Microsoft\xae Word for Microsoft 365",
               "CreationDate": "D:20260112094107+01'00'",
               "ModDate": "D:20260112094107+01'00'"},
              [[("small", "Classification: INTERNAL. Do not share outside "
                          "Corvane."),
                ("h1", "IT induction for new starters (2026)"),
                ("h2", "1. Your account"),
                ("p", "Your username is the first letter of your first "
                      "name followed by your surname, all lower case: "
                      "Marta Lindqvist is mlindqvist. Your email address "
                      "is firstname.lastname@corvane.example. You use the "
                      "same account for Windows, email and the portal's "
                      "admin area."),
                ("h2", "2. Passwords and MFA"),
                ("p", "Passwords must be at least 12 characters. Windows "
                      "asks you to change yours every 90 days. Install "
                      "Microsoft Authenticator on your phone before your "
                      "first day; the service desk will register it."),
                ("h2", "3. Working from home"),
                ("p", "Connect with FortiClient VPN to "
                      "vpn.corvane.example. Use your normal username and "
                      "password, then approve the Authenticator prompt."),
                ("h2", "4. Wi-Fi"),
                ("p", "Staff: CORVANE-STAFF (your laptop joins "
                      "automatically). Visitors: CORVANE-GUEST; reception "
                      "has the current password."),
                ("h2", "5. Files"),
                ("p", "Team folders are on \\\\file01\\shared. Personal "
                      "files go in OneDrive."),
                ("h2", "6. Help"),
                ("p", "Service desk: extension 4400 or "
                      "servicedesk@corvane.example, 07:00 to 19:00. "
                      "Report anything suspicious to "
                      "security@corvane.example.")]])
    write_docx(
        out(WWW, "wp-content/uploads/2026/11/"
                 "carrier-onboarding-guide-v3.docx"),
        core={"title": "Carrier onboarding guide",
              "creator": "Marta Lindqvist",
              "lastModifiedBy": "Marta Lindqvist", "revision": 14,
              "created": "2024-01-15T10:02:00Z",
              "modified": "2026-11-23T15:04:00Z"},
        app={"Template": "Corvane-Standard.dotx", "TotalTime": 212,
             "Pages": 2, "Application": "Microsoft Office Word",
             "Company": "Corvane Logistics Ltd.",
             "AppVersion": "16.0000"},
        template_unc="file:///\\\\file01.corp.corvane.example\\Templates$"
                     "\\Corvane-Standard.dotx",
        paragraphs=[
            ("Title", "Carrier onboarding guide (version 3)", None),
            ("Normal", "This guide explains how carriers send shipment "
                       "manifests to Corvane.", None),
            ("Heading1", "1. Your account", None),
            ("Normal", "Corvane IT Operations creates an SFTP account "
                       "named carrier-<yourname>, for example "
                       "carrier-nordfrakt. You sign in with an SSH key: "
                       "send us your public key, never a password.", 0),
            ("Heading1", "2. Where and when to upload", None),
            ("Normal", "Connect to sftp.corvane.example on port 22 and put "
                       "manifests in the upload folder. Uploads are "
                       "accepted from 15:00 to 18:00 Port Halden time.",
             None),
            ("Heading1", "3. File names", None),
            ("Normal", "<carrier>_<YYYYMMDD>_<sequence>.csv, for example "
                       "nordfrakt_20261124_01.csv.", None),
            ("Heading1", "4. Help", None),
            ("Normal", "Email carrier-support@corvane.example.", None),
        ],
        comments={0: ("Marta Lindqvist", "ML", "2026-11-23T15:01:00Z",
                      "Velox left in the spring. Do we still need "
                      "carrier-velox? Leaving it for now.")})


def photos():
    src = os.path.join(HERE, "images")
    team = out(WWW, "wp-content/uploads/2025/10/warehouse-2-team.jpg")
    room = out(WWW, "wp-content/uploads/2026/09/it-team-ops-room.jpg")
    shutil.copy(os.path.join(src, "warehouse-2-team.jpg"), team)
    shutil.copy(os.path.join(src, "it-team-ops-room.jpg"), room)
    # The phone's camera wrote these tags. The coordinates are in the
    # North Sea: Port Halden is fictional, so nothing real is there.
    subprocess.run(
        ["exiftool", "-q", "-overwrite_original", "-all=",
         "-Make=Google", "-Model=Pixel 8",
         "-Software=HDR+ 1.0.612788391zd",
         "-DateTimeOriginal=2025:10:14 11:32:08",
         "-CreateDate=2025:10:14 11:32:08",
         "-OffsetTimeOriginal=+02:00",
         "-GPSLatitude=56.15302", "-GPSLatitudeRef=N",
         "-GPSLongitude=3.21587", "-GPSLongitudeRef=E",
         "-GPSAltitude=4", "-GPSAltitudeRef=above",
         "-Artist=", team], check=True)
    subprocess.run(
        ["exiftool", "-q", "-overwrite_original", "-all=",
         "-Software=Adobe Photoshop Lightroom Classic 14.5 (Windows)",
         "-DateTimeOriginal=2026:09:02 10:17:44",
         "-Artist=Harbourlight Digital", room], check=True)


# ---------------------------------------------------------- jobs, forum
JOBS = os.path.join(SITES, "jobs.osint.test")
ADVERTS = [
    ("48213", "Python Developer, Customer Portal", "2027-01-06", """
<p>Join Priya Nandakumar's team building the portal that 2,300
customers use every day.</p>
<h2>You'll work with</h2>
<ul><li>Python 3.13, Flask and SQLAlchemy</li>
<li>MariaDB on Amazon RDS; containers on Amazon ECS (Fargate)</li>
<li>Terraform and GitHub Actions</li>
<li>Single sign-on with Microsoft Entra ID (OpenID Connect)</li></ul>
<p>Nice to have: experience with the OWASP Top 10 and code review.</p>"""),
    ("48214", "IT Infrastructure Engineer", "2027-01-06", """
<p>Keep head office and three warehouses running, reporting to Marta
Lindqvist.</p>
<h2>You'll work with</h2>
<ul><li>Fortinet FortiGate firewalls and FortiClient VPN</li>
<li>Windows Server 2022 and Active Directory, synced to Entra ID</li>
<li>Microsoft Intune for laptops and warehouse handhelds</li>
<li>Veeam Backup &amp; Replication</li>
<li>Linux servers (Debian) for our carrier file transfer</li></ul>
<p>On-call one week in five.</p>"""),
    ("47702", "Warehouse Systems Technician", "2026-12-02", """
<p>Support Sam Whitlow's team at our three warehouses.</p>
<ul><li>Android handheld scanners</li>
<li>Conveyor PLCs on Modbus/TCP</li>
<li>Our warehouse management system (WMS)</li></ul>"""),
]


def jobs():
    links = []
    for jid, title, date, body in ADVERTS:
        put(JOBS, f"jobs/{jid}/index.html", f"""<!DOCTYPE html>
<html><head><title>{title} at Corvane Logistics | Harbour Jobs</title></head>
<body><p><a href="/">Harbour Jobs</a></p>
<h1>{title}</h1>
<p><a href="/company/corvane-logistics">Corvane Logistics</a>, Port Halden.
Posted {date}.</p>
{body}
<p>Apply to careers@corvane.example.</p></body></html>
""")
        links.append(f'<li><a href="/jobs/{jid}/">{title}</a> ({date})</li>')
    put(JOBS, "company/corvane-logistics/index.html", f"""<!DOCTYPE html>
<html><head><title>Corvane Logistics jobs | Harbour Jobs</title></head>
<body><h1>Corvane Logistics</h1><ul>{"".join(links)}</ul></body></html>
""")
    put(JOBS, "index.html", "<!DOCTYPE html><html><head><title>Harbour "
        "Jobs</title></head><body><h1>Harbour Jobs</h1><p><a href="
        "\"/company/corvane-logistics\">Corvane Logistics</a></p></body>"
        "</html>\n")


FORUM = os.path.join(SITES, "forum.osint.test")


def forum():
    put(FORUM, "questions/88231/index.html", """<!DOCTYPE html>
<html><head><title>Flask-SQLAlchemy: OperationalError after RDS failover
| StackHarbor</title></head>
<body><p><a href="/">StackHarbor</a></p>
<h1>Flask-SQLAlchemy: OperationalError after RDS failover</h1>
<p>Asked 14 August 2025 by <a href="/users/31877/pnandakumar">pnandakumar</a></p>
<p>After a planned Multi-AZ failover of our RDS for MariaDB database,
our Flask app on ECS keeps failing for about ten minutes with this
error, then recovers on its own.
Python 3.12, SQLAlchemy 2.0.31, PyMySQL 1.1.1.</p>
<pre>
sqlalchemy.exc.OperationalError: (pymysql.err.OperationalError) (2003,
"Can't connect to MySQL server on
'portal-db.cq8xk2v7.eu-north-1.rds.amazonaws.com' ([Errno 110]
Connection timed out)")
  File "/app/portal/invoices.py", line 88, in invoice_pdf
  File "/app/portal/db.py", line 21, in get_session
</pre>
<p>Our config:</p>
<pre>
SQLALCHEMY_DATABASE_URI = (
    "mysql+pymysql://portal:********@"
    "portal-db.cq8xk2v7.eu-north-1.rds.amazonaws.com/portal")
SQLALCHEMY_ENGINE_OPTIONS = {"pool_size": 10}
</pre>
<p>Any ideas? &ndash; Priya, Corvane Logistics</p>
<h2>1 answer</h2>
<p>Old connections in the pool still point at the old primary. Add
<code>"pool_pre_ping": True</code> and a <code>pool_recycle</code> shorter
than the DNS TTL. &ndash; <em>dbfixer</em></p>
</body></html>
""")
    put(FORUM, "users/31877/pnandakumar/index.html", """<!DOCTYPE html>
<html><head><title>User pnandakumar | StackHarbor</title></head>
<body><h1>pnandakumar</h1><p>Lead developer. Python, Flask, AWS.</p>
<p>Questions: <a href="/questions/88231/">Flask-SQLAlchemy:
OperationalError after RDS failover</a></p></body></html>
""")
    put(FORUM, "index.html", "<!DOCTYPE html><html><head><title>"
        "StackHarbor</title></head><body><h1>StackHarbor</h1></body>"
        "</html>\n")


def cached():
    """Pages the search engine crawled but the lab doesn't serve live.
    The carrier site's /backup/ listing is fetched from Chapter 7's
    web01 by build_data.sh, so it matches what web01 really shows."""
    src = os.path.join(HERE, "cache-src")
    for root, _, files in os.walk(src):
        for name in files:
            rel = os.path.relpath(os.path.join(root, name), src)
            shutil.copy(os.path.join(root, name), out(CACHE, rel))


if __name__ == "__main__":
    for d in (SITES, CACHE):
        shutil.rmtree(d, ignore_errors=True)
    www()
    jobs()
    forum()
    cached()
    print("sites written to", os.path.abspath(SITES))
