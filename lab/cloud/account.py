"""Corvane's made-up AWS account, for Chapter 28. LAB ONLY.

Starts Moto, a local stand-in for AWS, fills it with Corvane's accounts
and then switches on its permission checks. Every name, number and
"secret" in here is invented. Nothing leaves this container."""
import datetime as dt
import io
import json
import time
import urllib.request
import zipfile

import boto3
from moto.server import ThreadedMotoServer

def like_aws():
    """Moto differs from AWS in a few places that matter here."""
    from moto.core.authorization import ActionAuthenticatorMixin as Auth
    from moto.iam.access_control import IAMRequestBase
    from moto.s3.exceptions import BucketAccessDeniedError
    from moto.s3.models import FakeBucket, s3_backends

    # It checks what a key may do, but not the signature on the request.
    IAMRequestBase.check_signature = lambda self: None
    known = Auth._authenticate_and_authorize_s3_action

    def s3(self, bucket_name=None, key_name=None):
        found = s3_backends.bucket_accounts.get(bucket_name)
        if bucket_name and not found:
            return None                      # AWS: "no such bucket"
        if "Authorization" in self.headers or "X-Amz-Signature" in self.uri:
            return known(self, bucket_name, key_name)
        # Nobody signed this request: only what is public may pass.
        b = s3_backends[found[1]][found[0]].buckets[bucket_name]
        block = b.public_access_block
        act = str(self._get_iam_action())
        if not (block and block.restrict_public_buckets):
            for st in json.loads(b.policy or b'{"Statement": []}')[
                    "Statement"]:
                if st.get("Principal") == "*" and act in str(st["Action"]):
                    return None
            if act == "ListBucket" and "AllUsers" in str([
                    g.id or g.uri for x in b.acl.grants for g in x.grantees]
                    if b.acl else ""):
                return None
        raise BucketAccessDeniedError(bucket=bucket_name)

    Auth._authenticate_and_authorize_s3_action = s3

    # Looking at an object's size needs the right to read it, no other.
    asked = FakeBucket.get_permission
    FakeBucket.get_permission = lambda self, action, resource: asked(
        self, action.replace("HeadObject", "GetObject"), resource)


URL, HOME = "http://127.0.0.1:5000", "eu-north-1"
PROD, TEST = "444455556666", "111122223333"
MINE = "123456789012"           # the testers' own account

def session(account):
    root = boto3.client("sts", endpoint_url=URL, region_name=HOME,
                        aws_access_key_id="seed",
                        aws_secret_access_key="seed")
    if account == MINE:
        k = dict(AccessKeyId="seed", SecretAccessKey="seed",
                 SessionToken=None)
    else:
        k = root.assume_role(RoleArn=f"arn:aws:iam::{account}:role/seed",
                             RoleSessionName="seed")["Credentials"]

    def client(name, region=HOME):
        return boto3.client(name, endpoint_url=URL, region_name=region,
                            aws_access_key_id=k["AccessKeyId"],
                            aws_secret_access_key=k["SecretAccessKey"],
                            aws_session_token=k["SessionToken"])
    return client


def allow(actions, resources="*", **more):
    return json.dumps({"Version": "2012-10-17", "Statement": [
        {"Effect": "Allow", "Action": actions, "Resource": resources,
         **more}]})


def trust(principal, action="sts:AssumeRole", **condition):
    s = {"Effect": "Allow", "Principal": principal, "Action": action}
    if condition:
        s["Condition"] = condition
    return json.dumps({"Version": "2012-10-17", "Statement": [s]})


AWS = "arn:aws:iam::aws:policy/"
ZIP = io.BytesIO()
with zipfile.ZipFile(ZIP, "w") as z:
    z.writestr("app.py", "def handler(event, context):\n    return 'ok'\n")
PRIVATE = dict(BlockPublicAcls=True, IgnorePublicAcls=True,
               BlockPublicPolicy=True, RestrictPublicBuckets=True)


def bucket(s3, name, private=True, versions=False, region=HOME):
    s3.create_bucket(Bucket=name, CreateBucketConfiguration={
        "LocationConstraint": region})
    s3.put_bucket_encryption(          # AWS does this by itself since 2023
        Bucket=name, ServerSideEncryptionConfiguration={"Rules": [{
            "ApplyServerSideEncryptionByDefault": {
                "SSEAlgorithm": "AES256"}}]})
    if private:
        s3.put_public_access_block(
            Bucket=name, PublicAccessBlockConfiguration=PRIVATE)
    else:                      # as somebody left it after switching it off
        try:
            s3.delete_public_access_block(Bucket=name)
        except s3.exceptions.ClientError:
            pass
    if versions:
        s3.put_bucket_versioning(Bucket=name, VersioningConfiguration={
            "Status": "Enabled"})


