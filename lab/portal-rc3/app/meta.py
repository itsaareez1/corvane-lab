"""Chapter 19: a stand-in for the endpoint that ECS on Fargate gives
every task at 169.254.170.2. A task's code finds its role's
credentials at the path in its AWS_CONTAINER_CREDENTIALS_RELATIVE_URI
variable, and its own metadata at ECS_CONTAINER_METADATA_URI_V4.
On Fargate each task has its own endpoint, so an ID answers only from
the task it belongs to; the stand-in checks the caller's address to do
the same. The answers follow the shapes AWS documents, with fewer
fields. The
credentials are AWS's published documentation examples: they work
nowhere. Other answers (unknown paths) are this stand-in's own.
LAB ONLY."""
import json
import os
from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.sort_keys = False
# {"credential id": ["container id", "task's address"]}, one per task.
TASKS = json.loads(os.environ.get("META_TASKS", "{}"))
CONTAINERS = {c: ip for c, ip in TASKS.values()}
ACCOUNT, REGION, CLUSTER = "111122223333", "eu-north-1", "portal-test"
ROLE = "portal-test-task-role"


def task_arn(cid):
    return f"arn:aws:ecs:{REGION}:{ACCOUNT}:task/{CLUSTER}/{cid[:32]}"


@app.get("/v2/credentials/<cred_id>")
def credentials(cred_id):
    if TASKS.get(cred_id, [None, None])[1] != request.remote_addr:
        return jsonify(error="no credentials for that id"), 404
    expires = datetime.now(timezone.utc).replace(microsecond=0) + \
        timedelta(hours=6)
    return jsonify(
        RoleArn=f"arn:aws:iam::{ACCOUNT}:role/{ROLE}",
        AccessKeyId="ASIAIOSFODNN7EXAMPLE",
        SecretAccessKey="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        Token="IQoJb3JpZ2luX2VjEXAMPLE+LAB+ONLY+NOT+A+REAL+TOKEN==",
        Expiration=expires.strftime("%Y-%m-%dT%H:%M:%SZ"))


@app.get("/v4/<cid>")
def container(cid):
    if CONTAINERS.get(cid) != request.remote_addr:
        return jsonify(error="no such container"), 404
    return jsonify(
        DockerId=cid, Name="portal-app",
        Image=f"{ACCOUNT}.dkr.ecr.{REGION}.amazonaws.com/portal:2.15.0-rc3",
        Labels={"com.amazonaws.ecs.cluster": CLUSTER,
                "com.amazonaws.ecs.container-name": "portal-app",
                "com.amazonaws.ecs.task-arn": task_arn(cid),
                "com.amazonaws.ecs.task-definition-family": "portal-app",
                "com.amazonaws.ecs.task-definition-version": "41"},
        KnownStatus="RUNNING", Type="NORMAL")


@app.get("/v4/<cid>/task")
def task(cid):
    if CONTAINERS.get(cid) != request.remote_addr:
        return jsonify(error="no such container"), 404
    return jsonify(
        Cluster=f"arn:aws:ecs:{REGION}:{ACCOUNT}:cluster/{CLUSTER}",
        TaskARN=task_arn(cid), Family="portal-app", Revision="41",
        KnownStatus="RUNNING", LaunchType="FARGATE",
        AvailabilityZone=f"{REGION}a")


@app.errorhandler(404)
def not_found(e):
    return jsonify(error="not found"), 404
