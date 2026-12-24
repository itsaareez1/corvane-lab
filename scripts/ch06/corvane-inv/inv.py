#!/usr/bin/env python3
"""corvane-inv: a small network inventory and SSH log tool.

  inv.py scan 10.10.20.0/24 --ports 22,80,443
  inv.py logs auth.log

Only scans addresses listed in the scope file (scope.txt by
default). Writes JSON or CSV to standard output, and log messages
to standard error, so the two never mix.
"""
import argparse
import csv
import errno
import ipaddress
import json
import logging
import re
import socket
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import requests

log = logging.getLogger("corvane-inv")

HTTP_PORTS = {80, 443, 3000, 8080}
MAX_HOSTS = 256         # refuse anything bigger than a /24


# ---------- scope ----------

def load_scope(path):
    """Read one network per line from path. # starts a comment."""
    networks = []
    with open(path, encoding="utf-8") as f:
        for number, line in enumerate(f, start=1):
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            try:
                networks.append(ipaddress.ip_network(line))
            except ValueError:
                raise SystemExit(
                    f"{path}:{number}: not a network: {line}")
    return networks


def targets_in_scope(target, scope):
    """Return the hosts in target, or stop if any is out of scope."""
    net = ipaddress.ip_network(target, strict=False)
    if net.num_addresses > MAX_HOSTS:
        raise SystemExit(f"{target} is too big (max {MAX_HOSTS} hosts)")
    if not any(net.subnet_of(s) for s in scope
               if s.version == net.version):
        raise SystemExit(f"{target} is not in scope: refusing to scan")
    hosts = list(net.hosts()) or [net.network_address]
    return [str(h) for h in hosts]


def parse_ports(text):
    """'22,80,8000-8002' -> [22, 80, 8000, 8001, 8002]"""
    ports = set()
    try:
        for part in text.split(","):
            if "-" in part:
                low, high = (int(p) for p in part.split("-", 1))
                ports.update(range(low, high + 1))
            else:
                ports.add(int(part))
    except ValueError:
        raise ValueError(f"bad port list: {text}") from None
    if not ports or min(ports) < 1 or max(ports) > 65535:
        raise ValueError(f"bad port list: {text}")
    return sorted(ports)


# ---------- scan ----------

def check_port(host, port, timeout):
    """Try one TCP connection. Return a result dict."""
    result = {"host": host, "port": port, "state": "closed",
              "banner": ""}
    try:
        with socket.create_connection((host, port),
                                      timeout=timeout) as s:
            result["state"] = "open"
            if port in HTTP_PORTS:
                result["banner"] = http_server(host, port, timeout)
            else:
                s.settimeout(timeout)
                try:
                    data = s.recv(100)
                    result["banner"] = data.decode("ascii", "replace")
                except socket.timeout:
                    pass
    except socket.timeout:
        # No answer at all. A firewall dropping the packet and an
        # address with nothing on it look exactly the same here.
        result["state"] = "filtered"
    except ConnectionRefusedError:
        pass                        # the host said no: closed
    except OSError as e:
        if e.errno == errno.EHOSTUNREACH:
            result["state"] = "no host"
        else:
            result["state"] = f"error: {e.strerror}"
    result["banner"] = result["banner"].strip()
    return result


def http_server(host, port, timeout):
    """Return the HTTP Server header, or '' if there isn't one."""
    scheme = "https" if port == 443 else "http"
    try:
        r = requests.head(f"{scheme}://{host}:{port}/",
                          timeout=max(timeout, 5), verify=False)
        return r.headers.get("Server", f"HTTP {r.status_code}")
    except requests.RequestException as e:
        log.warning("HTTP check failed on %s:%s: %s", host, port, e)
        return ""


def scan(hosts, ports, timeout, workers, show_filtered=False):
    jobs = [(h, p) for h in hosts for p in ports]
    log.info("scanning %d hosts x %d ports", len(hosts), len(ports))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(lambda j: check_port(*j, timeout),
                                jobs))
    states = Counter(r["state"] for r in results)
    log.info("states: %s", dict(states))
    keep = {"open", "filtered"} if show_filtered else {"open"}
    return [r for r in results if r["state"] in keep]


# ---------- logs ----------

SSH_LINE = re.compile(
    r"(?P<result>Accepted|Failed) (?P<method>password|publickey)"
    r" for (?:invalid user )?(?P<user>\S+)"
    r" from (?P<ip>[0-9a-fA-F.:]+) port \d+")


def parse_log(lines):
    """Count SSH logins by result, method, user and source address."""
    counts = Counter()
    for line in lines:
        m = SSH_LINE.search(line)
        if m:
            counts[(m["result"], m["method"], m["user"], m["ip"])] += 1
    return [{"result": r, "method": me, "user": u, "ip": ip,
             "count": n}
            for (r, me, u, ip), n in counts.most_common()]


# ---------- output ----------

def write(rows, fmt):
    if fmt == "json":
        json.dump(rows, sys.stdout, indent=2)
        print()
    elif rows:
        w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("--format", choices=["json", "csv"],
                   default="json")
    sub = p.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scan", help="find open TCP ports")
    s.add_argument("target", help="address or network, e.g. "
                                  "10.10.20.0/24")
    s.add_argument("--ports", default="22,80,443,3000,3306")
    s.add_argument("--scope", default="scope.txt")
    s.add_argument("--timeout", type=float, default=1.0)
    s.add_argument("--workers", type=int, default=32)
    s.add_argument("--show-filtered", action="store_true",
                   help="also list ports that never answered")
    g = sub.add_parser("logs", help="summarize SSH logins")
    g.add_argument("logfile")
    args = p.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(message)s")
    requests.packages.urllib3.disable_warnings()

    if args.command == "scan":
        try:
            ports = parse_ports(args.ports)
        except ValueError as e:
            raise SystemExit(str(e))
        hosts = targets_in_scope(args.target, load_scope(args.scope))
        rows = scan(hosts, ports, args.timeout, args.workers,
                    args.show_filtered)
    else:
        with open(args.logfile, encoding="utf-8",
                  errors="replace") as f:
            rows = parse_log(f)
    log.info("%d result(s)", len(rows))
    write(rows, args.format)
    return 0


if __name__ == "__main__":
    sys.exit(main())
