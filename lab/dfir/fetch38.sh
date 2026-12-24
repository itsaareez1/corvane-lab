#!/bin/bash
# fetch38.sh: Chapter 38's downloads, checked against the
# fingerprints that were noted when the chapter was written.
#   1. Debian 13 "genericcloud" image, build 20261209-2687 (344 MB):
#      the virtual machine that plays the workstation tw-ws07.
#   2. Volatility's symbol file for that image's kernel (2.2 MB), from
#      the community collection Abyss-W4tcher/volatility3-symbols.
#   3. Debian's packages strace and libunwind8 for that machine (1.5 MB).
# All go into dl/ next to this script. Nothing is downloaded twice.
set -e
cd "$(dirname "$0")"; mkdir -p dl; cd dl
B=20261209-2687
IMG=debian-13-genericcloud-amd64-$B.qcow2
ISF=Debian_6.12.121+deb13-cloud-amd64_6.12.121-1_amd64.json.xz
get() {   # get FILE URL sha512|sha256 FINGERPRINT
  if [ ! -s "$1" ]; then
    echo "fetching $1"; curl -fL -sS --retry 3 -o "$1.part" "$2"
    mv "$1.part" "$1"
  fi
  echo "$4  $1" | ${3}sum -c --quiet - || {
    echo "$1: the fingerprint doesn't match. Delete it and try again;"
    echo "if it still doesn't match, don't use the file."; exit 1; }
}
get "$IMG" "https://cloud.debian.org/images/cloud/trixie/$B/$IMG" sha512 \
5edd7292735159fc16780bd3a4316e35a3efd1cfd0bf4f8696ebb59142c764d793a4b274bbae704c7cf63b8de8dc8bff03ac8ec2c4f6e1d5e7bd0d13607afb9b
get "$ISF" "https://github.com/Abyss-W4tcher/volatility3-symbols/releases/download/isf-Debian-amd64-6.12.121/${ISF//+/%2B}" sha256 \
7cede1bbab63d27d1233a44a70221a56ceb71a00cbd758fce7551ad9c09cb730
# strace for the virtual machine, which never goes online itself.
D=https://deb.debian.org/debian/pool/main
get strace_6.13+ds-1_amd64.deb "$D/s/strace/strace_6.13+ds-1_amd64.deb" \
  sha256 cae290b67cf835350a2cde58ca332256fba475784b3e02a9a8677d73eaf47511
get libunwind8_1.8.1-0.1_amd64.deb \
  "$D/libu/libunwind/libunwind8_1.8.1-0.1_amd64.deb" \
  sha256 db21a86dd05c93413f0ef36282a9c64d32410d240f332273a53be1408bec1f62
echo "downloads are in place"