def public_read(s3, name):
    s3.put_bucket_policy(Bucket=name, Policy=json.dumps({
        "Version": "2012-10-17", "Statement": [{
            "Sid": "Read", "Effect": "Allow", "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": f"arn:aws:s3:::{name}/*"}]}))


def role(iam, name, who, managed=(), inline=None):
    iam.create_role(RoleName=name, AssumeRolePolicyDocument=who)
    for m in managed:
        iam.attach_role_policy(RoleName=name, PolicyArn=AWS + m)
    if inline:
        iam.put_role_policy(RoleName=name, PolicyName=name + "-policy",
                            PolicyDocument=inline)


def user(iam, name, managed=(), inline=None, key=False, password=False,
         mfa=False):
    iam.create_user(UserName=name)
    for m in managed:
        iam.attach_user_policy(UserName=name, PolicyArn=AWS + m)
    if inline:
        iam.put_user_policy(UserName=name, PolicyName=name + "-policy",
                            PolicyDocument=inline)
    if password:
        iam.create_login_profile(UserName=name, Password="Lab-0nly-Pass!")
    if mfa:
        s = iam.create_virtual_mfa_device(VirtualMFADeviceName=name)
        iam.enable_mfa_device(
            UserName=name, AuthenticationCode1="123456",
            AuthenticationCode2="654321",
            SerialNumber=s["VirtualMFADevice"]["SerialNumber"])
    return iam.create_access_key(UserName=name)["AccessKey"] if key else None


def network(ec2, name, cidr):
    vpc = ec2.create_vpc(CidrBlock=cidr)["Vpc"]["VpcId"]
    nets = [ec2.create_subnet(VpcId=vpc, CidrBlock=c, AvailabilityZone=z)
            ["Subnet"]["SubnetId"]
            for c, z in ((cidr.replace("0.0/16", "1.0/24"),
                          ec2.meta.region_name + "a"),
                         (cidr.replace("0.0/16", "2.0/24"),
                          ec2.meta.region_name + "b"))]
    door = ec2.create_internet_gateway()["InternetGateway"][
        "InternetGatewayId"]
    ec2.attach_internet_gateway(InternetGatewayId=door, VpcId=vpc)
    way = ec2.describe_route_tables(Filters=[
        {"Name": "vpc-id", "Values": [vpc]}])["RouteTables"][0]
    ec2.create_route(RouteTableId=way["RouteTableId"], GatewayId=door,
                     DestinationCidrBlock="0.0.0.0/0")
    for n in nets:
        ec2.associate_route_table(RouteTableId=way["RouteTableId"],
                                  SubnetId=n)
    ec2.create_tags(Resources=[vpc], Tags=[{"Key": "Name", "Value": name}])
    return vpc, nets


def group(ec2, vpc, name, text, *rules):
    g = ec2.create_security_group(GroupName=name, Description=text,
                                  VpcId=vpc)["GroupId"]
    for port, source in rules:
        r = dict(IpProtocol="tcp", FromPort=port, ToPort=port)
        if source.startswith("sg-"):
            r["UserIdGroupPairs"] = [{"GroupId": source}]
        else:
            r["IpRanges"] = [{"CidrIp": source}]
        ec2.authorize_security_group_ingress(GroupId=g, IpPermissions=[r])
    return g


def machine(ec2, name, net, sg, tokens, profile=None):
    image = ec2.describe_images(Owners=["amazon"])["Images"][0]["ImageId"]
    more = {"IamInstanceProfile": {"Name": profile}} if profile else {}
    i = ec2.run_instances(
        ImageId=image, MinCount=1, MaxCount=1, InstanceType="t3.small",
        NetworkInterfaces=[{
            "DeviceIndex": 0, "SubnetId": net, "Groups": [sg],
            "AssociatePublicIpAddress": True}],
        MetadataOptions={"HttpTokens": tokens, "HttpEndpoint": "enabled"},
        TagSpecifications=[{"ResourceType": "instance", "Tags": [
            {"Key": "Name", "Value": name}]}], **more)
    return i["Instances"][0]["InstanceId"]


