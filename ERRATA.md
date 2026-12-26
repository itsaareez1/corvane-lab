# Errata and tool changes

Corrections to the printed books, and notes on tools that changed after
printing. Newest first within each volume.

To report one, send a WhatsApp message to +92 304 1280395 with the volume, the chapter,
the section or listing number, and what you saw.

| Date | Volume | Chapter | Place | What changes |
|---|---|---|---|---|
| 2026-12-26 | 1 | 13 | Update the Lab, "Corvane's Changes" | The lab file changed (see Chapter 2, below). To go back to the Chapter 12 state, name the machines: `docker compose up -d vpn01 ns01 sftp02 stg-portal01` without the second file, then start ftp01 again. The plain `docker compose up -d` printed there no longer does it. |
| 2026-12-26 | 1 | 2 | "Start It"; Snapshots, Rollback and Lab Hygiene | The lab file now starts seven containers on a plain `docker compose up -d --build`: the six in the chapter and sftp01 (Chapter 4), and `verify_lab.sh` runs 22 checks. Kali shows a third interface, 10.10.97.99/24, used from Chapter 10. The machines of Chapters 10 to 12 have Compose profiles and start when those chapters name them. Once you have them, a plain `docker compose down` leaves them running; use `docker compose --profile "*" down`. |

## How entries are written

- **Place:** the section, listing, table or figure number, never a page
  number, because the editions have different pages.
- **What changes:** the old text or command, the new one, and the tool
  version that made the difference when a tool is the cause.
