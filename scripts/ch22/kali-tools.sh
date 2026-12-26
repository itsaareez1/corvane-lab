#!/bin/bash
# kali-tools.sh: adds Chapter 22's tools to your running Kali from the
# files ci/fetch.sh downloaded: Semgrep 1.190.0 (in its own Python
# environment, /opt/semgrep), cosign v3.1.7 and Trivy's database.
# Nothing is downloaded. It also points Sigstore's public servers at
# 127.0.0.1 inside Kali, so no cosign command in this chapter can
# reach them by mistake. Run it from corvane-lab/lab on your computer:
#   ../scripts/ch22/kali-tools.sh
set -eu
# arm64 or amd64: the kind of processor Docker runs on
ARCH=${ARCH:-$(docker version --format '{{.Server.Arch}}')}
D=ci/downloads
docker cp $D/semgrep kali:/tmp/semgrep
docker cp $D/cosign-linux-$ARCH kali:/usr/local/bin/cosign
docker exec kali mkdir -p /root/.cache/trivy/db
docker cp $D/trivy-db/db.tar.gz kali:/tmp/trivy-db.tar.gz
docker exec kali bash -c '
chmod 755 /usr/local/bin/cosign
python3 -m venv /opt/semgrep
/opt/semgrep/bin/pip install -q --no-index --find-links /tmp/semgrep semgrep==1.190.0
ln -sf /opt/semgrep/bin/semgrep /usr/local/bin/semgrep
tar -xzf /tmp/trivy-db.tar.gz -C /root/.cache/trivy/db
rm -rf /tmp/semgrep /tmp/trivy-db.tar.gz
grep -q "sigstore.dev" /etc/hosts || for h in sigstore.dev \
  tuf-repo-cdn.sigstore.dev rekor.sigstore.dev fulcio.sigstore.dev \
  timestamp.sigstore.dev oauth2.sigstore.dev; do
  echo "127.0.0.1 $h" >> /etc/hosts
done'
echo "Kali has Semgrep, cosign and Trivy's database."
