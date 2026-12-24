"""shop_migrate.py: creates the shop's database and loads the test
copy's data, then exits. The shop container runs it before starting.
Safe to run more than once. Lab data, all made up.
LAB ONLY: the administrator password is the lab's published one.
"""
import os
import time

import pymysql

SCHEMA = [
    "CREATE DATABASE IF NOT EXISTS shop",
    """CREATE TABLE IF NOT EXISTS shop.products (
         sku            VARCHAR(20) PRIMARY KEY,
         name           VARCHAR(80) NOT NULL,
         unit           VARCHAR(40) NOT NULL,
         list_price_eur DECIMAL(10,2) NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS shop.contract_prices (
         customer_id INT UNSIGNED NOT NULL,
         sku         VARCHAR(20) NOT NULL,
         price_eur   DECIMAL(10,2) NOT NULL,
         PRIMARY KEY (customer_id, sku))""",
    """CREATE TABLE IF NOT EXISTS shop.addresses (
         customer_id INT UNSIGNED PRIMARY KEY,
         deliver_to  VARCHAR(200) NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS shop.balances (
         customer_id INT UNSIGNED PRIMARY KEY,
         balance_eur DECIMAL(10,2) NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS shop.vouchers (
         code        VARCHAR(20) PRIMARY KEY,
         customer_id INT UNSIGNED NOT NULL,
         amount_eur  DECIMAL(10,2) NOT NULL,
         status      VARCHAR(12) NOT NULL,
         redeemed_at DATETIME NULL)""",
    """CREATE TABLE IF NOT EXISTS shop.cart_lines (
         user_id INT UNSIGNED NOT NULL,
         sku     VARCHAR(20) NOT NULL,
         qty     INT NOT NULL,
         PRIMARY KEY (user_id, sku))""",
    """CREATE TABLE IF NOT EXISTS shop.orders (
         id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
         customer_id INT UNSIGNED NOT NULL,
         user_id     INT UNSIGNED NOT NULL,
         status      VARCHAR(20) NOT NULL,
         total_eur   DECIMAL(10,2) NOT NULL,
         deliver_to  VARCHAR(200) NOT NULL,
         pay_session VARCHAR(40) NULL,
         paid_by     VARCHAR(10) NULL,
         paid_at     DATETIME NULL,
         fulfilment  VARCHAR(120) NULL,
         created_at  DATETIME NOT NULL) AUTO_INCREMENT = 5001""",
    """CREATE TABLE IF NOT EXISTS shop.order_lines (
         order_id  INT UNSIGNED NOT NULL,
         sku       VARCHAR(20) NOT NULL,
         qty       INT NOT NULL,
         price_eur DECIMAL(10,2) NOT NULL,
         PRIMARY KEY (order_id, sku))""",
    """CREATE TABLE IF NOT EXISTS shop.uploads (
         id           CHAR(12) PRIMARY KEY,
         customer_id  INT UNSIGNED NOT NULL,
         filename     VARCHAR(120) NOT NULL,
         content_type VARCHAR(120) NOT NULL,
         data         MEDIUMBLOB NOT NULL,
         created_at   DATETIME NOT NULL)""",
    "CREATE USER IF NOT EXISTS 'shop'@'%' IDENTIFIED BY 'shop-lab-db-2027'",
    "GRANT SELECT, INSERT, UPDATE, DELETE ON shop.* TO 'shop'@'%'",
    "GRANT SELECT ON portal.sessions TO 'shop'@'%'",
    "GRANT SELECT ON portal.users TO 'shop'@'%'",
    "GRANT SELECT ON portal.customers TO 'shop'@'%'",
]

