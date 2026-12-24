"""gates.py: the shop's security gates (Chapter 22's practical lab).

    python3 ci/gates.py abuse tests/abuse reports/abuse.json
        runs the abuse-case tests and writes their results as JSON
    python3 ci/gates.py check reports ci/gates.json
        reads every tool's results in reports/, applies the policy in
        gates.json, prints a summary, writes reports/dashboard.html,
        and exits 1 if any gate fails

Reads the JSON each tool writes: gitleaks, Bandit, Semgrep, Trivy and
ZAP (traditional-json), plus abuse.json. Standard library only.
"""
import datetime
import html
import json
import os
import sys
import unittest

ORDER = ["critical", "high", "medium", "low", "info"]
E = html.escape


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def finding(gate, tool, rule, severity, where, text):
    return {"gate": gate, "tool": tool, "rule": rule,
            "severity": severity.lower(), "where": where,
            "text": text, "status": "new"}


def collect(d):
    out, missing = [], []

    def read(name, tool):
        data = load(f"{d}/{name}.json")
        if data is None:
            missing.append(tool)
        return data

    for x in read("gitleaks", "gitleaks") or []:
        where = f"{x['File']}:{x['StartLine']} ({x['Commit'][:7]})"
        out.append(finding("secrets", "gitleaks", x["RuleID"], "high",
                           where, x.get("Description", "")))

    for x in (read("bandit", "bandit") or {}).get("results", []):
        out.append(finding("code", "bandit", x["test_id"],
                           x["issue_severity"],
                           f"{x['filename']}:{x['line_number']}",
                           x["issue_text"]))

    sev = {"ERROR": "high", "WARNING": "medium", "INFO": "low"}
    for x in (read("semgrep", "semgrep") or {}).get("results", []):
        out.append(finding("code", "semgrep",
                           x["check_id"].split(".")[-1],
                           sev.get(x["extra"]["severity"], "low"),
                           f"{x['path']}:{x['start']['line']}",
                           x["extra"]["message"].split(". ")[0]))

    for r in (read("trivy", "trivy") or {}).get("Results", []):
        for v in r.get("Vulnerabilities") or []:
            fix = v.get("FixedVersion") or "no fix yet"
            where = (f"{r['Target']}: {v['PkgName']} "
                     f"{v['InstalledVersion']}")
            out.append(finding("dependencies", "trivy",
                               v["VulnerabilityID"], v["Severity"],
                               where, f"fixed in {fix}"))

    risk = {"3": "high", "2": "medium", "1": "low", "0": "info"}
    for site in (read("zap", "zap") or {}).get("site", []):
        for a in site.get("alerts", []):
            out.append(finding("running app", "zap", a["pluginid"],
                               risk.get(a["riskcode"], "info"),
                               f"{a['count']} URL(s)", a["name"]))

    for x in read("abuse", "abuse tests") or []:
        if x["result"] != "pass":
            out.append(finding("abuse cases", "unittest", x["test"],
                               "high", "staging", x["message"]))
    return out, missing


def apply(findings, policy, today):
    for f in findings:
        for acc in policy.get("accepted", []):
            if (acc["rule"] == f["rule"]
                    and acc.get("where", "") in f["where"]):
                if acc["until"] >= today:
                    f["status"] = f"accepted until {acc['until']}"
                else:
                    f["status"] = f"acceptance ended {acc['until']}"
    results = {}
    for gate, rule in policy["gates"].items():
        limit = ORDER.index(rule["fail_at"])
        open_ = ("new", "acceptance ended")
        blocking = [f for f in findings if f["gate"] == gate
                    and f["status"].startswith(open_)]
        if rule.get("only_fixable"):
            blocking = [f for f in blocking
                        if "no fix" not in f["text"]]
        blocking = [f for f in blocking
                    if ORDER.index(f["severity"]) <= limit]
        for f in blocking:
            f["status"] = "BLOCKS"
        results[gate] = "FAIL" if blocking else "pass"
    return results


