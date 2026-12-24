"""Range Challenge 19: twelve functions from four of Corvane's smaller
Python services, sent by Priya for review.

Each one takes a URL, a file name or a piece of text from a request,
and fetches, opens or formats something with it. Read them; you can
decide each one by reading. testbed.py runs any of them against a
pretend network if you want to try an idea.

Which would let someone outside reach something they shouldn't?
LAB ONLY.
"""
import http.client
import ipaddress
import os
import socket
import string
import urllib.request
from urllib.parse import urlparse

PHOTO_CDN = "cdn.corvane.example"
CV_HOSTS = {"cv.corvane-careers.example"}
DOC_DIR = "/srv/labels/docs"         # the test bed changes these two
CV_DIR = "/srv/careers/cv"
SECRET_KEY = "set-from-the-environment-in-production"
BLOCKED = [ipaddress.ip_network(n) for n in (
    "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8",
    "169.254.0.0/16", "172.16.0.0/12", "192.168.0.0/16",
    "::1/128", "fc00::/7", "fe80::/10")]


def _get(p, address=None):
    """One https GET of the parsed URL p, following no redirects.
    Connects to address if given, otherwise to p's host name."""
    conn = http.client.HTTPSConnection(p.hostname, 443, timeout=5)
    if address is not None:
        conn.sock = conn._context.wrap_socket(
            socket.create_connection((str(address), 443), 5),
            server_hostname=p.hostname)
    conn.request("GET", (p.path or "/") + ("?" + p.query if p.query
                                            else ""))
    r = conn.getresponse()
    return r.status, r.read(4000)


# --- Drivers' app: delivery photos ----------------------------------

def f01_photo(url):
    """POST /photos {"url": ...}: copy a photo the app uploaded to
    Corvane's own CDN."""
    p = urlparse(url)
    if p.scheme != "https" or p.hostname != PHOTO_CDN or p.port:
        raise ValueError("photos come from our CDN")
    return _get(p)


def f02_photo_from_partner(url):
    """POST /photos/partner {"url": ...}: a subcontractor's photo."""
    host = urlparse(url).hostname or ""
    if host.startswith(("127.", "10.", "192.168.", "169.254.",
                        "localhost")):
        raise ValueError("internal address")
    return urllib.request.urlopen(url, timeout=5).read(4000)


# --- Careers site: CV import ----------------------------------------

def f03_cv_from_link(url):
    """POST /apply/cv-link: a CV from the careers site's own upload
    service, by link."""
    p = urlparse(url)
    if p.scheme != "https" or p.hostname not in CV_HOSTS:
        raise ValueError("unknown CV host")
    return _get(p)


def f04_cv_from_anywhere(url):
    """POST /apply/cv-url: a CV from any public web address."""
    host = urlparse(url).hostname
    for info in socket.getaddrinfo(host, 443):
        ip = ipaddress.ip_address(info[4][0])
        if any(ip in net for net in BLOCKED):
            raise ValueError("not a public address")
    return urllib.request.urlopen(url, timeout=5).read(4000)


# --- Intranet: link previews ----------------------------------------

def f05_preview(url):
    """POST /preview {"url": ...}: title of a page pasted in chat."""
    p = urlparse(url)
    if p.scheme != "https" or p.port not in (None, 443):
        raise ValueError("https only")
    addrs = set()
    for info in socket.getaddrinfo(p.hostname, 443):
        ip = ipaddress.ip_address(info[4][0])
        if ip.version == 6 and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if any(ip in net for net in BLOCKED):
            raise ValueError("not a public address")
        addrs.add(ip)
    return _get(p, address=min(addrs, key=str))


def f06_preview_v2(url):
    """POST /preview/v2: the same, rewritten by a contractor."""
    p = urlparse(url)
    if p.scheme != "https" or p.port not in (None, 443):
        raise ValueError("https only")
    infos = socket.getaddrinfo(p.hostname, 443)
    ips = [ipaddress.ip_address(i[4][0]) for i in infos]
    if not ips or not all(ip.is_global for ip in ips):
        raise ValueError("not a public address")
    return _get(p, address=ips[0])


def f07_preview_for_partners(url):
    """POST /preview/partner: link previews in the partner portal.
    Partners' links are https and must resolve to public addresses."""
    p = urlparse(url)
    if p.scheme != "https":
        raise ValueError("https only")
    for info in socket.getaddrinfo(p.hostname, 443):
        if not ipaddress.ip_address(info[4][0]).is_global:
            raise ValueError("not a public address")
    return urllib.request.urlopen(url, timeout=5).read(4000)


# --- Label printer service: documents --------------------------------

def f08_label_doc(name):
    """GET /docs?name=...: a printer's manual or a label template."""
    if ".." in name:
        raise ValueError("no traversal")
    with open(os.path.join(DOC_DIR, name), "rb") as f:
        return f.read()


def f09_label_doc_v2(name):
    """GET /docs/v2?name=..."""
    if name not in os.listdir(DOC_DIR):
        raise FileNotFoundError(name)
    with open(os.path.join(DOC_DIR, name), "rb") as f:
        return f.read()


def f10_cv_file(name):
    """GET /admin/cv?name=...: a stored CV, for the recruiters."""
    path = os.path.realpath(os.path.join(CV_DIR, name))
    if not path.startswith(CV_DIR):
        raise ValueError("outside the CV folder")
    with open(path, "rb") as f:
        return f.read()


def f11_cv_file_v2(name):
    """GET /admin/cv/v2?name=..."""
    base = os.path.realpath(CV_DIR)
    path = os.path.realpath(os.path.join(base, name))
    if os.path.commonpath([base, path]) != base:
        raise ValueError("outside the CV folder")
    with open(path, "rb") as f:
        return f.read()


# --- Drivers' app: SMS wording ----------------------------------------

class Stop:
    def __init__(self, ref, eta):
        self.ref, self.eta = ref, eta


def f12_sms(template, stop):
    """PUT /settings/sms: a depot's own wording for the "driver is on
    the way" text, such as "Delivery {stop.ref} arrives at
    {stop.eta}". Not a template engine, so it's safe."""
    return template.format(stop=stop)


def sms_v2(template, stop):
    """Not part of the challenge: how f12 could be written."""
    return string.Template(template).safe_substitute(
        ref=stop.ref, eta=stop.eta)
