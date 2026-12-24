#!/bin/bash
# Chapter 25: Corvane's Active Directory. Starts this container's
# ROLE, then waits. LAB ONLY: every password here is published.
set -u
ip route replace 10.10.0.0/16 via "${GW:?set GW}"
S=/var/lib/samba
L=/var/log/samba
mkdir -p $L
dc() {       # realm, NetBIOS name, host, address, domain file, SID
  if [ ! -f $S/private/sam.ldb ]; then
    rm -f /etc/samba/smb.conf
    samba-tool domain provision --use-rfc2307 --realm="${1^^}" \
      --domain="$2" --server-role=dc --dns-backend=SAMBA_INTERNAL \
      --function-level=2016 --host-name="$3" --host-ip="$4" \
      --option="ad dc functional level = 2016" \
      --option="dns forwarder = ${DNS_FORWARD:-$4}" \
      --domain-sid="$6" \
      --adminpass="${DC_ADMIN_PASSWORD:?}" >/var/log/provision.log 2>&1
    cp /etc/samba/smb.conf $S/smb.conf.lab
  fi
  cp $S/smb.conf.lab /etc/samba/smb.conf
  cp $S/private/krb5.conf /etc/krb5.conf
  echo "nameserver 127.0.0.1" > /etc/resolv.conf
  echo "search $1" >> /etc/resolv.conf
  samba --foreground --no-process-group &
  if [ ! -f $S/seeded ]; then
    for port in 445 389; do
      until (echo > /dev/tcp/127.0.0.1/$port) 2>/dev/null; do sleep 1; done
    done
    sleep 3
    python3 /srv/ad/seed-samba.py "/srv/ad/$5" \
      "$DC_ADMIN_PASSWORD" || { echo "loading failed"; exit 1; }
    touch $S/seeded
  fi
  # From here on, log every logon and every change to the directory.
  sed -i "/^\[global\]/a log level = 1 auth_json_audit:3@$L/auth.json \
dsdb_json_audit:5@$L/dsdb.json" /etc/samba/smb.conf
  smbcontrol all reload-config
  echo "$1 is ready"
}
case "${ROLE:?set ROLE}" in
  dc01)
    dc corp.corvane.example CORVANE dc01 10.10.40.10 domain.json \
      S-1-5-21-2630720272-401391351-1025304843 ;;
  dc-nl01)
    dc nordlast.example NORDLAST dc-nl01 10.10.40.80 nordlast.json \
      S-1-5-21-1184403177-2790461058-307725511 ;;
  file01)
    echo "nameserver 10.10.40.10" > /etc/resolv.conf
    echo "search corp.corvane.example" >> /etc/resolv.conf
    cp /srv/ad/file01.conf /etc/samba/smb.conf
    printf '[libdefaults]\n default_realm = CORP.CORVANE.EXAMPLE\n' \
      > /etc/krb5.conf
    until net ads testjoin >/dev/null 2>&1; do
      net ads join -U "Administrator%${DC_ADMIN_PASSWORD:?}" \
        osName="Windows Server 2022 Standard" osVer="10.0 (20348)" \
        createcomputer="Corvane/Servers" && break
      sleep 5
    done
    bash /srv/ad/file01-shares.sh
    winbindd --foreground --no-process-group &
    until wbinfo -t >/dev/null 2>&1; do sleep 1; done
    # Domain members normally use libnss-winbind to look accounts up.
    # The image doesn't have it, so write the accounts down once.
    grep -q '^CORVANE' /etc/passwd || {
      wbinfo -u | while read -r u; do wbinfo -i "$u"; done >>/etc/passwd
      wbinfo -g | while read -r g; do wbinfo --group-info "$g"; done \
        >>/etc/group
    }
    smbd --foreground --no-process-group &
    echo "file01 is ready"
    ;;
  ws01)
    # Ina Bakke's PC. Her logon script, written in 2016, still maps a
    # drive from FILE02, so the PC asks the network where FILE02 is,
    # and logs in to whatever answers.
    while sleep 30; do
      a=$(nmblookup -B 10.10.30.255 FILE02 2>/dev/null \
            | awk '/<00>/ {print $1; exit}')
      [ -n "$a" ] && timeout 20 python3 /srv/ad/map-drive.py "$a"
    done &
    ;;
  *) echo "unknown ROLE $ROLE" >&2; exit 1 ;;
esac
wait -n
echo "a service stopped; container exiting" >&2