def production():
    c = session(PROD)
    iam, s3, ec2 = c("iam"), c("s3"), c("ec2")
    iam.create_account_alias(AccountAlias="corvane-prod")
    iam.update_account_password_policy(MinimumPasswordLength=14)

    # People and programs with their own account
    keys = {}
    user(iam, "priya-admin", ["AdministratorAccess"], password=True,
         mfa=True)
    user(iam, "marta-ops", ["AdministratorAccess"], password=True, mfa=True)
    keys["shop-agency"] = user(iam, "shop-agency", ["PowerUserAccess"],
                               key=True, password=True)
    keys["wms-sync"] = user(iam, "wms-sync", key=True, inline=allow(
        ["s3:PutObject", "s3:GetObject"],
        "arn:aws:s3:::corvane-portal-invoices/*"))
    keys["support-tool"] = user(iam, "support-tool", key=True, inline=allow(
        ["lambda:CreateFunction", "lambda:InvokeFunction",
         "lambda:GetFunction", "iam:PassRole", "iam:ListRoles",
         "s3:ListBucket", "sts:GetCallerIdentity"]))

    # Roles
    iam.create_open_id_connect_provider(
        Url="https://git.corvane.example", ClientIDList=["sts.amazonaws.com"],
        ThumbprintList=["a" * 40])
    fed = {"Federated": f"arn:aws:iam::{PROD}:oidc-provider/"
                        "git.corvane.example"}
    role(iam, "ci-deploy", trust(
        fed, "sts:AssumeRoleWithWebIdentity",
        StringEquals={"git.corvane.example:aud": "sts.amazonaws.com"},
        StringLike={"git.corvane.example:sub": "repo:corvane/*"}),
        ["PowerUserAccess"], allow("iam:PassRole"))
    role(iam, "portal-prod-task-role",
         trust({"Service": "ecs-tasks.amazonaws.com"}), inline=json.dumps({
             "Version": "2012-10-17", "Statement": [
                 {"Effect": "Allow", "Action": ["s3:GetObject",
                                                "s3:PutObject"],
                  "Resource": "arn:aws:s3:::corvane-portal-invoices/*"},
                 {"Effect": "Allow", "Action": "ses:SendEmail",
                  "Resource": "*"}]}))
    role(iam, "nightly-maintenance",
         trust({"Service": "lambda.amazonaws.com"}),
         ["AdministratorAccess"])
    role(iam, "webhook-role", trust({"Service": "lambda.amazonaws.com"}),
         inline=allow("s3:*"))
    role(iam, "reporting-host", trust({"Service": "ec2.amazonaws.com"}),
         inline=allow(["s3:GetObject", "s3:ListBucket"], [
             "arn:aws:s3:::corvane-db-exports",
             "arn:aws:s3:::corvane-db-exports/*"]))
    iam.create_instance_profile(InstanceProfileName="reporting-host")
    iam.add_role_to_instance_profile(InstanceProfileName="reporting-host",
                                     RoleName="reporting-host")
    role(iam, "pt-audit", trust(
        {"AWS": f"arn:aws:iam::{MINE}:user/pt-tester"},
        StringEquals={"sts:ExternalId": "corvane-chg-0462"}),
         ["SecurityAudit", "job-function/ViewOnlyAccess"])

    # Storage
    for name, private, versions in (
            ("corvane-portal-invoices", True, True),
            ("corvane-trail-logs", True, True),
            ("corvane-db-exports", False, False),
            ("corvane-shop-assets", False, False)):
        bucket(s3, name, private, versions)
    s3.put_object(Bucket="corvane-portal-invoices", Key="90001/INV-1.pdf",
                  Body=b"made up")
    for d in ("2027-04-18", "2027-04-19", "2027-04-20"):
        s3.put_object(Bucket="corvane-db-exports",
                      Key=f"nightly/portal-{d}.sql.gz", Body=b"x" * 41250)
    s3.put_object(Bucket="corvane-db-exports", Key="pentest/canary.txt",
                  Body=b"Corvane test file for CHG-0462. Not real data.\n")
    for k in ("img/logo.svg", "img/box-small.jpg", "img/box-large.jpg",
              "css/shop.css", "old/shop-2026-10-30.zip"):
        s3.put_object(Bucket="corvane-shop-assets", Key=k, Body=b"x" * 900)
    public_read(s3, "corvane-db-exports")
    public_read(s3, "corvane-shop-assets")
    s3.put_bucket_policy(Bucket="corvane-trail-logs", Policy=json.dumps({
        "Version": "2012-10-17", "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "cloudtrail.amazonaws.com"},
            "Action": ["s3:GetBucketAcl", "s3:PutObject"],
            "Resource": ["arn:aws:s3:::corvane-trail-logs",
                         "arn:aws:s3:::corvane-trail-logs/*"]}]}))

    # Network, database, machines
    vpc, nets = network(ec2, "portal-prod", "10.40.0.0/16")
    alb = group(ec2, vpc, "portal-alb", "Load balancer",
                (443, "0.0.0.0/0"))
    app = group(ec2, vpc, "portal-app", "Portal tasks", (8080, alb))
    db = group(ec2, vpc, "portal-db", "Database", (3306, app),
               (3306, "0.0.0.0/0"))
    host = group(ec2, vpc, "reporting", "Reporting host",
                 (22, "203.0.113.0/26"))
    rds = c("rds")
    rds.create_db_subnet_group(DBSubnetGroupName="portal",
                               DBSubnetGroupDescription="portal",
                               SubnetIds=nets)
    rds.create_db_instance(
        DBInstanceIdentifier="portal-prod", Engine="mariadb",
        EngineVersion="11.4.4", DBInstanceClass="db.t4g.medium",
        AllocatedStorage=50, MasterUsername="admin",
        MasterUserPassword="lab-only-made-up", PubliclyAccessible=True,
        VpcSecurityGroupIds=[db], DBSubnetGroupName="portal",
        StorageEncrypted=True, BackupRetentionPeriod=7, MultiAZ=True,
        DeletionProtection=True)
    machine(ec2, "reporting", nets[0], host, "optional", "reporting-host")
    far = c("ec2", "us-east-1")
    v2, n2 = network(far, "shop-test", "10.90.0.0/16")
    any_ssh = group(far, v2, "launch-wizard-1", "launch-wizard-1 created "
                    "2026-10-06", (22, "0.0.0.0/0"), (8080, "0.0.0.0/0"))
    machine(far, "shop-test", n2[0], any_ssh, "optional")

    # Programs without a server, and the secrets they use
    c("secretsmanager").create_secret(Name="portal/prod/db",
                                      SecretString="lab-only-made-up")
    lam = c("lambda")
    lam.create_function(
        FunctionName="invoice-webhook", Runtime="python3.13",
        Role=f"arn:aws:iam::{PROD}:role/webhook-role",
        Handler="app.handler", Code={"ZipFile": ZIP.getvalue()},
        Environment={"Variables": {
            "BUCKET": "corvane-portal-invoices",
            "ERP_API_KEY": "lab-only-7f3a9c"}})
    lam.create_function_url_config(FunctionName="invoice-webhook",
                                   AuthType="NONE")
    lam.create_function(
        FunctionName="nightly-maintenance", Runtime="python3.13",
        Role=f"arn:aws:iam::{PROD}:role/nightly-maintenance",
        Handler="app.handler", Code={"ZipFile": ZIP.getvalue()})
    c("ecs").register_task_definition(
        family="portal-app", networkMode="awsvpc",
        requiresCompatibilities=["FARGATE"], cpu="512", memory="1024",
        taskRoleArn=f"arn:aws:iam::{PROD}:role/portal-prod-task-role",
        containerDefinitions=[{
            "name": "portal", "image": f"{PROD}.dkr.ecr.{HOME}."
            "amazonaws.com/portal:2.15.0", "essential": True,
            "secrets": [{"name": "DB_PASSWORD", "valueFrom":
                         f"arn:aws:secretsmanager:{HOME}:{PROD}:secret:"
                         "portal/prod/db"}]}])

    # Logging
    ct = c("cloudtrail")
    ct.create_trail(Name="corvane-trail", S3BucketName="corvane-trail-logs",
                    IsMultiRegionTrail=False, EnableLogFileValidation=False)
    ct.start_logging(Name="corvane-trail")
    return keys


