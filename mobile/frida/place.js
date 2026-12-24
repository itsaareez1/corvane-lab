// "Am I near the address?" From now on, the answer is yes.
Java.perform(() => {
  const Place = Java.use("example.corvane.driver.Place");
  Place.nearby.implementation = function (context, ref) {
    console.log("nearby(" + ref + ")? Yes, sure.");
    return true;
  };
  console.log("listening");
});
