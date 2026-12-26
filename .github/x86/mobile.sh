#!/bin/bash
# Chapter 30: the Android half of the mobile lab, with Google's emulator
# on the runner. The iPhone half needs a Mac and isn't part of this.
# The runner comes with Google's Android tools and their licenses
# accepted by GitHub; this script accepts nothing and stops if asked.
. "$(dirname "$0")/lib.sh"
cd ../mobile || exit 1
export ANDROID_HOME=${ANDROID_HOME:-/usr/local/lib/android/sdk}

ch30() {
  # The emulator needs the processor's virtualization.
  echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' |
    sudo tee /etc/udev/rules.d/99-kvm4all.rules > /dev/null
  sudo udevadm control --reload-rules
  sudo udevadm trigger --name-match=kvm
  sudo apt-get install -y -qq python3-venv lsof > /dev/null
  # README, step 2
  "$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager" --install \
    platform-tools emulator "build-tools;36.0.0" "platforms;android-35" \
    "system-images;android-35;google_apis;x86_64" < /dev/null
  ./fetch.sh
  ./build.sh
  source env.sh
  timeout 1500 ./phone.sh start
  timeout 600 ./reset.sh
  echo "emulator $(sed -n 's/^Pkg.Revision=//p' \
    "$ANDROID_HOME/emulator/source.properties"), system image revision" \
    "$(sed -n 's/^Pkg.Revision=//p' "$ANDROID_HOME"/system-images/android-35/google_apis/x86_64/source.properties)," \
    "build tools $(basename "$BT"), jadx $(jadx --version)," \
    "Frida $(frida --version), $(java -version 2>&1 | head -1)"
}
diag_ch30() {
  tail -n 30 .phone/log.txt; tail -n 10 .phone/server.log
}

lab ch30 120 ./check.sh
finish
