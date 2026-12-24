// Corvane customer portal: single-page app.
// Talks only to the JSON API under /api/. The session cookie is
// HttpOnly, so this code never sees it: the browser sends it.
"use strict";

const API = {
  me: "/api/me",
  login: "/api/login",
  logout: "/api/logout",
  shipments: "/api/shipments",
  bookingUpload: "/api/bookings/upload",
  invoices: "/api/invoices",
  companyUsers: "/api/company/users",
  webhook: "/api/company/webhook",
  webhookVerify: "/api/company/webhook/verify",
  notices: "/api/company/notifications",
  noticePreview: "/api/company/notifications/preview",
  pod: (ref) => `/api/shipments/${encodeURIComponent(ref)}/pod`,
  reset: "/api/password-reset",
  resetConfirm: "/api/password-reset/confirm",
  // Corvane staff only. The menu shows these to support staff.
  adminCustomers: "/api/admin/customers",
  adminSearch: "/api/admin/customers/search",
  adminUsers: (id) => `/api/admin/customers/${id}/users`,
  adminResetMfa: (id) => `/api/admin/users/${id}/reset-mfa`,
  adminCarrierCheck: "/api/admin/tools/carrier-check",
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

// Encode for HTML text and for quoted attribute values: the five
// characters that matter in either. (The old version, through
// textContent and innerHTML, left " and ' as they were.)
const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;",
              "'": "&#39;" };
