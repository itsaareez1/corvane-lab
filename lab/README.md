# Corvane Lab (Chapters 2 to 8)

The lab you build in Chapter 2. It runs on Docker and works on any
Linux machine, including a small cloud VM. You need about 4 GB of RAM
and 5 GB of free disk.

## Quick start (Linux)

```bash
cd corvane-lab/lab
docker compose up -d --build
sudo ./host_firewall.sh on      # Linux; after each reboot
./host_firewall.sh on           # macOS/Windows: no sudo
./verify_lab.sh                 # every check must say PASS
```

## What's inside

| Host | Address | Network | What it is |
|---|---|---|---|
| kali | 10.10.99.10, 10.10.20.99 | attacker, dmz | Your toolbox |
| web01 | 10.10.20.15 | dmz | Corvane portal (placeholder) |
| juiceshop | 10.10.20.31 | dmz | OWASP Juice Shop |
| dvwa | 10.10.20.32, 10.10.40.32 | dmz, servers | DVWA |
| db01 | 10.10.40.30 | servers | MariaDB for DVWA |
| gateway | 10.10.98.2, 10.10.20.250 | access, dmz | Browser access |
| sftp01 | 10.10.20.22 | dmz | Carrier file drop, Debian 13 (Chapter 4) |

The corp (10.10.30.0/24) and monitoring (10.10.50.0/24) networks
are declared in `compose.yaml`, but Compose only creates a network
when a container joins it. They appear in later chapters.

## Using the lab

Open a shell in Kali:

```bash
docker exec -it kali bash
```

Open the web apps in your browser. They are reachable from this
computer only:

| Site | Address |
|---|---|
| web01 | http://127.0.0.1:8080 |
| Juice Shop | http://127.0.0.1:8081 |
| DVWA | http://127.0.0.1:8082 |

DVWA asks you to click **Create / Reset Database** on its first
visit. Then you can log in as `admin` with the password `password`.

On a cloud VM, open an SSH tunnel from your own computer first. Then
use the same addresses in your browser:

```bash
ssh -L 8081:127.0.0.1:8081 -L 8082:127.0.0.1:8082 user@your-vm
```

## Safety rules built in

- **No internet for targets.** The dmz, servers, corp and monitoring
  networks are internal-only. Only Kali's attacker network can reach
  the internet, so you can install tools.
- **Segments stay apart.** Kali can't reach db01 directly. It's on a
  different network.
- **Nothing exposed.** Ports are published on 127.0.0.1 only. Never
  change them to `0.0.0.0`.
- **The host is protected.** Docker lets containers reach the host
  computer even on internal networks. `host_firewall.sh` blocks that.
  On macOS and Windows the "host" is Docker's own Linux VM, so the
  script puts the rule inside that VM. Run it again whenever the VM
  restarts (for Colima, after each `colima start`).
- **Kali can reach your Mac's localhost (Colima).** The attacker
  network can open connections to services bound to 127.0.0.1 on a
  Mac through Colima's host address, 192.168.5.2. The targets
  cannot. Don't leave anything sensitive listening while you work.

## sftp01 (Chapter 4)

sftp01 starts deliberately weak, so you can harden it. Its lab-only
passwords are listed in Chapter 4. Check its state at any time:

```bash
./sftp01/check_hardening.sh
```

Reset it to the weak starting point (this discards your changes):

```bash
docker compose up -d --force-recreate sftp01
```

sftp01 runs systemd, like a real server. Three settings in
`compose.yaml` make that work without `--privileged`:

- `cgroup: private` gives the container its own control-group
  namespace, so systemd sees only its own processes.
- `security_opt: writable-cgroups=true` lets systemd manage that
  private tree. It can't see or change the host's.
- `tmpfs` for `/run` and `/run/lock`, which systemd expects to be
  empty at boot.

Docker's default AppArmor profile and seccomp filter still apply.
Don't add `privileged: true` or mount the host's `/sys/fs/cgroup`:
both would give the container far more access than it needs.

Range Challenge 4 has a flag in `/root/flag.txt` on sftp01. Don't
read the build files to find it.

## Kali tools and web01's Git repository (Chapter 6)

Chapter 6 adds Python 3, `python3-venv`, `pip`, Git, `jq` and
PowerShell 7 to Kali. Kali has no PowerShell package for ARM, so the
Dockerfile downloads Microsoft's official release and installs it
only if its SHA-256 matches the hash Microsoft published.

Range Challenge 6 uses a Git repository that web01 serves as plain
files at `http://10.10.20.15/dev/ops-tools.git`. It's already in
`web01/site/dev/`. `web01/make_ops_tools_repo.sh` rebuilds it with
fixed dates, so the commit IDs never change. Don't read that script
or the repository files on the host to find the flag.

The Chapter 6 scripts are in `../scripts/ch06/`:
`corvane-inv-start/` is the first version of the chapter's tool,
`corvane-inv/` the finished one, and `examples/` the short examples.

## Weak crypto targets (Chapter 7)

Chapter 7 adds John the Ripper, testssl.sh (the command is
`testssl`), `xxd` and Python's `cryptography`, `bcrypt` and `argon2`
packages to Kali.

web01 now also runs Corvane's **old carrier site** on port 8443
(`carriers.corvane.example`). It is deliberately weak: TLS 1.0 and
1.1 are on, every cipher OpenSSL has is allowed (`@SECLEVEL=0`), and
its certificate is a 1024-bit RSA key with a SHA-1 signature that
expired in 2024. `web01/make_legacy_cert.sh` made the certificate.
Never copy this configuration anywhere real.

`web01/make_ch07_data.sh` builds the practical lab's sample user
table (`../scripts/ch07/portal-v1-users.csv`) and Range Challenge 7's
files in `web01/site/carriers/backup/`. Don't read either script or
the challenge files on the host to find the flag.

## Engagement tools and the SSH risk test (Chapter 8)

Chapter 8 adds a layer to Kali that Chapters 8 to 11 share: `tmux`,
`tree`, Hydra, Ncat, `fping`, `arp-scan`, masscan, `hping3`, Nikto,
WhatWeb, `whois`, ExifTool, and the SMB, SNMP and LDAP clients.

The chapter's risk measurement gives Kali a second DMZ address,
10.10.20.98, to play a carrier. Remove it afterwards
(`ip addr del 10.10.20.98/24 dev eth1`). After any password guessing,
sftp01's OpenSSH refuses Kali's address for up to 10 minutes
(PerSourcePenalties). To clear that at once, recreate it:

```bash
docker compose up -d --force-recreate sftp01
```

Range Challenge 8 is analysis only. Its files are in
`../challenges/challenge-08/files/`; no lab service is involved.

## Stopping and resetting

```bash
docker compose down        # stop; keeps the database
docker compose down -v     # stop and wipe the database
```

The machines that later chapters add (`inet` in Chapter 10; `vpn01`,
`ns01`, `sftp02`, `wms-ts01`, `stg-portal01` and `lbl-prn01` in
Chapter 11; `ftp01` in Chapter 12) each have a Compose profile. A plain
`docker compose up -d` doesn't start them and a plain
`docker compose down` doesn't remove them: they start when a chapter
names them, as in `docker compose up -d --build ftp01`. Once you have
them, stop and remove everything with:

```bash
docker compose --profile "*" down
```

## Pinned versions

The exact image versions are in `.env`. Don't change them unless you
know why: the book's output was captured with these versions.
