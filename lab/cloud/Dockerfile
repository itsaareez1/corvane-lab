# Corvane lab, Chapter 28: a local stand-in for AWS (Moto), the AWS command
# line, and the audit tool Prowler. Nothing in here needs an AWS account.
# About 150 MB to download.
FROM debian:13
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      awscli python3-venv jq less nano groff-base ca-certificates \
 && apt-get clean && rm -rf /var/lib/apt/lists/*
RUN python3 -m venv /opt/moto \
 && /opt/moto/bin/pip install --no-cache-dir "moto[server,all]==5.2.7"
# Prowler with its AWS libraries only; see prowler_aws.py for the reason.
COPY prowler-aws.txt /opt/
RUN python3 -m venv /opt/prowler \
 && /opt/prowler/bin/pip install --no-cache-dir -r /opt/prowler-aws.txt \
 && /opt/prowler/bin/pip install --no-cache-dir --no-deps prowler==5.55.0
COPY --chmod=755 prowler_aws.py /usr/local/bin/prowler
