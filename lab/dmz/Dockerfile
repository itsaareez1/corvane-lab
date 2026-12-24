# Chapter 11: more of Corvane's DMZ. One Debian image plays six hosts;
# the ROLE variable (set in compose.yaml) picks which services start.
#   vpn01        stand-in for the FortiGate SSL VPN: HTTPS login, SNMP
#   ns01         DMZ DNS server (NSD), dmz.corvane.example
#   sftp02       the new carrier transfer server: SSH, Samba, OpenLDAP
#   wms-ts01     the warehouse system vendor's remote desktop host
#   stg-portal01 the customer portal's staging copy (Flask dev server)
#   lbl-prn01    a label printer at the dispatch desk
# LAB ONLY: misconfigured on purpose. Never copy these settings.
ARG DEBIAN_BASE=debian:13
FROM ${DEBIAN_BASE}

RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends \
      samba slapd snmpd xrdp python3-flask openssh-server nginx nsd \
 && (DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends samba-nmbd 2>/dev/null || true) \
 && rm -rf /var/lib/apt/lists/*

COPY roles /srv/roles
COPY build.sh entrypoint.sh /srv/
RUN bash /srv/build.sh
CMD ["/srv/entrypoint.sh"]
