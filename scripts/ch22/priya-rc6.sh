#!/bin/bash
# priya-rc6.sh: Priya's release 2.15.0-rc6 at 12:50, as a branch of
# corvane/shop (release/2.15.0-rc6) with Wednesday's fixes. Run it from
# corvane-lab/lab on your computer: ../scripts/ch22/priya-rc6.sh
# Then put rc6 on the test copy with compose.ch22-rc6.yaml. It signs
# in as Priya with her lab password. LAB ONLY.
set -eu
docker exec ci-git rm -rf /tmp/rc6
docker exec ci-git mkdir -p /tmp/rc6
docker cp portal-rc6/app/shop.py ci-git:/tmp/rc6/shop.py
docker cp portal-rc6/app/shop_ws.py ci-git:/tmp/rc6/shop_ws.py
docker exec -i ci-git sh -c '
set -e
pw=$(jq -r ".users[] | select(.username == \"priya\") | .password")
cd /tmp/rc6
git clone -q "https://priya:$pw@git.lab.test/corvane/shop.git" shop
cd shop
git switch -q -c release/2.15.0-rc6
cp ../shop.py ../shop_ws.py shop/
git add shop
git -c user.name="Priya Nandakumar" -c user.email=priya@corvane.example \
  commit -q -m "Release 2.15.0-rc6: fixes for F55 to F58 and F60 to F62"
git push -q origin release/2.15.0-rc6 2>/dev/null
git log -1 --format="%h %s"
cd / && rm -rf /tmp/rc6' < ci/seed/accounts.json
