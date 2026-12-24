# sftp01: Corvane's carrier file-drop server (Chapter 4).
# A Debian server running real systemd, configured the way a busy
# admin might leave it. Chapter 4's lab finds and fixes the problems.
# LAB ONLY: weak on purpose. Never copy this onto a real server.
ARG DEBIAN_BASE=debian:13
FROM ${DEBIAN_BASE}

ENV container=docker
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends \
      systemd systemd-sysv dbus openssh-server sudo cron rsyslog \
      nftables acl procps iproute2 less nano vim-tiny curl \
      ca-certificates man-db \
 && rm -rf /var/lib/apt/lists/* \
 && rm -f /lib/systemd/system/multi-user.target.wants/getty* \
          /etc/systemd/system/getty.target.wants/*

COPY setup.sh /root/setup.sh
RUN bash /root/setup.sh && rm /root/setup.sh

STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
