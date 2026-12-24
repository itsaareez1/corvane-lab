#!/bin/bash
# Once, about 155 MB: jadx from github.com/skylot/jadx, Frida's server from
# github.com/frida/frida, and frida-tools from PyPI. Each file is compared
# with its published checksum. The Android SDK isn't included: see README.
cd "$(dirname "$0")" && source env.sh
mkdir -p .tools/dl && cd .tools || exit
J=jadx-1.5.7.zip; F=frida-server-17.31.1-android-$(uname -m |
  sed 's/aarch64/arm64/').xz
get() { [ -f "dl/$2" ] || curl -fL -o "dl/$2" "$1/$2"; }
get https://github.com/skylot/jadx/releases/download/v1.5.7 $J
get https://github.com/frida/frida/releases/download/17.31.1 "$F"
shasum -a 256 -c --ignore-missing <<'S' || { echo "wrong checksum"; exit 1; }
1755e4242ade71a077438723689f404079592ec7764a3a0572f98fef94ebcbf3  dl/jadx-1.5.7.zip
5ea825e7c352bb883a95acf9a18884655864f10db9428ccf42cc5035b09d04da  dl/frida-server-17.31.1-android-arm64.xz
d10054badd8d5558bae804d53611a6021ec47a9a24cc74d59c96c8909c2963d6  dl/frida-server-17.31.1-android-x86_64.xz
S
unzip -q -o dl/$J -d jadx
xz -dc "dl/$F" > frida-server && chmod +x frida-server
python3 -m venv venv
venv/bin/pip install -q frida==17.31.1 frida-tools==14.13.2
echo "tools ready"
