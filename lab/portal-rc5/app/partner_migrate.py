"""partner_migrate.py: the Partner API's database migration job.

Creates the partnerapi database and its tables, gives the partnerapi
user access to them, and loads the test copy's data. Safe to run more
than once. Kubernetes runs it as a Job before each release; the lab
runs it as the partner-migrate service. Lab data, all made up.
LAB ONLY: the administrator password is the lab's published one.
"""
import hashlib
import os
import time

import pymysql

SCHEMA = [
    "CREATE DATABASE IF NOT EXISTS partnerapi",
    """CREATE TABLE IF NOT EXISTS partnerapi.clients (
         client_id     VARCHAR(40) PRIMARY KEY,
         name          VARCHAR(80) NOT NULL,
         customer_id   INT UNSIGNED NULL,
         scopes        VARCHAR(200) NOT NULL,
         secret_sha256 CHAR(64) NOT NULL,
         created_at    DATETIME NOT NULL,
         last_used_at  DATETIME NULL,
         last_ip       VARCHAR(45) NULL)""",
    """CREATE TABLE IF NOT EXISTS partnerapi.v1_keys (
         key_sha256    CHAR(64) PRIMARY KEY,
         name          VARCHAR(80) NOT NULL,
         customer_id   INT UNSIGNED NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS partnerapi.shipment_costs (
         ref              VARCHAR(20) PRIMARY KEY,
         carrier_cost_eur DECIMAL(10,2) NOT NULL,
         margin_pct       DECIMAL(5,1) NOT NULL,
         sales_owner      VARCHAR(80) NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS partnerapi.bookings (
         id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
         customer_id INT UNSIGNED NOT NULL,
         collect     DATE NOT NULL,
         origin      VARCHAR(80) NOT NULL,
         destination VARCHAR(80) NOT NULL,
         pallets     INT NOT NULL,
         price_eur   DECIMAL(10,2) NOT NULL,
         status      VARCHAR(20) NOT NULL,
         created_by  VARCHAR(40) NOT NULL,
         created_at  DATETIME NOT NULL) AUTO_INCREMENT = 4101""",
    "GRANT SELECT, INSERT, UPDATE, DELETE ON partnerapi.*"
    " TO 'partnerapi'@'%'",
]

# Only hashes are stored. The two test clients' secrets are in the
# testers' fixture files; nobody has the others.
CLIENTS = [
    ("brw-erp-01", "Brightwell Retail Group ERP", 10231,
     "shipments:read bookings:write",
     "68d6caf9f5a23670e3d61698e99e3c7b6331c4c265d51e94f6f2dbcdc787c6fe",
     "2024-10-14 10:02:00", "2026-12-20 23:58:00", "198.51.100.23"),
    ("cva-erp-test", "Pentest Company A ERP (test)", 90001,
     "shipments:read bookings:write",
     "0e904e4a7910bb7a7e3388af94a3c41a4783419097488134fa2245d35c90d062",
     "2026-12-18 16:20:00", None, None),
    ("cvb-erp-test", "Pentest Company B ERP (test)", 90002,
     "shipments:read bookings:write",
     "167eb41265542e7b6c6c38d0875a0125cf25ac7a633bd062fb6efd5669845fc4",
     "2026-12-18 16:21:00", None, None),
    ("fin-dash", "Corvane finance dashboard", None,
     "shipments:read admin",
     "845f486a08b2f6e8892d955fb4433cc8b018c3ab4f6b4089cf8442b9e99f29c7",
     "2024-11-02 09:15:00", "2026-12-21 06:00:00", "10.20.4.17"),
    ("kra-sap-prod", "Kranich Elektro GmbH SAP", 10467,
     "shipments:read bookings:write",
     "a4e718457e3d450861db15a14baf4112fc9ccca33872e3fd299492f0776636e8",
     "2025-02-20 13:40:00", "2026-12-21 05:31:00", "192.0.2.144"),
    ("lar-wms", "Larkspur Pharmacies Ltd WMS", 10509,
     "shipments:read",
     "29c7638f90512b0194b720ae7cc892e8033023c07427be93b548dd27bd115bd6",
     "2025-06-03 08:05:00", "2026-12-20 22:10:00", "203.0.113.200"),
    ("ops-tools", "Corvane operations tools", None,
     "shipments:read bookings:write admin",
     "3a83d9cb8ea67b7f898fa6abb05b8d9f5378dc51b89aa7a7b1dc3de3030eeb2f",
     "2024-10-01 12:00:00", "2026-12-20 17:44:00", "10.20.4.9"),
]
V1_KEYS = [
    ("ffb377e8e7494e15a58313e3648f9e60743ca5a6b22168960e308757c72f4048",
     "Brightwell v1 integration", 10231),
    ("9dc8cf8fa3c6b2e07e57a920fde5b5d2785141fb6fc1ccd64d3ff9600755810c",
     "Larkspur v1 integration", 10509),
]
SALES = ("e.berg@corvane.example", "j.osei@corvane.example",
         "m.haugen@corvane.example")
OLD_BOOKINGS = [   # other customers' bookings, so the IDs look lived-in
    (10231, "2027-01-11", "Leeds", "Rotterdam", 6, "509.00", "confirmed",
     "brw-erp-01"),
    (10467, "2027-01-12", "Hamburg", "Oslo", 12, "758.00", "confirmed",
     "kra-sap-prod"),
    (10231, "2027-01-13", "Manchester", "Aarhus", 4, "426.00", "quoted",
     "brw-erp-01"),
]


def connect():
    for _ in range(30):
        try:
            return pymysql.connect(
                host=os.environ.get("DB_HOST", "10.10.72.30"), user="root",
                password=os.environ["DB_ADMIN_PASSWORD"], autocommit=True)
        except pymysql.err.OperationalError:
            time.sleep(2)
    raise SystemExit("partner-migrate: the database never answered")


def cost(ref):
    """A made-up but stable cost and margin for each shipment."""
    h = hashlib.sha256(ref.encode()).digest()
    return (180 + (h[0] * 256 + h[1]) % 1200, 8 + h[2] % 170 / 10,
            SALES[h[3] % len(SALES)])


def main():
    conn = connect()
    with conn.cursor() as cur:
        for sql in SCHEMA:
            cur.execute(sql)
        cur.executemany(
            "INSERT IGNORE INTO partnerapi.clients VALUES"
            " (%s, %s, %s, %s, %s, %s, %s, %s)", CLIENTS)
        cur.executemany("INSERT IGNORE INTO partnerapi.v1_keys VALUES"
                        " (%s, %s, %s)", V1_KEYS)
        cur.execute("SELECT ref FROM portal.shipments")
        cur.executemany(
            "INSERT IGNORE INTO partnerapi.shipment_costs VALUES"
            " (%s, %s, %s, %s)",
            [(ref, *cost(ref)) for (ref,) in cur.fetchall()])
        cur.execute("SELECT COUNT(*) FROM partnerapi.bookings")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO partnerapi.bookings (customer_id, collect,"
                " origin, destination, pallets, price_eur, status,"
                " created_by, created_at) VALUES (%s, %s, %s, %s, %s,"
                " %s, %s, %s, '2026-12-18 15:00:00')", OLD_BOOKINGS)
    print("partner-migrate: done")


if __name__ == "__main__":
    main()
