"""Tests for inv.py. Run with:  python -m pytest -q"""
import pytest

import inv

SCOPE = [inv.ipaddress.ip_network("10.10.0.0/16")]


def test_ports_list_and_range():
    assert inv.parse_ports("22,80,8000-8002") == [
        22, 80, 8000, 8001, 8002]


@pytest.mark.parametrize("bad", ["0", "70000", "http", "22,,80"])
def test_bad_ports_rejected(bad):
    with pytest.raises(ValueError, match="bad port list"):
        inv.parse_ports(bad)


def test_in_scope_network():
    hosts = inv.targets_in_scope("10.10.20.0/30", SCOPE)
    assert hosts == ["10.10.20.1", "10.10.20.2"]


def test_single_address():
    assert inv.targets_in_scope("10.10.20.22", SCOPE) == ["10.10.20.22"]


@pytest.mark.parametrize("target", ["8.8.8.8", "10.0.0.0/8",
                                    "192.168.1.0/24"])
def test_out_of_scope_refused(target):
    with pytest.raises(SystemExit):
        inv.targets_in_scope(target, SCOPE)


def test_scan_reports_only_open_by_default(monkeypatch):
    # Replace the network call with a fake, so the test needs no lab.
    fake = {22: "open", 80: "filtered", 443: "closed", 3000: "no host"}

    def fake_check(host, port, timeout):
        return {"host": host, "port": port, "state": fake[port],
                "banner": ""}

    monkeypatch.setattr(inv, "check_port", fake_check)
    rows = inv.scan(["10.10.20.22"], list(fake), 1, 4)
    assert [r["port"] for r in rows] == [22]
    rows = inv.scan(["10.10.20.22"], list(fake), 1, 4,
                    show_filtered=True)
    assert [r["port"] for r in rows] == [22, 80]


def test_parse_log_counts_and_invalid_user():
    lines = [
        "x sshd-session[1]: Failed password for opsadmin from "
        "10.10.20.99 port 1 ssh2",
        "x sshd-session[2]: Failed password for opsadmin from "
        "10.10.20.99 port 2 ssh2",
        "x sshd-session[3]: Failed password for invalid user admin "
        "from 10.10.20.99 port 3 ssh2",
        "x sshd-session[4]: Accepted publickey for opsadmin from "
        "10.10.20.99 port 4 ssh2: ED25519 SHA256:abc",
        "x sudo: opsadmin : PWD=/home/opsadmin ; COMMAND=/usr/bin/id",
    ]
    rows = inv.parse_log(lines)
    assert rows[0] == {"result": "Failed", "method": "password",
                       "user": "opsadmin", "ip": "10.10.20.99",
                       "count": 2}
    users = {(r["result"], r["user"]) for r in rows}
    assert ("Failed", "admin") in users
    assert ("Accepted", "opsadmin") in users
    assert len(rows) == 3
