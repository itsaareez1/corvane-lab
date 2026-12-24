#!/bin/bash
# Download pwndbg (about 106 MB) into a Docker volume and compare it with
# the checksum that the project published.
set -e
V=2026.10.28
A=$(docker version --format '{{.Server.Arch}}')
case $A in
  arm64) P=arm64
    H=e9be66991de166f6f48b7a63ebb7d43092891c9a65f3a62e436957e7a85002b3 ;;
  amd64) P=x86_64
    H=17049a23ba8cbcf4780c4bc9b4aeb519f2801ceabe7304b55d3d622acca03b8c ;;
  *) echo "no pwndbg build for $A" >&2; exit 1 ;;
esac
docker volume create corvane_vr_tools > /dev/null
F=pwndbg_${V}_$P-portable.tar.xz
docker run --rm -v corvane_vr_tools:/t --entrypoint bash \
  corvane-kali:latest -c '
set -e; cd /t
curl -fsSLO "https://github.com/pwndbg/pwndbg/releases/download/$1/$2"
echo "$3  $2" | sha256sum -c' _ "$V" "$F" "$H"
# Kali has no xz here, the workbench has
docker run --rm -u root -v corvane_vr_tools:/t corvane-bench:latest \
  sh -c "cd /t && tar --no-same-owner -xJf $F && rm $F && ls"
