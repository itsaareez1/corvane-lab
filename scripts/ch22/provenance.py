"""provenance.py: writes SLSA provenance (v1) for a release file, from
the record of the CI run that built it (Chapter 22). In a real
pipeline the build platform writes and signs this itself; here you do
it by hand to see what's in it.

    python3 provenance.py run.json FILE > provenance.json

run.json is the run's record from git.lab.test's API:
    /api/v1/repos/OWNER/REPO/actions/runs/ID
"""
import hashlib
import json
import sys

run = json.load(open(sys.argv[1]))
repo = run["repository"]["full_name"]
server = run["repository"]["html_url"].rsplit("/", 2)[0]
workflow, ref = run["path"].split("@")
predicate = {
    "buildDefinition": {
        "buildType": f"{server}/buildtypes/gitea-actions/v1",
        "externalParameters": {
            "workflow": {"repository": f"{server}/{repo}",
                         "path": f".github/workflows/{workflow}",
                         "ref": ref}},
        "internalParameters": {
            "event": run["event"],
            "triggered_by": run["trigger_actor"]["login"]},
        "resolvedDependencies": [{
            "uri": f"git+{server}/{repo}@{ref}",
            "digest": {"gitCommit": run["head_sha"]}}]},
    "runDetails": {
        "builder": {"id": f"{server}/corvane/runners/ci-runner01"},
        "metadata": {"invocationId": run["html_url"],
                     "startedOn": run["started_at"],
                     "finishedOn": run["completed_at"]}}}
digest = hashlib.sha256(open(sys.argv[2], "rb").read()).hexdigest()
print(json.dumps(predicate, indent=2))
print(f"subject: {sys.argv[2]} sha256:{digest}", file=sys.stderr)
