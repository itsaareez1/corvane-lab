#!/usr/bin/env bash
# rolecheck.sh: request every path in a list as each of several
# accounts, and print the status codes as a grid, one row per path.
#   ./rolecheck.sh endpoints.txt anon adam alice ben
# "anon" means no session. Any other name signs in with NAME.json.
# GET requests only, and it signs every account out at the end.
# A status code is a lead, not a result: a 200 can still be the
# right answer, or a wrong one. Look at the body before you decide.
# LAB ONLY.
P=${P:-https://portal.corvane.example}
list=$1; shift
jars=$(mktemp -d)   # its own sessions, apart from yours
for who in "$@"; do
  [ "$who" = anon ] && continue
  curl -s -o /dev/null -c "$jars/$who" -H "Content-Type: application/json" \
    -d @"$who.json" "$P/api/login"
done
{ printf '%-44s' "PATH"; printf '%-7s' "$@"; echo
grep -v -e '^#' -e '^$' "$list" | while read -r path; do
  printf '%-44s' "$path"
  for who in "$@"; do
    jar=(); [ "$who" != anon ] && jar=(-b "$jars/$who")
    printf '%-7s' "$(curl -s -o /dev/null -w '%{http_code}' \
      "${jar[@]}" "$P$path")"
  done
  echo
done; } | sed 's/ *$//'
for who in "$@"; do
  [ "$who" = anon ] && continue
  curl -s -o /dev/null -b "$jars/$who" -X POST "$P/api/logout"
done
rm -rf "$jars"