CSS = """
body { font: 14px/1.4 system-ui, sans-serif; margin: 24px;
       color: #1f2328; }
h1 { font-size: 20px; margin: 0 0 4px; }
.meta { color: #59636e; margin: 0 0 16px; }
.cards { display: flex; gap: 12px; margin-bottom: 18px; }
.card { border: 1px solid #d1d9e0; border-radius: 8px;
        padding: 10px 14px; min-width: 130px; display: flex;
        flex-direction: column; }
.card span { font-size: 20px; font-weight: 700; }
.card.fail { border-color: #cf222e; }
.card.fail span { color: #cf222e; }
.card.pass span { color: #1a7f37; }
table { border-collapse: collapse; width: 100%; }
th, td { border-bottom: 1px solid #d1d9e0; padding: 5px 8px;
         text-align: left; vertical-align: top; }
th { background: #f6f8fa; }
td:last-child { white-space: nowrap; }
.warn { color: #9a6700; }
"""


def dashboard(findings, results, missing, meta):
    first = sorted(findings, key=lambda f: (f["status"] != "BLOCKS",
                                            ORDER.index(f["severity"])))
    rows = "".join(
        "<tr>" + "".join(f"<td>{E(f[k])}</td>" for k in (
            "gate", "tool", "rule", "severity", "where", "text",
            "status")) + "</tr>" for f in first)
    cards = "".join(
        f"<div class='card {r.lower()}'><b>{E(g)}</b><span>{r}</span>"
        f"<small>{sum(f['gate'] == g for f in findings)} finding(s)"
        f"</small></div>" for g, r in results.items())
    gone = (f"<p class='warn'>No results from: {', '.join(missing)}</p>"
            if missing else "")
    head = "".join(f"<th>{h}</th>" for h in (
        "Gate", "Tool", "Rule", "Severity", "Where", "What", "Status"))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Security gates: {E(meta['repo'])}</title>
<style>{CSS}</style></head><body>
<h1>Security gates: {E(meta['repo'])}</h1>
<p class="meta">Commit {E(meta['sha'])}, run {E(meta['run'])},
{E(meta['when'])}. Overall: <b>{meta['overall']}</b></p>
<div class="cards">{cards}</div>{gone}
<table><tr>{head}</tr>{rows}</table>
</body></html>
"""


def run_abuse(folder, out):
    suite = unittest.defaultTestLoader.discover(folder)
    tests = []

    def walk(s):                  # list the tests before running them
        for t in s:
            if isinstance(t, unittest.TestSuite):
                walk(t)
            else:
                tests.append(t.id())
    walk(suite)
    result = unittest.TestResult()
    suite.run(result)
    done = {t.id(): ("fail", e.strip().splitlines()[-1])
            for t, e in result.failures + result.errors}
    done.update({t.id(): ("skipped", why) for t, why in result.skipped})
    rows = []
    for tid in tests:
        res, msg = done.get(tid, ("pass", ""))
        rows.append({"test": tid.split(".")[-1], "result": res,
                     "message": msg})
    with open(out, "w") as f:
        json.dump(rows, f, indent=1)
    for r in rows:
        print(f"{r['result']:7} {r['test']}")


def main():
    if sys.argv[1:2] == ["abuse"]:
        run_abuse(sys.argv[2], sys.argv[3])
        return 0
    d, policy = sys.argv[2], load(sys.argv[3])
    today = datetime.date.today().isoformat()
    findings, missing = collect(d)
    results = apply(findings, policy, today)
    bad = "FAIL" in results.values() or missing
    overall = "FAIL" if bad else "pass"
    for gate, r in results.items():
        mine = [f for f in findings if f["gate"] == gate]
        n = sum(f["status"] == "BLOCKS" for f in mine)
        print(f"{gate:13} {r:5} {len(mine):3} finding(s), {n} blocking")
    for m in missing:
        print(f"missing       FAIL  no results from {m}")
    now = datetime.datetime.now(datetime.timezone.utc)
    meta = {"repo": os.environ.get("GITHUB_REPOSITORY", "local"),
            "sha": os.environ.get("GITHUB_SHA", "local")[:7],
            "run": os.environ.get("GITHUB_RUN_NUMBER", "-"),
            "when": now.strftime("%Y-%m-%d %H:%M UTC"),
            "overall": overall}
    with open(f"{d}/dashboard.html", "w") as f:
        f.write(dashboard(findings, results, missing, meta))
    print(f"overall       {overall}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
