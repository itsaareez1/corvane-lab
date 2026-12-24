# Chapter 30: the mobile lab

Everything runs on your own computer. The phone is Google's Android
Emulator in airplane mode, the server listens on 127.0.0.1, and all names
and addresses are made up.

You need, once:

1. A Java development kit, 17 or newer, and Python 3.
2. Google's Android command-line tools. With `sdkmanager`, install
   `platform-tools`, `emulator`, `build-tools;36.0.0`,
   `platforms;android-35` and `system-images;android-35;google_apis;arm64-v8a`
   (on Intel and AMD: `;x86_64`). That's several gigabytes, and Google asks
   you to accept its license. Set `ANDROID_HOME` to the folder.
3. `./fetch.sh`, about 155 MB.
4. `./build.sh`, then `./phone.sh start`, then `./reset.sh`.

The iPhone half needs a Mac with Xcode: `./iphone.sh build` and
`./iphone.sh start` (the first start takes a minute or two). You can
read along without it. `./iphone.sh remove` deletes that iPhone again;
do it before you delete the folder `.phone`.

Clean up: `./stop.sh server`, `./phone.sh stop`, and delete `.phone`.
