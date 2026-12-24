#!/bin/bash
# Build the chapter's apps:  build.sh [app ...]     Needs no network.
cd "$(dirname "$0")" && source env.sh
J=$(ls -d "$ANDROID_HOME"/platforms/android-3[56] | head -1)/android.jar
mkdir -p out keys
[ -f keys/ca.pem ] || ./server/certs.sh
[ -f keys/release.jks ] || keytool -genkeypair -keystore keys/release.jks \
  -storepass lab-only -alias corvane -keyalg RSA -keysize 2048 \
  -validity 9000 -dname "CN=Corvane Logistics Ltd., O=Corvane" 2> /dev/null
pin() { openssl pkey -in keys/$1.key -pubout -outform der |
  openssl dgst -sha256 -binary | base64; }
one() { # folder, versionName, versionCode
  T=$(mktemp -d); mkdir "$T/c" "$T/g"; R=
  if [ -d "$1/res" ]; then
    cp -R "$1/res" "$T/res"
    if [ "${1#driver}" != "$1" ]; then
      mkdir -p "$T/res/raw"; cp keys/ca.pem "$T/res/raw/lab_ca.pem"
      sed -i.bak -e "s|@PIN_SERVER@|$(pin server)|" \
        -e "s|@PIN_SPARE@|$(pin spare)|" "$T/res/xml/network.xml"
      rm "$T/res/xml/network.xml.bak"; fi
    aapt2 compile --dir "$T/res" -o "$T/r.zip"; R=$T/r.zip; fi
  aapt2 link -I "$J" --manifest "$1/AndroidManifest.xml" --java "$T/g" \
    --min-sdk-version 29 --target-sdk-version 34 --version-name "$2" \
    --version-code "$3" ${5:+-A "$5"} -o "$T/a.apk" $R || return 1
  javac -nowarn --release 11 -cp "$J" -d "$T/c" \
    $(find "$1/src" "$T/g" -name '*.java') 2>&1 | grep -v -i "note:"
  d8 --release --min-api 29 --lib "$J" --output "$T" \
    $(find "$T/c" -name '*.class') || return 1
  (cd "$T" && zip -q a.apk classes.dex)
  zipalign -f 4 "$T/a.apk" "$T/b.apk"
  apksigner sign --ks keys/release.jks --ks-pass pass:lab-only \
    --v4-signing-enabled false --out "out/$4" "$T/b.apk"
  rm -rf "$T"; echo "out/$4"
}
for a in ${@:-driver driver2 torch dock}; do case $a in
  driver) one driver 1.8.0 180 driver-1.8.0.apk;;
  driver2) one driver-1.9 1.9.0 190 driver-1.9.0.apk;;
  torch) one torch 1.0 1 torch.apk;;
  dock) one dock 2.2.0 220 dock-2.2.0.apk dock/assets;;
  locker) one locker 1.0 1 cold-locker.apk;;
esac; done
