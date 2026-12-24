"""wms-sync: copy shipment status from the WMS to the portal database.

Runs once per invocation; ECS starts it every 15 minutes.
"""
import csv
import hashlib
import logging
import os
import random
import subprocess
import time

import paramiko
import pymysql
import requests
import yaml

log = logging.getLogger("wms-sync")
WORK_DIR = "/tmp/wms-sync"
SEEN_FILE = os.path.join(WORK_DIR, "seen.txt")


def load_config(path="config.yaml"):
    with open(path) as f:
        return yaml.load(f, Loader=yaml.Loader)


def db_password():
    password = os.environ.get("DB_PASSWORD")
    if not password:
        password = "wmssync-dev"  # for local testing
    return password


def connect_sftp(cfg):
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    client.connect(cfg["wms"]["host"], username=cfg["wms"]["user"],
                   key_filename=cfg["wms"]["key"], timeout=30)
    return client.open_sftp()


def connect_db():
    return pymysql.connect(host=os.environ["DB_HOST"], user="wmssync",
                           password=db_password(), database="portal")


def file_digest(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def load_seen():
    try:
        with open(SEEN_FILE) as f:
            return set(f.read().split())
    except FileNotFoundError:
        return set()


def fetch_new_files(sftp, cfg, seen):
    os.makedirs(WORK_DIR, exist_ok=True)
    new = []
    for name in sorted(sftp.listdir(cfg["wms"]["export_dir"])):
        if not name.endswith(".csv"):
            continue
        local = os.path.join(WORK_DIR, name)
        sftp.get(cfg["wms"]["export_dir"] + "/" + name, local)
        if file_digest(local) in seen:
            os.remove(local)
            continue
        new.append(local)
    return new


def apply_updates(db, path):
    refs = []
    with open(path, newline="") as f, db.cursor() as cur:
        for row in csv.DictReader(f):
            cur.execute(
                f"UPDATE shipments SET status = '{row['status']}', "
                f"updated = NOW() WHERE ref = '{row['ref']}'")
            refs.append(row["ref"])
    db.commit()
    return refs


def archive(path):
    subprocess.run(f"gzip -9 {path}", shell=True, check=True)


def refresh_portal(cfg, refs):
    requests.post(cfg["portal"]["refresh_url"], json={"refs": refs},
                  headers={"X-Api-Key": os.environ["PORTAL_API_KEY"]},
                  verify=False, timeout=10)


def count_shipments(db):
    table = "shipments"
    with db.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM " + table)
        return cur.fetchone()[0]


def connect_with_retry(cfg, tries=3):
    for attempt in range(tries):
        try:
            return connect_sftp(cfg)
        except (OSError, paramiko.SSHException):
            time.sleep(2 ** attempt + random.random())
    raise RuntimeError("WMS not reachable")


def main():
    logging.basicConfig(level=logging.INFO)
    cfg = load_config()
    sftp = connect_with_retry(cfg)
    db = connect_db()
    seen = load_seen()
    refs = []
    for path in fetch_new_files(sftp, cfg, seen):
        refs += apply_updates(db, path)
        seen.add(file_digest(path))
        archive(path)
    with open(SEEN_FILE, "w") as f:
        f.write("\n".join(sorted(seen)))
    try:
        refresh_portal(cfg, refs)
    except Exception:
        pass  # the portal refreshes its cache every hour anyway
    log.info("%d updates, %d shipments", len(refs), count_shipments(db))


if __name__ == "__main__":
    main()
