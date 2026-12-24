# wms-sync

Copies shipment status from the warehouse management system (WMS) to
the customer portal's database. Runs every 15 minutes as an Amazon ECS
scheduled task (see Priya's design note, item 9).

1. Download new status exports (CSV) from the WMS export folder over
   SFTP, as the read-only WMS account `svc-portal-sync`.
2. Update the `shipments` table as the database user `wmssync`.
3. Ask `portal-app` to refresh its cache for the changed shipments.

Built by a contractor in 2023; maintained by the portal team since
2024. Settings come from `config.yaml` and environment variables
(`DB_HOST`, `DB_PASSWORD`, `PORTAL_API_KEY`).

LAB ONLY: Corvane's code for Chapter 13. It has flaws on purpose.