def testing():
    """The portal's test account: the practical lab."""
    c = session(TEST)
    iam, s3, ec2 = c("iam"), c("s3"), c("ec2")
    iam.create_account_alias(AccountAlias="corvane-test")
    role(iam, "pt-audit", trust(
        {"AWS": f"arn:aws:iam::{MINE}:user/pt-tester"},
        StringEquals={"sts:ExternalId": "corvane-chg-0462"}),
         ["SecurityAudit", "job-function/ViewOnlyAccess"])
    role(iam, "portal-test-task-role",
         trust({"Service": "ecs-tasks.amazonaws.com"}), inline=allow(
             ["s3:GetObject", "s3:PutObject"],
             "arn:aws:s3:::corvane-test-*"))
    role(iam, "loadtest", trust({"AWS": "*"}), ["ReadOnlyAccess"])
    user(iam, "ci-old", inline=allow("iam:*"), key=True)
    user(iam, "priya-test", ["AdministratorAccess"], password=True,
         mfa=True)
    bucket(s3, "corvane-test-invoices", True, True)
    bucket(s3, "corvane-test-fixtures", False)
    s3.put_object(Bucket="corvane-test-fixtures", Key="companies.json",
                  Body=b"[]")
    s3.put_bucket_acl(Bucket="corvane-test-fixtures", ACL="public-read")
    vpc, nets = network(ec2, "portal-test", "10.41.0.0/16")
    alb = group(ec2, vpc, "test-alb", "Load balancer", (443, "0.0.0.0/0"))
    group(ec2, vpc, "test-app", "Portal tasks", (8080, alb))
    box = group(ec2, vpc, "loadtest", "Load test", (22, "0.0.0.0/0"))
    machine(ec2, "loadtest", nets[0], box, "required")
    lam = c("lambda")
    role(iam, "seed-data", trust({"Service": "lambda.amazonaws.com"}),
         inline=allow(["s3:PutObject"], "arn:aws:s3:::corvane-test-*"))
    lam.create_function(
        FunctionName="seed-data", Runtime="python3.13",
        Role=f"arn:aws:iam::{TEST}:role/seed-data", Handler="app.handler",
        Code={"ZipFile": ZIP.getvalue()}, Environment={"Variables": {
            "PORTAL_ADMIN_PASSWORD": "lab-only-made-up"}})
    ct = c("cloudtrail")
    bucket(s3, "corvane-test-trail", True, True)
    ct.create_trail(Name="test-trail", S3BucketName="corvane-test-trail",
                    IsMultiRegionTrail=True, EnableLogFileValidation=True)


