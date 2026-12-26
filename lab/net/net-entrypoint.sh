#!/bin/bash
# Chapter 23: start the services for this container's ROLE, then wait.
# GW, if set, is this host's router: fw-core01's address on its own
# network. Other internal networks (10.10.0.0/16) are reached through it.
set -u
N=/srv/net
if [ -n "${GW:-}" ]; then
  ip route replace 10.10.0.0/16 via "$GW"
fi
case "${ROLE:?set ROLE}" in
  fw-core01)
    nft -f $N/fw-core01/ruleset.nft
    mkdir -p /run/sshd && /usr/sbin/sshd -D &
    ;;
  sw-core01)
    # Stand-in for the core switch's management plane: telnet, SSH,
    # HTTP and SNMP on every address, as the real switch has them.
    id netadmin >/dev/null 2>&1 \
      || useradd -m -s /usr/local/bin/sw-shell netadmin
    echo "netadmin:${SW_PASSWORD:?}" | chpasswd
    python3 -u $N/sw-core01/telnetd.py 23 &
    mkdir -p /run/sshd && /usr/sbin/sshd -D &
    busybox httpd -f -p 80 -h $N/sw-core01/www -c $N/sw-core01/httpd.conf &
    MIBS= snmpd -f -Lo -C -c $N/sw-core01/snmpd.conf &
    ;;
  nms01)
    in.tftpd -L -s $N/nms01/tftp &
    mkdir -p /run/sshd && /usr/sbin/sshd -D &
    ;;
  jump01)
    mkdir -p /run/sshd
    /usr/sbin/sshd -D -f $N/jump01/sshd_config &
    ;;
  dc01)
    if [ ! -f /var/lib/samba/private/sam.ldb ]; then
      rm -f /etc/samba/smb.conf
      samba-tool domain provision --use-rfc2307 \
        --realm=CORP.CORVANE.EXAMPLE --domain=CORVANE \
        --server-role=dc --dns-backend=SAMBA_INTERNAL \
        --host-name=dc01 --host-ip=10.10.40.10 \
        --option="dns forwarder = 10.10.40.10" \
        --adminpass="${DC_ADMIN_PASSWORD:?}" >/var/log/provision.log
      # The domain lives in the volume; keep its smb.conf there too.
      cp /etc/samba/smb.conf /var/lib/samba/smb.conf.dc01
    fi
    cp /var/lib/samba/smb.conf.dc01 /etc/samba/smb.conf
    cp /var/lib/samba/private/krb5.conf /etc/krb5.conf
    samba --foreground --no-process-group &
    ;;
  file01)
    mkdir -p /srv/templates
    echo "Corvane letter template" > /srv/templates/letter.dotx.txt
    smbd --foreground --no-process-group -s $N/file01/smb.conf &
    # Sends its log to siem01, as Corvane's servers do: plain UDP.
    while sleep 20; do
      logger -n 10.10.50.10 -P 514 -d -t smbd \
        "share Templates\$ opened by lars.eide from 10.10.30.23"
    done &
    ;;
  siem01)
    # A pid file left by the last run would make rsyslogd take itself
    # for a second copy and refuse to start.
    rm -f /run/rsyslogd.pid
    rsyslogd -n -f $N/siem01/rsyslog.conf &
    # Polls the core switch every 30 seconds, with SNMP v2c, and once
    # a minute the 2019 switch check logs in to it with telnet.
    while sleep 30; do
      snmpget -v2c -c mon-7Rk2-sw01 -t 2 -r 0 10.10.10.2 \
        1.3.6.1.2.1.1.3.0 >/dev/null 2>&1
    done &
    while sleep 60; do
      python3 $N/siem01/check_switch.py 10.10.10.2 >/dev/null 2>&1
    done &
    ;;
  ws01)
    # A user's PC. Its old login script still maps a drive on FILE02,
    # retired in 2024, so it keeps asking the network where FILE02 is.
    while sleep 30; do
      nmblookup -B 10.10.30.255 FILE02 >/dev/null 2>&1
    done &
    sleep infinity &
    ;;
  seg-rx)
    # The segmentation receiver: answers nothing itself, but its kernel
    # resets connections to closed ports, so a probe that reaches it
    # shows up as "closed" instead of "filtered".
    for f in /proc/sys/net/ipv4/conf/*/rp_filter; do echo 0 > "$f"; done
    ip route replace 10.10.30.0/24 via 10.10.40.254
    sleep infinity &
    ;;
  vpn01)
    # Chapter 23 adds the IPsec service for the WMS supplier's support
    # tunnel to the DMZ image's VPN gateway.
    cp $N/vpn01/charon-lab.conf /etc/strongswan.d/
    cp $N/vpn01/tidewell.conf /etc/swanctl/conf.d/
    /usr/lib/ipsec/charon >/var/log/charon.log 2>&1 &
    ( sleep 3; swanctl --load-all >/var/log/swanctl.log 2>&1 ) &
    exec /srv/entrypoint.sh
    ;;
  *) echo "unknown ROLE $ROLE" >&2; exit 1 ;;
esac
wait -n
echo "a service stopped; container exiting" >&2
