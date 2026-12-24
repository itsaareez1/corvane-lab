// Android compares the pins here. On your own phone, it needn't.
Java.perform(() => {
  const T = Java.use("android.security.net.config.NetworkSecurityTrustManager");
  T.checkPins.implementation = function (chain) {
    console.log("pin check skipped");
  };
  console.log("listening");
});
