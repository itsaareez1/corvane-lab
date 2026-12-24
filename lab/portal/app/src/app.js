// Corvane customer portal: single-page app.
// Talks only to the JSON API under /api/. The session cookie is
// HttpOnly, so this code never sees it: the browser sends it.
"use strict";

const API = {
  me: "/api/me",
  login: "/api/login",
  logout: "/api/logout",
  shipments: "/api/shipments",
  invoices: "/api/invoices",
  companyUsers: "/api/company/users",
  reset: "/api/password-reset",
  resetConfirm: "/api/password-reset/confirm",
  // Corvane staff only. The menu shows these to support staff.
  adminCustomers: "/api/admin/customers",
  adminSearch: "/api/admin/customers/search",
  adminUsers: (id) => `/api/admin/customers/${id}/users`,
  adminResetMfa: (id) => `/api/admin/users/${id}/reset-mfa`,
};

const view = document.getElementById("view");
const nav = document.getElementById("nav");
let me = null;

async function call(url, options = {}) {
  const res = await fetch(url, {
    credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const body = await res.json().catch(() => ({}));
  return { status: res.status, body };
}

function esc(text) {
  const d = document.createElement("div");
  d.textContent = text == null ? "" : String(text);
  return d.innerHTML;
}

function money(cents, currency) {
  return new Intl.NumberFormat("en-GB", { style: "currency", currency })
    .format(cents / 100);
}

function menu() {
  if (!me) { nav.innerHTML = ""; return; }
  let links = "";
  if (me.role === "support") {
    links = `<a href="#/admin">Customers</a>`;
  } else {
    links = `<a href="#/shipments">Shipments</a>` +
            `<a href="#/invoices">Invoices</a>`;
    if (me.role === "admin") links += `<a href="#/users">Users</a>`;
  }
  nav.innerHTML = links +
    `<span class="who">${esc(me.name)} · ${esc(me.company || "Corvane")}` +
    `</span><a href="#/logout">Sign out</a>`;
}

const views = {
  async login() {
    view.innerHTML = `
      <h1>Sign in</h1>
      <form id="f">
        <label>Email <input name="email" type="email" required></label>
        <label>Password <input name="password" type="password"
          required></label>
        <label id="code" hidden>Authenticator code
          <input name="code" inputmode="numeric"></label>
        <button>Sign in</button>
        <p class="err" id="err"></p>
      </form>
      <p><a href="#/forgot">Forgotten your password?</a></p>
      <p class="staff"><a href="/admin/login">Corvane staff: sign in
        with Microsoft</a></p>`;
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target));
      const r = await call(API.login,
        { method: "POST", body: JSON.stringify(data) });
      if (r.status === 200) {
        me = r.body.user;
        location.hash = "#/shipments";
      } else {
        if (r.body.mfa) document.getElementById("code").hidden = false;
        document.getElementById("err").textContent = r.body.error;
      }
    };
  },

  async forgot() {
    view.innerHTML = `
      <h1>Reset your password</h1>
      <form id="f">
        <label>Email <input name="email" type="email" required></label>
        <button>Send me a link</button>
        <p id="msg"></p>
      </form>`;
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target));
      const r = await call(API.reset,
        { method: "POST", body: JSON.stringify(data) });
      document.getElementById("msg").textContent =
        r.body.message || r.body.error;
    };
  },

  async reset() {
    const token = new URLSearchParams(location.search).get("token");
    view.innerHTML = `
      <h1>Choose a new password</h1>
      <form id="f">
        <label>New password <input name="password" type="password"
          minlength="12" required></label>
        <button>Save</button>
        <p id="msg"></p>
      </form>`;
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const password = new FormData(e.target).get("password");
      const r = await call(API.resetConfirm,
        { method: "POST", body: JSON.stringify({ token, password }) });
      document.getElementById("msg").textContent =
        r.status === 200 ? "Saved. You can sign in now." : r.body.error;
    };
  },

  async shipments() {
    const r = await call(API.shipments);
    const rows = (r.body.shipments || []).map((s) => `
      <tr>
        <td><a href="#/shipment/${esc(s.ref)}">${esc(s.ref)}</a></td>
        <td>${esc(s.origin)} → ${esc(s.destination)}</td>
        <td>${esc(s.carrier)}</td>
        <td><span class="st ${esc(s.status)}">${esc(s.status)}</span></td>
        <td>${esc(s.updated_at.slice(0, 16).replace("T", " "))}</td>
      </tr>`).join("");
    view.innerHTML = `
      <h1>Shipments</h1>
      <table><thead><tr><th>Reference</th><th>Route</th>
        <th>Carrier</th><th>Status</th><th>Updated (UTC)</th>
      </tr></thead><tbody>${rows}</tbody></table>`;
  },

  async shipment(ref) {
    const r = await call(`${API.shipments}/${encodeURIComponent(ref)}`);
    if (r.status !== 200) { view.innerHTML = "<p>Not found.</p>"; return; }
    const s = r.body.shipment;
    view.innerHTML = `
      <h1>Shipment ${esc(s.ref)}</h1>
      <dl>
        <dt>Route</dt><dd>${esc(s.origin)} → ${esc(s.destination)}</dd>
        <dt>Carrier</dt><dd>${esc(s.carrier)}</dd>
        <dt>Status</dt><dd>${esc(s.status)}</dd>
        <dt>Carrier's note</dt><dd class="note"></dd>
      </dl>
      <p><a href="#/shipments">Back to shipments</a></p>`;
    // Notes come from the carrier through the Partner API and may
    // contain simple formatting such as <b> and <br>.
    view.querySelector(".note").innerHTML = s.note || "";
  },

  async invoices() {
    const r = await call(API.invoices);
    const rows = (r.body.invoices || []).map((i) => `
      <tr>
        <td>${esc(i.number)}</td><td>${esc(i.issued_on)}</td>
        <td class="num">${money(i.amount_cents, i.currency)}</td>
        <td>${esc(i.status)}</td>
        <td><a href="${esc(i.pdf)}">PDF</a></td>
      </tr>`).join("");
    view.innerHTML = `
      <h1>Invoices</h1>
      <table><thead><tr><th>Invoice</th><th>Issued</th>
        <th>Amount</th><th>Status</th><th></th>
      </tr></thead><tbody>${rows}</tbody></table>`;
  },

  async users() {
    const r = await call(API.companyUsers);
    const rows = (r.body.users || []).map((u) => `
      <tr><td>${esc(u.name)}</td><td>${esc(u.email)}</td>
        <td>${esc(u.role)}</td><td>${u.mfa ? "On" : "Off"}</td>
        <td>${u.id === me.id ? "" :
          `<button data-id="${u.id}">Remove</button>`}</td></tr>`)
      .join("");
    view.innerHTML = `
      <h1>Users at ${esc(me.company)}</h1>
      <table><thead><tr><th>Name</th><th>Email</th><th>Role</th>
        <th>MFA</th><th></th></tr></thead><tbody>${rows}</tbody></table>
      <h2>Add a user</h2>
      <form id="f">
        <label>Name <input name="name" required></label>
        <label>Email <input name="email" type="email" required></label>
        <label>Role <select name="role">
          <option value="user">User</option>
          <option value="admin">Admin</option></select></label>
        <button>Add user</button>
        <p class="err" id="err"></p>
      </form>`;
    view.querySelectorAll("button[data-id]").forEach((b) => {
      b.onclick = async () => {
        await call(`${API.companyUsers}/${b.dataset.id}`,
          { method: "DELETE" });
        views.users();
      };
    });
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target));
      const r2 = await call(API.companyUsers,
        { method: "POST", body: JSON.stringify(data) });
      if (r2.status === 201) views.users();
      else document.getElementById("err").textContent = r2.body.error;
    };
  },

  async admin() {
    view.innerHTML = `
      <h1>Customers</h1>
      <form id="f"><input name="q" placeholder="Company name">
        <button>Search</button></form>
      <div id="res"></div>`;
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const q = new FormData(e.target).get("q");
      const r = await call(`${API.adminSearch}?q=${encodeURIComponent(q)}`);
      document.getElementById("res").innerHTML =
        (r.body.customers || []).map((c) =>
          `<p>${esc(c.name)} (${esc(c.id)}), ${esc(c.users)} users</p>`)
          .join("");
    };
  },

  async logout() {
    await call(API.logout, { method: "POST" });
    me = null;
    location.hash = "#/login";
  },
};

async function route() {
  if (location.pathname === "/reset") { menu(); return views.reset(); }
  if (!me) {
    const r = await call(API.me);
    if (r.status === 200) me = r.body.user;
  }
  const [name, arg] = location.hash.replace(/^#\//, "").split("/");
  const open = ["login", "forgot"];
  if (!me && !open.includes(name)) { location.hash = "#/login"; return; }
  menu();
  const fn = views[name] ||
    (me && me.role === "support" ? views.admin : views.shipments);
  await fn(decodeURIComponent(arg || ""));
}

window.addEventListener("hashchange", route);
route();
