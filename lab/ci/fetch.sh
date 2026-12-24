#!/usr/bin/env bash
# fetch.sh: downloads what Chapter 22's lab needs into ci/downloads
# and checks each file against its published checksum. Run it from
# corvane-lab/lab/ci on your computer. About 410 MB.
#   Gitea 28.5.0 (the lab's stand-in for GitHub)      dl.gitea.com
#   Gitea Runner 6.2.1 (runs the workflows)             dl.gitea.com
#   cosign v3.1.7 (Sigstore signing)          github.com/sigstore
#   Trivy's vulnerability database            ghcr.io/aquasecurity
#   Semgrep 1.190.0 and its dependencies                 pypi.org
# Change ARCH to amd64 on an x86-64 computer. Run it again at any
# time: it downloads only what isn't there yet, and checks it all.
set -eu
ARCH=${ARCH:-arm64}
mkdir -p downloads && cd downloads
get() { [ -s "$(basename "$1")" ] || curl -fsSLO "$1"; }
G=https://dl.gitea.com
get $G/gitea/28.5.0/gitea-28.5.0-linux-$ARCH.xz
get $G/gitea/28.5.0/gitea-28.5.0-linux-$ARCH.xz.sha256
get $G/gitea-runner/6.2.1/gitea-runner-6.2.1-linux-$ARCH.xz
get $G/gitea-runner/6.2.1/gitea-runner-6.2.1-linux-$ARCH.xz.sha256
shasum -a 256 -c gitea-28.5.0-linux-$ARCH.xz.sha256
shasum -a 256 -c gitea-runner-6.2.1-linux-$ARCH.xz.sha256
xz -dkf gitea-28.5.0-linux-$ARCH.xz gitea-runner-6.2.1-linux-$ARCH.xz
C=https://github.com/sigstore/cosign/releases/download/v3.1.7
get $C/cosign-linux-$ARCH
get $C/cosign_checksums.txt
grep " cosign-linux-$ARCH\$" cosign_checksums.txt | shasum -a 256 -c
mkdir -p trivy-db && cd trivy-db
if [ ! -s db.tar.gz ] || [ ! -s manifest.json ]; then
T=$(curl -fsS 'https://ghcr.io/token?scope=repository:aquasecurity/trivy-db:pull' |
  python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -fsS -H "Authorization: Bearer $T" \
  -H 'Accept: application/vnd.oci.image.manifest.v1+json' \
  https://ghcr.io/v2/aquasecurity/trivy-db/manifests/2 > manifest.json
D=$(python3 -c 'import json; print(json.load(open("manifest.json"))["layers"][0]["digest"])')
for i in 1 2 3 4 5 6 7 8; do   # ghcr.io sometimes drops long downloads
  curl -fsSL -C - --max-time 300 -H "Authorization: Bearer $T" \
    -o db.tar.gz "https://ghcr.io/v2/aquasecurity/trivy-db/blobs/$D" && break
done
fi
D=$(python3 -c 'import json; print(json.load(open("manifest.json"))["layers"][0]["digest"])')
echo "${D#sha256:}  db.tar.gz" | shasum -a 256 -c
cd ..
P=manylinux_2_34_aarch64; [ "$ARCH" = amd64 ] && P=manylinux_2_34_x86_64
ls semgrep/semgrep-1.190.0-*.whl >/dev/null 2>&1 ||
python3 -m pip download semgrep==1.190.0 -d semgrep --only-binary=:all: \
  --python-version 3.14 --platform $P \
  --platform ${P/2_34/2_17} --platform ${P/_2_34/2014} -q
echo "All downloads checked."
