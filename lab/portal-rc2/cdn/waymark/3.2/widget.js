/*! Waymark Maps route widget 3.2.0 (c) Waymark. LAB STAND-IN: a
 * made-up vendor's script for Chapter 18. It draws a route as a row of
 * stops. Sites load it with
 *   <script src="https://cdn.lab.test/waymark/3.2/widget.js">
 */
(function () {
  "use strict";
  function route(el, places) {
    const stops = places.filter((p, i) => p && p !== places[i - 1]);
    el.textContent = "";
    const box = document.createElement("div");
    box.style.cssText = "display:flex;gap:.5rem;align-items:center;" +
      "font-size:.9rem;color:#12365a";
    stops.forEach((p, i) => {
      if (i) box.append("\u2192");
      const s = document.createElement("span");
      s.style.cssText = "border:1px solid #12365a;border-radius:1rem;" +
        "padding:.15rem .6rem";
      s.textContent = p;
      box.append(s);
    });
    el.append(box);
  }
  window.Waymark = { version: "3.2.0", route: route };
})();
