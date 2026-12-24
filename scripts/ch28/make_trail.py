#!/usr/bin/env python3
"""Write the made-up CloudTrail files in trail/. The format is AWS's;
every event is invented."""
import json
import random

random.seed(28)
ACC, HOME = "444455556666", "eu-north-1"
OFFICE, AGENCY, NAT = "203.0.113.7", "198.51.100.20", "203.0.113.41"
out = {}


def event(when, name, service, who, ip, error=None, agent="aws-cli/2.31",
          request=None, region=HOME, kind="IAMUser", **more):
    e = {"eventVersion": "1.11", "eventTime": when,
         "userIdentity": {"type": kind, "accountId": ACC, "userName": who},
         "eventSource": service + ".amazonaws.com", "eventName": name,
         "awsRegion": region, "sourceIPAddress": ip, "userAgent": agent,
         "requestParameters": request, "readOnly": name.startswith(
             ("List", "Get", "Describe")), "eventType": "AwsApiCall",
         "managementEvent": True, "recipientAccountId": ACC}
    if error:
        e["errorCode"] = error
    e.update(more)
    out.setdefault(when[:7], []).append(e)


def noise(month, days):
    for d in range(1, days + 1):
        for h, n, s, w, ip in ((2, "GetBucketLocation", "s3", "wms-sync",
                                NAT),
                               (7, "DescribeInstances", "ec2", "marta-ops",
                                OFFICE),
                               (9, "ListBuckets", "s3", "support-tool",
                                NAT)):
            if random.random() < .8:
                event(f"{month}-{d:02}T{h:02}:{random.randrange(60):02}:"
                      f"{random.randrange(60):02}Z", n, s, w, ip)


noise("2026-10", 31)
noise("2026-11", 30)
noise("2027-02", 28)
B = "corvane-shop-assets"
event("2026-10-21T13:02:44Z", "DeletePublicAccessBlock", "s3",
      "shop-agency", AGENCY, request={"bucketName": B})
event("2026-10-21T13:03:10Z", "PutBucketPolicy", "s3", "shop-agency",
      AGENCY, request={"bucketName": B})
B = "corvane-db-exports"
event("2026-10-30T16:47:31Z", "PutBucketPolicy", "s3", "shop-agency",
      AGENCY, error="AccessDenied", request={"bucketName": B})
event("2026-10-30T16:48:55Z", "DeletePublicAccessBlock", "s3",
      "shop-agency", AGENCY, request={"bucketName": B})
event("2026-10-30T16:49:20Z", "PutBucketPolicy", "s3", "shop-agency",
      AGENCY, request={"bucketName": B})
for t in ("2026-10-06T12:38:02Z", "2026-10-21T12:59:30Z",
          "2026-10-30T16:40:12Z", "2026-11-02T06:58:47Z",
          "2027-02-09T10:20:33Z"):
    event(t, "ConsoleLogin", "signin", "shop-agency", AGENCY,
          agent="Mozilla/5.0", eventType="AwsConsoleSignIn",
          additionalEventData={"MFAUsed": "No"},
          responseElements={"ConsoleLogin": "Success"})
for m, d in (("2026-10", 5), ("2026-11", 9), ("2027-02", 11)):
    event(f"{m}-{d:02}T08:01:00Z", "ConsoleLogin", "signin", "marta-ops",
          OFFICE, agent="Mozilla/5.0", eventType="AwsConsoleSignIn",
          additionalEventData={"MFAUsed": "Yes"},
          responseElements={"ConsoleLogin": "Success"})
for m, ev in out.items():
    ev.sort(key=lambda e: e["eventTime"])
    with open(f"trail/{m}.json", "w") as f:
        json.dump({"Records": ev}, f, indent=1)
    print(m, len(ev), "events")
