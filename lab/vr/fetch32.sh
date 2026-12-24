#!/bin/bash
# Chapter 32: download Ghidra (570 MB) and Java (140 MB) into a Docker
# volume, compare both with their published checksums, and build the parts
# of Ghidra that its makers don't ship for this kind of processor.
set -e
V=12.2 D=20261016
GS=2c2cd776db3c1f6a097ba418922378ac3649cadd5e844a6f5f088ae628a7be67
J=25.0.5.1%2B2 JF=25.0.5.1_2
A=$(docker version --format '{{.Server.Arch}}')
case $A in
  arm64) P=aarch64
    JS=c37879e0d08eeb1baa69fcbb7758cd455b7b1c0ceab1e2a136ccb1713c530984 ;;
  amd64) P=x64
    JS=760f91b22c3efc9bd1b64ff950598231be82928cc807e30691a0e7a2995a62c0 ;;
  *) echo "no Java build for $A" >&2; exit 1 ;;
esac
docker volume create corvane_re_tools > /dev/null
docker run --rm -v corvane_re_tools:/t --entrypoint bash \
  corvane-kali:latest -c '
set -e; cd /t
G=https://github.com/NationalSecurityAgency/ghidra/releases/download
T=https://github.com/adoptium/temurin25-binaries/releases/download
curl -fsSL -o g.zip "$G/Ghidra_$1_build/ghidra_$1_PUBLIC_$2.zip"
echo "$3  g.zip" | sha256sum -c
curl -fsSL -o j.tgz "$T/jdk-$4/OpenJDK25U-jdk_$6_linux_hotspot_$5.tar.gz"
echo "$7  j.tgz" | sha256sum -c
unzip -q g.zip; mv ghidra_* ghidra
mkdir -p java; tar --no-same-owner --strip-components 1 -xzf j.tgz -C java
rm g.zip j.tgz
' _ "$V" "$D" "$GS" "$J" "$JF" "$P" "$JS"
[ "$A" = amd64 ] || "$(dirname "$0")/build-decompiler.sh"
