#!/bin/bash
# Run a Lynis audit on a lab server, the way Marta would: copy Lynis
# onto the server, run it as root, and bring back its report.
# Chapter 13. Run on the host, from this folder:
#   ./lynis-on.sh sftp01
# Lynis comes from the Kali container (no download). The report ends
# up in ./lynis/<server>-report.dat and Kali's /root/ch13/lynis/.
set -euo pipefail
host=${1:?usage: $0 container-name}
mkdir -p lynis
# Lynis can run from any folder that holds the lynis script and its
# include, db and plugins folders, so pack those up flat.
docker exec kali tar -C / -cf - \
    --transform 's,^usr/sbin/,,;s,^usr/share/lynis/,,;s,^etc/lynis/,,' \
    usr/sbin/lynis usr/share/lynis/include usr/share/lynis/db \
    etc/lynis/plugins etc/lynis/default.prf \
  | docker exec -i "$host" sh -c \
      'rm -rf /opt/lynis && mkdir -p /opt/lynis && tar -C /opt/lynis -xf -'
# By default Lynis runs "apt-get update" on the server (test PKGS-7392).
# An audit shouldn't change the server, so turn that off.
echo "refresh-repositories=no" \
  | docker exec -i "$host" sh -c 'cat > /opt/lynis/custom.prf'
# --quick: don't pause between sections. Its messages go to the log.
docker exec -w /opt/lynis "$host" ./lynis audit system \
    --quick --no-colors --quiet --report-file /tmp/lynis-report.dat \
    --logfile /tmp/lynis.log 2>/dev/null || true
docker cp -q "$host:/tmp/lynis-report.dat" "lynis/$host-report.dat"
docker exec kali mkdir -p /root/ch13/lynis
docker cp -q "lynis/$host-report.dat" "kali:/root/ch13/lynis/"
echo "report: lynis/$host-report.dat"
