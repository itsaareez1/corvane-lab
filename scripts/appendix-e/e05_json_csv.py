"""Read JSON, write CSV."""
import csv
import json
import sys

data = json.loads('[{"host": "sftp02", "port": 22, "state": "open"},'
                  ' {"host": "ns01", "port": 53, "state": "open"}]')
writer = csv.DictWriter(sys.stdout,
                        fieldnames=["host", "port", "state"])
writer.writeheader()
writer.writerows(data)
