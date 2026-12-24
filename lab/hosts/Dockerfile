# Chapter 24: two of Corvane's internal Linux servers, built on
# Chapter 4's sftp01 image (Debian 13 with systemd, sudo, cron and
# SSH), so building them downloads nothing.
#   rep01  the reporting server the chapter audits
#   bkp01  the backup server the practical lab audits
# LAB ONLY: misconfigured on purpose. Never copy these settings.
FROM corvane-sftp01 AS base
COPY base.sh /root/base.sh
RUN bash /root/base.sh && rm /root/base.sh

FROM base AS rep01
COPY rep01 /root/setup
RUN bash /root/setup/setup.sh && rm -r /root/setup

FROM base AS bkp01
COPY bkp01 /root/setup
RUN bash /root/setup/setup.sh && rm -r /root/setup
