#!/bin/bash
# The exercise network with a real SIEM, from your own computer.
#   blue.sh start             everything as new (takes two minutes)
#   blue.sh format old|new    how the servers write their lines
#   blue.sh day               a normal day, in half a minute
#   blue.sh night             the night of 4 June (section 37.7)
#   blue.sh knock             the visitor tries its key once more
#   blue.sh stop              switch everything off; nothing is kept
cd "$(dirname "$0")/../../lab" || exit
C="docker compose -p corvane-blue -f compose.ch37.yaml"
hosts="jump01 file01 bkp01"
quiet() { "$@" > /dev/null 2>&1; }
on() { h=$1; shift; docker exec "blue-$h" "$@"; }
case "$1" in
  start)
    # Chapter 36's network has the same addresses. Only one can be up.
    quiet docker compose -p corvane-emu -f compose.ch36.yaml down -t 1
    quiet $C down -v -t 1
    $C up -d > /tmp/blue.log 2>&1 || { tail -3 /tmp/blue.log; exit 1; }
    until quiet on bkp01 test -e /etc/role.done; do sleep 1; done
    # Tuesday's repairs and changes are in (CHG-0477, CHG-0478).
    quiet on jump01 rm -r /opt/copyjob
    quiet on file01 bash -c 'ssh-keygen -q -t ed25519 -N "" -f /root/new \
      </dev/null; cat /root/new.pub > /home/svc-copy/.ssh/authorized_keys
      rm /home/svc-copy/.ssh/id_ed25519'
    quiet on bkp01 bash -c 'rm /home/svc-copy/.ssh/authorized_keys
      chown -R root: /srv/backups/file01'
    quiet on jump01 bash -c \
      'echo FOLDERS=/home/tidewell/.ssh > /etc/filewatch.conf'
    # Since Tuesday the backup server fetches. Nobody can push to it.
    quiet on bkp01 bash -c 'ssh-keygen -q -t ed25519 -N "" -f /root/fetch \
      < /dev/null; cp /night/fetch-copy /usr/local/sbin/
      touch -d "2027-06-02 23:10" /srv/backups/file01/dispatch-2027-06-02.tgz'
    on bkp01 cat /root/fetch.pub | quiet docker exec -i blue-file01 \
      tee /home/svc-copy/.ssh/authorized_keys
    for h in $hosts; do
      # During an incident Marta's login may act as root.
      quiet on $h bash -c 'echo "mlindqvist ALL=(ALL) NOPASSWD: ALL" \
        > /etc/sudoers.d/marta; touch /etc/execlog.on
        sed -i "s/^authpriv/auth.*;authpriv/" /etc/rsyslog.d/90-siem.conf
        systemctl restart rsyslog; systemctl start filewatch
        rm -rf /root/keys'
    done
    # Wazuh: keep every line searchable, not only the alerts.
    until quiet on siem01 grep -q "enabled: false" /etc/filebeat/filebeat.yml
    do sleep 1; done
    quiet on siem01 sed -i '/archives:/{n;s/false/true/}' \
      /etc/filebeat/filebeat.yml
    quiet on siem01 s6-svc -r /var/run/s6/services/filebeat
    until quiet docker exec kali-blue curl -sfk -u admin:SecretPassword \
        "https://wazuh.indexer:9200/_cat/indices/wazuh-archives-*" &&
      docker exec kali-blue curl -sk -o /dev/null -w '%{http_code}' \
        https://wazuh.dashboard:5601/status | grep -q 401
    do sleep 2; done
    quiet docker exec kali-blue cp -r /opt/ch37/. /root/ch37/
    # A first line of each server must have been stored.
    for h in $hosts; do quiet on $h logger -p user.info -t lab ready; done
    until [ "$(docker exec kali-blue /root/ch37/wz count \
      'location:10.10.94.5' 2> /dev/null || echo 0)" -ge 8 ] &&
      [ "$(docker exec kali-blue /root/ch37/wz count \
      'location:10.10.94.45' 2> /dev/null || echo 0)" -ge 1 ]
    do sleep 3; done
    echo "the network and its SIEM are ready" ;;
  format)
    if [ "$2" = new ]; then t=RSYSLOG_TraditionalForwardFormat
    else t=RSYSLOG_SyslogProtocol23Format; fi
    for h in $hosts; do
      quiet on $h sed -i "s/;RSYSLOG_.*/;$t/" /etc/rsyslog.d/90-siem.conf
      quiet on $h systemctl restart rsyslog
    done
    sleep 50                # let a few new lines arrive
    echo "format of the servers' lines: $2" ;;
  day)
    ssh_="ssh -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR"
    quiet docker exec kali-blue $ssh_ -i /root/.ssh/marta \
      mlindqvist@file01 uptime
    quiet on bkp01 fetch-copy
    quiet on tidewell01 $ssh_ -i /run/copy.key tidewell@jump01 df -h /var
    # Dispatch tidies up: twelve old lists get another name.
    quiet docker exec -u svc-copy blue-file01 bash -c 'cd /srv/share/dispatch
      for i in $(seq 1 12); do echo x > old-$i.csv; done
      for i in $(seq 1 12); do mv old-$i.csv done-$i.csv; done
      rm done-*.csv'
    sleep 20
    echo "a normal day is over" ;;
  night)
    # The packets of the supplier's tunnel are kept, as on the firewall.
    docker exec -d blue-visitor tcpdump -i eth0 -U -w /tmp/night.pcap
    sleep 1
    quiet on visitor sh /night/night.sh
    quiet on visitor pkill -INT tcpdump
    quiet docker exec kali-blue mkdir -p /root/ch37/evidence
    on visitor cat /tmp/night.pcap | quiet docker exec -i kali-blue \
      tee /root/ch37/evidence/tunnel.pcap
    sleep 15
    echo "the night is over" ;;
  knock)
    k="ssh -o BatchMode=yes -o ConnectTimeout=5 -o LogLevel=ERROR"
    if quiet on visitor $k -i /tmp/vk tidewell@jump01 true
    then echo "the visitor's key:      still opens the door"
    else echo "the visitor's key:      the door stays shut"; fi
    if quiet on visitor sh -c 'SSH_ASKPASS=/tmp/say \
        SSH_ASKPASS_REQUIRE=force setsid -w ssh -o LogLevel=ERROR \
        -o PreferredAuthentications=password \
        -o NumberOfPasswordPrompts=1 tidewell@jump01 true < /dev/null'
    then echo "the visitor's password: still opens the door"
    else echo "the visitor's password: the door stays shut"; fi ;;
  stop) quiet $C down -v -t 2; echo "stopped" ;;
  *) sed -n '2,8s/^# *//p' "$0" ;;
esac
