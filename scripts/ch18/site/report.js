// report.js: proof pages call report({...}) to send what they saw to
// this site's /c, where victim.py and GET /collected read it. LAB ONLY.
function report(fields) {
  return fetch("/c", { method: "POST", body: JSON.stringify(fields),
    headers: { "Content-Type": "application/json" } });
}
const PORTAL = "https://portal.corvane.example";
