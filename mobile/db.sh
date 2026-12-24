#!/bin/bash
# Ask the app's database on the lab's phone:  db.sh "SELECT ..."
cd "$(dirname "$0")" && source env.sh
echo "$1;" | adb shell su 0 sqlite3 \
  "/data/data/example.corvane.driver/databases/stops.db"
