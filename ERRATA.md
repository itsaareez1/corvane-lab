# Errata and tool changes

Corrections to the printed books, and notes on tools that changed after
printing. Newest first within each volume.

To report one, send a WhatsApp message to +92 304 1280395 with the volume, the chapter,
the section or listing number, and what you saw.

| Date | Volume | Chapter | Place | What changes |
|---|---|---|---|---|
| 2026-12-26 | 1 | 5 | Tested with; NTFS Permissions; When It Doesn't Work | The local path was tried on an evaluation copy installed from Microsoft's disc image (build 26100.32230). A new folder in `C:\` there has no entry for Authenticated Users (`BUILTIN\Users` has `(RX)`, `(AD)` and `(WD)`, marked `(I)`), so the section's output differs on such a server. Windows' own firewall rule for SSH covers Private networks only, and a new virtual machine's network counts as Public: `Set-NetFirewallRule -Name OpenSSH-Server-In-TCP -Profile Any` on a lab machine. `enable-ssh.ps1` has a comment about it. |
| 2026-12-26 | 1 | 13 | Update the Lab, "Corvane's Changes" | The lab file changed (see Chapter 2, below). To go back to the Chapter 12 state, name the machines: `docker compose up -d vpn01 ns01 sftp02 stg-portal01` without the second file, then start ftp01 again. The plain `docker compose up -d` printed there no longer does it. |
| 2026-12-26 | 1 | 2 | "Start It"; Snapshots, Rollback and Lab Hygiene | The lab file now starts seven containers on a plain `docker compose up -d --build`: the six in the chapter and sftp01 (Chapter 4), and `verify_lab.sh` runs 22 checks. Kali shows a third interface, 10.10.97.99/24, used from Chapter 10. The machines of Chapters 10 to 12 have Compose profiles and start when those chapters name them. Once you have them, a plain `docker compose down` leaves them running; use `docker compose --profile "*" down`. |
| 2026-12-26 | 2 | 15 | Set Up the Lab, "Why Firefox"; When It Doesn't Work; Appendix H | "On an x86 computer you can use either" was wrong for the lab. Burp's own browser exists on x86, but it refuses to start for root ("Burp's browser failed to start"), and the lab's Kali runs as root. It starts after **Settings**, **Burp's browser**, **Allow Burp's browser to run without a sandbox** is ticked. Firefox with `./firefox-proxy.sh burp` needs no switch. |
| 2026-12-26 | 2 | 14 | Update the Lab | On an x86 computer the portal image didn't build, because one of the seven packages in `lab/portal/debs/` (bcrypt) is the ARM build. The build now fetches Debian's package of the same version there, so "nothing is downloaded" holds for ARM only. Take the current lab files. |
| 2026-12-26 | 2 | 21 | Update the Lab | On an x86 computer the label service's image didn't build: its build file named Java's ARM folder. Take the current lab files. |
| 2026-12-26 | 2 | 22 | Update the Lab | On an x86 computer `kali-tools.sh` looked for the ARM copy of cosign. It now asks Docker which processor it runs on. `ARCH=amd64` for `fetch.sh` and for the build stays as printed. |
| 2026-12-26 | 3 | 24, 25 | Tested with; Table 24-9, note 11; When It Doesn't Work | The Windows halves were started on an evaluation copy installed from Microsoft's disc image. Chapter 24: findings F92 to F95 open before and fixed after `marta-fix.ps1`; Credential Guard (W07) stays off in a virtual machine that gets no hardware virtualization; with nested virtualization that doesn't work, Windows didn't start again after the fix, so take a snapshot first. The disc's list on `C:\` was read on a real disc installation and matches Table 24-9. Chapter 25: the forest, the accounts, the certificate authority and its audit before and after the fix. |
| 2026-12-26 | 3 | 26 | When It Doesn't Work | New row: if `check.sh` fails only for `wap02` and the two devices on its network, the kernel read the radio rules before `wireless-regdb` was installed. On the Linux machine that runs Docker: `sudo iw reg reload`, then start the lab again. |
| 2026-12-26 | 4 | 37 | Update the Lab | With lab files downloaded from GitHub, `check.sh` failed at "the three servers answer Marta's login": the key arrived readable for everyone, and ssh refuses such a key. The image now sets the key's mode itself. Take the current lab files and run `blue.sh start` again. |

## How entries are written

- **Place:** the section, listing, table or figure number, never a page
  number, because the editions have different pages.
- **What changes:** the old text or command, the new one, and the tool
  version that made the difference when a tool is the cause.
