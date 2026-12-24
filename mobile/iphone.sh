#!/bin/bash
# The iPhone half, on a Mac with Xcode:  iphone.sh build | start | stop | remove
# Uses its own simulated iPhone, kept in this folder.
cd "$(dirname "$0")" && source env.sh
sim() { xcrun simctl --set "$PWD/.phone/ios" "$@"; }; N=corvane30; A=example.corvane.driver
case $1 in
build)
  P=.phone/ipa/Payload/CorvaneDriver.app; rm -rf .phone/ipa; mkdir -p $P out
  xcrun -sdk iphonesimulator swiftc -O -parse-as-library ios/App.swift \
    -target "$(uname -m | sed s/aarch64/arm64/)-apple-ios17.0-simulator" \
    -o $P/CorvaneDriver
  plutil -convert binary1 -o $P/Info.plist ios/Info.plist
  codesign -s - $P 2> /dev/null
  (cd .phone/ipa && rm -f ../../out/driver-1.8.0.ipa &&
    zip -qr ../../out/driver-1.8.0.ipa Payload)
  echo out/driver-1.8.0.ipa;;
start)
  mkdir -p .phone/ios
  # Known to Xcode, but its files are gone? Then forget it first.
  sim list devices | grep -q "$N" && ! ls -d .phone/ios/*/data > /dev/null 2>&1 &&
    sim delete $N
  sim list devices | grep -q "$N" || sim create $N "iPhone 17e" > /dev/null 2>&1
  sim list devices | grep -q "$N.*Booted" || sim boot $N || exit 1
  sim bootstatus $N > /dev/null
  sim install $N .phone/ipa/Payload/CorvaneDriver.app
  sim status_bar $N override --time 09:12 --batteryLevel 80
  sim launch $N $A > /dev/null && sleep 5 && echo "iPhone ready";;
home) sim get_app_container $N $A data;;
shot) sim io $N screenshot "$2" 2> /dev/null;;
stop) sim shutdown $N;;
remove) sim shutdown $N 2> /dev/null; sim delete $N; rm -rf .phone/ios;;
esac
