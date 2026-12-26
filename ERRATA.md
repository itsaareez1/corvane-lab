# Errata and tool changes

Corrections to the printed books, and notes on tools that changed after
printing. Newest first within each volume.

To report one, send a WhatsApp message to +92 304 1280395 with the volume, the chapter,
the section or listing number, and what you saw.

| Date | Volume | Chapter | Place | What changes |
|---|---|---|---|---|
| 2026-12-26 | 1 | 13 | Update the Lab, "Corvane's Changes" | The lab file changed (see Chapter 2, below). To go back to the Chapter 12 state, name the machines: `docker compose up -d vpn01 ns01 sftp02 stg-portal01` without the second file, then start ftp01 again. The plain `docker compose up -d` printed there no longer does it. |
| 2026-12-26 | 1 | 2 | "Start It"; Snapshots, Rollback and Lab Hygiene | The lab file now starts seven containers on a plain `docker compose up -d --build`: the six in the chapter and sftp01 (Chapter 4), and `verify_lab.sh` runs 22 checks. Kali shows a third interface, 10.10.97.99/24, used from Chapter 10. The machines of Chapters 10 to 12 have Compose profiles and start when those chapters name them. Once you have them, a plain `docker compose down` leaves them running; use `docker compose --profile "*" down`. |
| 2026-12-26 | 2 | 14 | Update the Lab | On an x86 computer the portal image didn't build, because one of the seven packages in `lab/portal/debs/` (bcrypt) is the ARM build. The build now fetches Debian's package of the same version there, so "nothing is downloaded" holds for ARM only. Take the current lab files. |
| 2026-12-26 | 2 | 21 | Update the Lab | On an x86 computer the label service's image didn't build: its build file named Java's ARM folder. Take the current lab files. |
| 2026-12-26 | 2 | 22 | Update the Lab | On an x86 computer `kali-tools.sh` looked for the ARM copy of cosign. It now asks Docker which processor it runs on. `ARCH=amd64` for `fetch.sh` and for the build stays as printed. |
| 2026-12-26 | 3 | 26 | When It Doesn't Work | New row: if `check.sh` fails only for `wap02` and the two devices on its network, the kernel read the radio rules before `wireless-regdb` was installed. On the Linux machine that runs Docker: `sudo iw reg reload`, then start the lab again. |
| 2026-12-26 | 4 | 37 | Update the Lab | With lab files downloaded from GitHub, `check.sh` failed at "the three servers answer Marta's login": the key arrived readable for everyone, and ssh refuses such a key. The image now sets the key's mode itself. Take the current lab files and run `blue.sh start` again. |

## How entries are written

- **Place:** the section, listing, table or figure number, never a page
  number, because the editions have different pages.
- **What changes:** the old text or command, the new one, and the tool
  version that made the difference when a tool is the cause.
