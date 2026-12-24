// Range Challenge 18: twelve ways Corvane's other web apps put a value
// into a page. Each function gets an element, el, and a value, v, that
// came from the URL. Which ones let v run script?
// (The driver app, the careers site and the staff intranet. Made up for
// the book.)
"use strict";

// The text-only encoder the careers site uses.
function escText(t) {
  const d = document.createElement("div");
  d.textContent = String(t);
  return d.innerHTML;
}

// The intranet's encoder.
const MAP = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;",
              "'": "&#39;" };
function escAll(t) {
  return String(t).replace(/[&<>"']/g, (c) => MAP[c]);
}

function show(text) { document.getElementById("out").textContent = text; }

const snippets = {
  // Driver app: the driver's name in the header.
  s01(el, v) { el.textContent = "Hello, " + v; },

  // Driver app: today's depot, in bold.
  s02(el, v) { el.innerHTML = "Depot: <b>" + v + "</b>"; },

  // Careers site: the search box keeps what you typed.
  s03(el, v) {
    el.innerHTML = `<input name="q" value='${escText(v)}'>`;
  },

  // Intranet: the same, with the intranet's encoder.
  s04(el, v) {
    el.innerHTML = `<input name="q" value="${escAll(v)}">`;
  },

  // Driver app: a link to the driver's profile page, from the URL.
  s05(el, v) {
    const a = document.createElement("a");
    a.href = v;
    a.textContent = "Your profile";
    el.append(a);
  },

  // Intranet: the same, but only for web addresses.
  s06(el, v) {
    const a = document.createElement("a");
    if (/^https?:\/\//i.test(v)) a.href = v;
    a.textContent = "Open link";
    el.append(a);
  },

  // Intranet: announcements may contain formatting.
  s07(el, v) { el.setHTML(v); },

  // Careers site: job descriptions, with scripts taken out first.
  s08(el, v) {
    el.innerHTML = v.replace(/<script[^>]*>[\s\S]*?<\/script>/gi, "");
  },

  // Driver app: shows a message a moment later.
  s09(el, v) {
    setTimeout("show('" + v.replace(/'/g, "\\'") + "')", 0);
  },

  // Careers site: a job title, with any HTML in it reduced to text.
  s10(el, v) {
    const t = document.createElement("template");
    t.innerHTML = v;
    el.textContent = t.content.textContent;
  },

  // Intranet: the page heading, through the text encoder.
  s11(el, v) { el.innerHTML = "<h2>" + escText(v) + "</h2>"; },

  // Driver app: delivery instructions, parsed off the page first.
  s12(el, v) {
    const doc = new DOMParser().parseFromString(v, "text/html");
    el.append(...doc.body.childNodes);
  },
};
