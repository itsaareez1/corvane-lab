# Chapter 23: Corvane's internal network. One image, many roles,
# built on the DMZ's golden image (lab/dmz) with the packages the
# internal hosts need. The packages come first, so changing a role's
# files doesn't download them again.
FROM corvane-dmz

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends nftables tcpdump busybox tftpd-hpa \
      strongswan-charon strongswan-swanctl samba-ad-dc winbind \
      krb5-user rsyslog snmp \
 && rm -rf /var/lib/apt/lists/*
# samba-tool needs the templates in samba-ad-provision, which samba-ad-dc
# only recommends.
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends samba-ad-provision \
 && rm -rf /var/lib/apt/lists/*

COPY roles /srv/net
COPY net-entrypoint.sh net-build.sh /srv/
RUN bash /srv/net-build.sh
CMD ["/srv/net-entrypoint.sh"]