function esc(text) {
  return String(text == null ? "" : text).replace(/[&<>"']/g,
                                                  (c) => ESC[c]);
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
            `<a href="#/bookings">Bookings</a>` +
            `<a href="#/invoices">Invoices</a>`;
    if (me.role === "admin") {
      links += `<a href="#/users">Users</a>` +
               `<a href="#/integrations">Integrations</a>` +
               `<a href="#/emails">Emails</a>`;
    }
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
      <p><a href="/track">Track a delivery without signing in</a></p>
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
    // 2.15: search box and sortable columns.
    const p = new URLSearchParams(location.hash.split("?")[1] || "");
    const qs = new URLSearchParams({ q: p.get("q") || "",
      sort: p.get("sort") || "updated_at", dir: p.get("dir") || "desc" });
    const r = await call(`${API.shipments}?${qs}`);
    const th = (col, label) => {
      const dir = qs.get("sort") === col && qs.get("dir") === "asc"
        ? "desc" : "asc";
      return `<th><a href="#/shipments?q=${encodeURIComponent(
        qs.get("q"))}&sort=${col}&dir=${dir}">${label}</a></th>`;
    };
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
      <form id="f"><input name="q" placeholder="Reference or destination"
        value="${esc(qs.get("q"))}"> <button>Search</button></form>
      <table><thead><tr>${th("ref", "Reference")}
        ${th("destination", "Route")}${th("carrier", "Carrier")}
        ${th("status", "Status")}${th("updated_at", "Updated (UTC)")}
      </tr></thead><tbody>${rows}</tbody></table>`;
    // 2.15: say so when a search finds nothing.
    if (!rows && qs.get("q")) {
      view.insertAdjacentHTML("beforeend",
        `<p class="empty">No shipments match` +
        ` <b>${esc(qs.get("q"))}</b>.` +
        ` <a href="#/shipments">Show all</a></p>`);
    }
    document.getElementById("f").onsubmit = (e) => {
      e.preventDefault();
      const q = new FormData(e.target).get("q");
      location.hash = `#/shipments?q=${encodeURIComponent(q)}`;
    };
  },

  async bookings() {
    view.innerHTML = `
      <h1>Book collections from a file</h1>
      <p>Upload the CVB-XML booking file from your ERP system. You'll
        see the bookings before anything is booked.</p>
      <form id="f"><input type="file" name="file" accept=".xml" required>
        <button>Check file</button></form>
      <div id="res"></div>`;
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const file = new FormData(e.target).get("file");
      const res = await fetch(API.bookingUpload, { method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/xml" }, body: file });
      const body = await res.json().catch(() => ({}));
      const rows = (body.bookings || []).map((b) => `<tr>
        <td>${esc(b.ref)}</td><td>${esc(b.collect)}</td>
        <td>${esc(b.consignee)}</td><td>${esc(b.postcode)}</td>
        <td class="num">${esc(b.pallets)}</td></tr>`).join("");
      document.getElementById("res").innerHTML = res.status === 200
        ? `<p>${esc(body.message)}</p><table><thead><tr><th>Your ref</th>
          <th>Collect</th><th>Consignee</th><th>Postcode</th>
          <th>Pallets</th></tr></thead><tbody>${rows}</tbody></table>`
        : `<p class="err">${esc(body.error)}</p>`;
    };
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
      <div id="pod"></div>
      <p><a href="#/shipments">Back to shipments</a></p>`;
    if (s.status === "delivered") {
      const d = await call(API.pod(s.ref));
      const links = (d.body.documents || []).map((f) =>
        `<li><a href="${API.pod(s.ref)}?name=${encodeURIComponent(f)}">` +
        `${esc(f)}</a></li>`).join("");
      if (links) {
        document.getElementById("pod").innerHTML =
          `<h2>Proof of delivery</h2><ul>${links}</ul>`;
      }
    }
    // Notes come from the carrier through the Partner API and may
    // contain <b> and <br>. Encode everything, then turn back on
    // exactly those three tags and nothing else.
    view.querySelector(".note").innerHTML = esc(s.note)
      .replace(/&lt;(\/?b|br)&gt;/g, "<$1>");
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

  async integrations() {
    const r = await call(API.webhook);
    const hook = r.body.webhook || {};
    view.innerHTML = `
      <h1>Integrations</h1>
      <h2>Webhook</h2>
      <p>Corvane can tell your ERP system when a shipment changes. Give
        the address of your endpoint; Corvane checks it first with a GET
        that carries a <code>challenge</code> parameter, which your
        endpoint must send back as its whole answer.</p>
      <form id="f"><input name="url" size="60" placeholder=
        "https://erp.example.com/corvane" value="${esc(hook.url)}">
        <button>Save</button> <button type="button" id="v">Verify
        </button></form>
      <p>Status: <span id="st">${hook.url ? (hook.verified ?
        "verified" : "not verified") : "no webhook"}</span></p>
      <pre id="res"></pre>`;
    const res = document.getElementById("res");
    document.getElementById("f").onsubmit = async (e) => {
      e.preventDefault();
      const url = new FormData(e.target).get("url");
      const r2 = await call(API.webhook,
        { method: "PUT", body: JSON.stringify({ url }) });
      res.textContent = r2.body.error || "Saved.";
      document.getElementById("st").textContent =
        r2.status === 200 ? "not verified" : "no webhook";
    };
    document.getElementById("v").onclick = async () => {
      res.textContent = "Checking…";
      const r2 = await call(API.webhookVerify, { method: "POST" });
      document.getElementById("st").textContent =
        r2.body.verified ? "verified" : "not verified";
      res.textContent = r2.body.verified ? "Verified." :
        `${r2.body.error}` + (r2.body.answer !== undefined ?
          `\nYour endpoint answered ${r2.body.status}:\n` +
          r2.body.answer : "");
    };
  },

  async emails() {
    const r = await call(API.notices);
    view.innerHTML = `
      <h1>Notification emails</h1>
      <p>The email your users get when a shipment is delayed. You can
        use <code>{{ ref }}</code>, <code>{{ destination }}</code> and
        <code>{{ status }}</code>.</p>
      <form id="f"><textarea name="delayed" rows="5" cols="70">${esc(
        r.body.delayed)}</textarea><br>
        <button>Save</button> <button type="button" id="p">Preview
        </button></form>
      <h2>Preview</h2><pre id="res"></pre>`;
    const form = document.getElementById("f");
    const res = document.getElementById("res");
    form.onsubmit = async (e) => {
      e.preventDefault();
      const r2 = await call(API.notices, { method: "PUT",
        body: JSON.stringify({ delayed: form.delayed.value }) });
      res.textContent = r2.body.error || "Saved.";
    };
    document.getElementById("p").onclick = async () => {
      const r2 = await call(API.noticePreview, { method: "POST",
        body: JSON.stringify({ delayed: form.delayed.value }) });
      res.textContent = r2.body.preview !== undefined ?
        r2.body.preview : r2.body.error;
    };
  },

  async admin() {
    view.innerHTML = `
      <h1>Customers</h1>
      <form id="f"><input name="q" placeholder="Company name">
        <button>Search</button></form>
      <div id="res"></div>
      <h2>Carrier check</h2>
      <p>Can the portal reach a carrier's API?</p>
      <form id="cc"><input name="host" placeholder="api.carrier.example">
        <input name="port" value="443" size="5">
        <button>Check</button></form>
      <pre id="ccres"></pre>`;
    document.getElementById("cc").onsubmit = async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target));
      data.port = Number(data.port);
      const r = await call(API.adminCarrierCheck,
        { method: "POST", body: JSON.stringify(data) });
      document.getElementById("ccres").textContent =
        r.body.result || r.body.error;
    };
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
  const [name, arg] = location.hash.replace(/^#\//, "").split("?")[0]
    .split("/");
  const open = ["login", "forgot"];
  if (!me && !open.includes(name)) { location.hash = "#/login"; return; }
  menu();
  const fn = views[name] ||
    (me && me.role === "support" ? views.admin : views.shipments);
  await fn(decodeURIComponent(arg || ""));
}

window.addEventListener("hashchange", route);
route();
