"""Change CHG-0462 in the made-up account: what Priya and Marta do on
Wednesday afternoon. Run by scripts/ch28/change.sh."""
import json
import urllib.request
import sys

sys.argv = ["fix"]
import account as a  # noqa: E402


def checks(on):
    urllib.request.urlopen(urllib.request.Request(
        a.URL + "/moto-api/reset-auth", data=b"0" if on else b"1e12",
        method="POST", headers={"Content-Type": "text/plain"}))


def fix():
    c = a.session(a.PROD)
    iam, s3, ec2, lam = c("iam"), c("s3"), c("ec2"), c("lambda")
    # The exports: closed first, at 11:34
    s3.delete_bucket_policy(Bucket="corvane-db-exports")
    s3.put_public_access_block(Bucket="corvane-db-exports",
                               PublicAccessBlockConfiguration=a.PRIVATE)
    s3.delete_object(Bucket="corvane-shop-assets",
                     Key="old/shop-2026-10-30.zip")
    # The agency's account
    u = "shop-agency"
    for k in iam.list_access_keys(UserName=u)["AccessKeyMetadata"]:
        iam.delete_access_key(UserName=u, AccessKeyId=k["AccessKeyId"])
    iam.delete_login_profile(UserName=u)
    iam.detach_user_policy(UserName=u,
                           PolicyArn=a.AWS + "PowerUserAccess")
    iam.delete_user(UserName=u)
    # The warehouse server gets a new key, until June
    old = iam.list_access_keys(UserName="wms-sync")["AccessKeyMetadata"][0]
    iam.delete_access_key(UserName="wms-sync",
                          AccessKeyId=old["AccessKeyId"])
    # The support tool may start one function, and nothing else
    iam.put_user_policy(
        UserName="support-tool", PolicyName="support-tool-policy",
        PolicyDocument=a.allow(
            "lambda:InvokeFunction", f"arn:aws:lambda:{a.HOME}:{a.PROD}:"
            "function:nightly-maintenance"))
    # The pipeline: one repository, one branch, no passing of admin roles
    iam.update_assume_role_policy(RoleName="ci-deploy", PolicyDocument=(
        a.trust({"Federated": f"arn:aws:iam::{a.PROD}:oidc-provider/"
                 "git.corvane.example"}, "sts:AssumeRoleWithWebIdentity",
                StringEquals={
                    "git.corvane.example:aud": "sts.amazonaws.com",
                    "git.corvane.example:sub":
                    "repo:corvane/portal:ref:refs/heads/main"})))
    iam.put_role_policy(
        RoleName="ci-deploy", PolicyName="ci-deploy-policy",
        PolicyDocument=a.allow("iam:PassRole", f"arn:aws:iam::{a.PROD}:"
                               "role/portal-prod-task-role"))
    # The maintenance function only needs to delete old snapshots
    iam.detach_role_policy(RoleName="nightly-maintenance",
                           PolicyArn=a.AWS + "AdministratorAccess")
    iam.put_role_policy(
        RoleName="nightly-maintenance", PolicyName="snapshots",
        PolicyDocument=a.allow(["rds:DescribeDBSnapshots",
                                "rds:DeleteDBSnapshot"]))
    # Network, database, machines
    for g in ec2.describe_security_groups()["SecurityGroups"]:
        for r in g["IpPermissions"]:
            if g["GroupName"] == "portal-db" and r.get("IpRanges"):
                ec2.revoke_security_group_ingress(
                    GroupId=g["GroupId"], IpPermissions=[{
                        "IpProtocol": "tcp", "FromPort": 3306,
                        "ToPort": 3306,
                        "IpRanges": [{"CidrIp": "0.0.0.0/0"}]}])
    c("rds").modify_db_instance(DBInstanceIdentifier="portal-prod",
                                PubliclyAccessible=False)
    for r in ec2.describe_instances()["Reservations"]:
        ec2.modify_instance_metadata_options(
            InstanceId=r["Instances"][0]["InstanceId"],
            HttpTokens="required", HttpEndpoint="enabled")
    far = c("ec2", "us-east-1")
    for r in far.describe_instances()["Reservations"]:
        far.terminate_instances(
            InstanceIds=[r["Instances"][0]["InstanceId"]])
    for g in far.describe_security_groups()["SecurityGroups"]:
        if g["GroupName"] == "launch-wizard-1":
            far.delete_security_group(GroupId=g["GroupId"])
    # The webhook moved into the portal in 2.15: the function goes
    lam.delete_function_url_config(FunctionName="invoice-webhook")
    lam.delete_function(FunctionName="invoice-webhook")
    iam.delete_role_policy(RoleName="webhook-role",
                           PolicyName="webhook-role-policy")
    iam.delete_role(RoleName="webhook-role")
    # Logging
    t = c("cloudtrail")
    t.update_trail(Name="corvane-trail", IsMultiRegionTrail=True,
                   EnableLogFileValidation=True)
    t.put_event_selectors(TrailName="corvane-trail", EventSelectors=[{
        "ReadWriteType": "All", "IncludeManagementEvents": True,
        "DataResources": [{"Type": "AWS::S3::Object", "Values": [
            "arn:aws:s3:::corvane-db-exports/",
            "arn:aws:s3:::corvane-portal-invoices/"]}]}])
    for r in (a.HOME, "us-east-1"):
        c("guardduty", r).create_detector(Enable=True)


if __name__ == "__main__":
    checks(False)
    try:
        fix()
    finally:
        checks(True)
    print("CHG-0462 is in place")