def dates():
    """Keys and users need a history. AWS keeps it; here we write it."""
    from moto.iam.models import iam_backends
    day = dt.datetime.fromisoformat
    for account, name, made, used in (
            (PROD, "priya-admin", "2021-03-08", None),
            (PROD, "marta-ops", "2021-03-08", None),
            (PROD, "shop-agency", "2026-09-14", "2027-02-09"),
            (PROD, "wms-sync", "2023-02-20", "2027-04-20"),
            (PROD, "support-tool", "2025-06-03", "2027-04-19"),
            (TEST, "ci-old", "2023-08-30", None),
            (TEST, "priya-test", "2023-08-30", None)):
        u = iam_backends[account]["aws"].users[name]
        u.create_date = day(made + "T09:00:00")
        for k in u.access_keys:
            k.create_date = day(made + "T09:05:00")
            if used:
                from moto.iam.models import AccessKeyLastUsed
                k.last_used = AccessKeyLastUsed(
                    day(used + "T02:10:00"), "s3", HOME)
    from moto.ec2.models import ec2_backends
    from moto.s3.models import s3_backends
    for account in (PROD, TEST):
        for region in (HOME, "us-east-1"):   # Moto's public samples
            ec2_backends[account][region].snapshots.clear()
        for n, b in s3_backends[account]["aws"].buckets.items():
            b.creation_date = day({
                "corvane-portal-invoices": "2021-03-09",
                "corvane-trail-logs": "2021-03-09",
                "corvane-db-exports": "2024-08-19",
                "corvane-shop-assets": "2026-09-21"}.get(n, "2023-08-30"))


def main():
    like_aws()
    ThreadedMotoServer(ip_address="0.0.0.0", port=5000).start()
    # The same made-up numbers at every start
    urllib.request.urlopen(urllib.request.Request(
        URL + "/moto-api/seed?a=28", data=b"", method="POST"))
    keys = production()
    testing()
    dates()
    # Your own way in: a key that may only take on the pt-audit roles.
    iam = session(MINE)("iam")
    mine = user(iam, "pt-tester", key=True, inline=allow(
        "sts:AssumeRole", [f"arn:aws:iam::{a}:role/pt-audit"
                           for a in (PROD, TEST)]))
    with open("/keys/credentials", "w") as f:
        for name, k in (("pt-tester", mine),
                        ("support-tool", keys["support-tool"])):
            f.write(f"[{name}]\naws_access_key_id = {k['AccessKeyId']}\n"
                    f"aws_secret_access_key = {k['SecretAccessKey']}\n\n")
    urllib.request.urlopen(urllib.request.Request(
        URL + "/moto-api/reset-auth", data=b"0", method="POST",
        headers={"Content-Type": "text/plain"}))
    print("account ready", flush=True)
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