PRODUCTS = [
    ("BOX-M", "Cardboard boxes, medium", "bundle of 20", "18.00"),
    ("LBL-100", "Prepaid parcel labels, Norway", "pack of 100", "450.00"),
    ("LBL-EU", "Prepaid parcel labels, EU", "pack of 25", "240.00"),
    ("ROLL-CL", "Label rolls printed with your logo", "1,000 labels",
     "65.00"),
    ("TAPE-6", "Packing tape", "6 rolls", "9.90"),
    ("WRAP-500", "Pallet stretch wrap", "500 m roll", "24.50"),
]
CONTRACT = [
    (10231, "LBL-100", "360.00"), (10231, "LBL-EU", "199.00"),
    (10231, "WRAP-500", "19.80"), (10577, "LBL-100", "382.50"),
    (10577, "BOX-M", "15.20"), (10702, "LBL-EU", "211.00"),
    (90001, "LBL-100", "395.00"), (90001, "WRAP-500", "21.00"),
    (90002, "LBL-100", "410.00"), (90002, "BOX-M", "16.50"),
]
ADDRESSES = [
    (10231, "Brightwell Retail Group, Unit 4, Halden Logistics Park"),
    (90001, "Pentest Company A, Storgata 1, 0155 Oslo"),
    (90002, "Pentest Company B, Industriveien 4, 1781 Halden"),
]
VOUCHERS = [
    ("CN-10231-0041", 10231, "310.00", "issued"),
    ("CN-10577-0012", 10577, "45.00", "issued"),
    ("CN-90001-0003", 90001, "75.00", "issued"),
    ("CN-90002-0005", 90002, "30.00", "redeemed"),
    ("CN-90002-0006", 90002, "120.00", "issued"),
    ("CN-90002-0007", 90002, "50.00", "issued"),
]
ORDERS = [  # id, customer, user, status, total, by, deliver_to
    (5001, 10231, 0, "shipped", "1839.60", "card",
     "Brightwell Retail Group, Unit 4, Halden Logistics Park"),
    (5002, 10577, 0, "shipped", "765.00", "card",
     "Mosvik Seafood AS, Kaiveien 2, 7900 Rorvik"),
    (5003, 10702, 0, "paid", "422.00", "card",
     "Ribe Tekstil A/S, Industrivej 8, 6760 Ribe"),
    (5004, 90001, 21, "paid", "416.00", "card",
     "Pentest Company A, Storgata 1, 0155 Oslo"),
    (5005, 90002, 23, "paid", "443.00", "card",
     "Pentest Company B, Industriveien 4, 1781 Halden"),
]
LINES = [(5001, "LBL-100", 5, "360.00"), (5001, "WRAP-500", 2, "19.80"),
         (5002, "LBL-100", 2, "382.50"), (5003, "LBL-EU", 2, "211.00"),
         (5004, "LBL-100", 1, "395.00"), (5004, "WRAP-500", 1, "21.00"),
         (5005, "LBL-100", 1, "410.00"), (5005, "BOX-M", 2, "16.50")]

for attempt in range(60):
    try:
        conn = pymysql.connect(host=os.environ.get("DB_HOST", "10.10.72.30"),
                               user="root",
                               password=os.environ["DB_ADMIN_PASSWORD"],
                               autocommit=True)
        break
    except pymysql.err.OperationalError:
        time.sleep(2)
with conn.cursor() as cur:
    for sql in SCHEMA:
        cur.execute(sql)
    cur.executemany("INSERT IGNORE INTO shop.products VALUES"
                    " (%s, %s, %s, %s)", PRODUCTS)
    cur.executemany("INSERT IGNORE INTO shop.contract_prices VALUES"
                    " (%s, %s, %s)", CONTRACT)
    cur.executemany("INSERT IGNORE INTO shop.addresses VALUES (%s, %s)",
                    ADDRESSES)
    cur.executemany("INSERT IGNORE INTO shop.balances VALUES (%s, 0)",
                    [(c,) for c, _ in ADDRESSES])
    cur.executemany("INSERT IGNORE INTO shop.vouchers (code, customer_id,"
                    " amount_eur, status) VALUES (%s, %s, %s, %s)",
                    VOUCHERS)
    cur.executemany("INSERT IGNORE INTO shop.orders (id, customer_id,"
                    " user_id, status, total_eur, paid_by, deliver_to,"
                    " paid_at, created_at) VALUES (%s, %s, %s, %s, %s, %s,"
                    " %s, '2027-03-01 10:00', '2027-03-01 09:58')", ORDERS)
    cur.executemany("INSERT IGNORE INTO shop.order_lines VALUES"
                    " (%s, %s, %s, %s)", LINES)
print("shop-migrate: done")
