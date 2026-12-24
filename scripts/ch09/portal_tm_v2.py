#!/usr/bin/env python3
"""Corvane customer portal, threat model version 2 (Chapter 9).

Adds what the modeling session confirmed, and records why some
of pytm's generic threats don't apply, instead of deleting them.
"""
from pytm import Assumption, Lifetime

from portal_tm import (FLOWS, alb, id_token, reset_token, session,
                       sync, tm, worker)

tm.description = "portal.corvane.example, v1.0 plus session notes"

# Every TLS client here (browsers, the AWS SDK) checks the server's
# certificate. Revocation checking is not confirmed, so the
# interception threat stays open on those flows.
for f in FLOWS.values():
    if f.controls.isEncrypted:
        f.controls.authenticatesDestination = True

# Lifetimes from the design note: sessions 12 hours, reset tokens
# 24 hours, Entra ID tokens about an hour. Passwords don't expire.
for d in (session, reset_token, id_token):
    d.credentialsLife = Lifetime.SHORT

# pytm treats any Server as a web server. The load balancer runs no
# application code, and portal-app is Flask: no SSI, LDAP or PHP.
alb.assumptions = [Assumption(
    name="ALB runs no app code; app is Flask",
    description="Confirmed with Priya in the session.",
    exclude=["INP03", "INP09", "INP16"])]

# The two scheduled jobs have no browser users and no sessions, so
# CSRF and client-side session threats don't apply to them.
for job in (worker, sync):
    job.assumptions = [Assumption(
        name="Scheduled job, no browser sessions",
        description="ECS scheduled tasks, from the design note.",
        exclude=["AC18", "AC20", "AC21"])]

if __name__ == "__main__":
    tm.process()
