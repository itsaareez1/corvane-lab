#!/usr/bin/env bash
# make_ch07_data.sh: builds Chapter 7's password data.
#  - ../scripts/ch07/portal-v1-users.csv: a sample of the old carrier
#    portal's user table, for the practical lab.
#  - site/carriers/backup/: Range Challenge 7, served by the legacy
#    site on web01:8443.
# The repository already contains the output; run this only to
# rebuild it. bcrypt salts are random, so hashes change each run.
# LAB USE ONLY. Run from corvane-lab/lab with the Chapter 7 Kali image.
set -eu
cd "$(dirname "$0")"
mkdir -p site/carriers/backup
docker run --rm -v "$PWD/site/carriers/backup:/out" \
  -v "$PWD/../../scripts/ch07:/s" corvane-kali sh -c '
python3 - <<"PY"
import bcrypt, hashlib
md5 = lambda p: hashlib.md5(p.encode()).hexdigest()
sha1 = lambda p: hashlib.sha1(p.encode()).hexdigest()
bc = lambda p: bcrypt.hashpw(p.encode(), bcrypt.gensalt(10)).decode()
rows = [
    ("velox-ops", md5("password1")), ("nordfrakt", md5("summer")),
    ("baltic-line", md5("password1")), ("kestrel", md5("trucker")),
    ("harbourside", md5("diesel")), ("m.lindqvist", md5("Tq7#rLm2@vX9e")),
    ("northway", md5("monkey123")),
    ("s.whitlow", sha1("welcome1")), ("eastgate", sha1("captain")),
    ("d.okafor", sha1("pL4!xV9#mQ2wz")),
    ("p.nandakumar", bc("Gv8@kT3!rZ6qn")), ("tidewater", bc("letmein")),
    ("crestline", bc("dragon")),
]
with open("/s/portal-v1-users.csv", "w") as f:
    f.write("username,password_hash\n")
    for u, h in rows:
        f.write(f"{u},{h}\n")
with open("/out/archive-users.csv", "w") as f:
    f.write("username,md5\n")
    for u, p in [("archive-admin", "Xr9!vQ2@mL7pt"),
                 ("svc-archive", "winter1"),
                 ("backup-ro", "Hb5#nW8!cK3yd")]:
        f.write(f"{u},{md5(p)}\n")
PY
cd /tmp && mkdir -p manifests-2019 && cd manifests-2019
echo Q09SVkFORXt1bnNhbHRlZF9tZDVfZmFsbHNfZmFzdH0= | base64 -d > flag.txt
echo >> flag.txt
printf "carrier,manifests\nvelox,412\nnordfrakt,389\n" > summary.csv
cd /tmp && tar -czf manifests-2019.tar.gz manifests-2019
openssl enc -aes-256-cbc -pbkdf2 -salt -pass pass:winter1 \
  -in manifests-2019.tar.gz -out /out/manifests-2019.tar.gz.enc
cat > /out/README.txt <<"T"
Carrier portal archive, exported March 2019.
The archive is encrypted with the svc-archive password
(openssl enc -aes-256-cbc -pbkdf2). Ask ops if you need it.
T
'
ls -l site/carriers/backup ../../scripts/ch07/portal-v1-users.csv
