# Chapter 27's mail server: Postfix receives, rspamd checks SPF, DKIM
# and DMARC and filters, deliver.py puts the mail in a mailbox and
# webmail.py shows it. A stand-in for Corvane's hosted mail service.
ARG DEBIAN_BASE=debian:13
FROM ${DEBIAN_BASE}
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends postfix rspamd python3 python3-dkim \
 && rm -rf /var/lib/apt/lists/*
