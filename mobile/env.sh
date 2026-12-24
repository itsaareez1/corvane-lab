# Sets up a shell for Chapter 30:  source env.sh
# Everything this lab creates stays in this folder.
M=${BASH_SOURCE[0]:-$0}; M=$(cd "$(dirname "$M")" && pwd)
for d in "$ANDROID_HOME" /opt/homebrew/share/android-commandlinetools \
  "$HOME/Library/Android/sdk" "$HOME/Android/Sdk"; do
  [ -d "$d/build-tools" ] && export ANDROID_HOME=$d && break; done
for j in "$JAVA_HOME" /opt/homebrew/opt/openjdk@17/libexec/openjdk.jdk/Contents/Home \
  /usr/lib/jvm/default-java; do
  [ -x "$j/bin/javac" ] && export JAVA_HOME=$j && break; done
BT=$(ls -d "$ANDROID_HOME"/build-tools/* | tail -1)
export ANDROID_USER_HOME=$M/.phone ANDROID_AVD_HOME=$M/.phone/avd
export ANDROID_ADB_SERVER_PORT=5038 ANDROID_SERIAL=emulator-5580
export PATH=$M/.tools/venv/bin:$M/.tools/jadx/bin:$JAVA_HOME/bin:$BT:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH
mkdir -p "$ANDROID_AVD_HOME"
