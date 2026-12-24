#!/bin/bash
# The exercise network, from your own computer.
#   emu.sh start             everything as new, with Corvane's old rules
#   emu.sh rules FILE        give the SIEM another rule file (rules/)
#   emu.sh log on|off        report every started program, renamed file
#   emu.sh logins on|off     send the login lines to the SIEM as well
#   emu.sh repair            Marta's two repairs
#   emu.sh day               a normal day, in half a minute
#   emu.sh tidewell on|off   the supplier's own computer
#   emu.sh stop              switch everything off
cd "$(dirname "$0")/../../lab" || exit
C="docker compose -p corvane-emu -f compose.ch36.yaml"
hosts="jump01 file01 bkp01"
quiet() { "$@" > /dev/null 2>&1; }
new() { quiet docker exec emu-siem01 python3 -c "import urllib.request as u
u.urlopen(u.Request('http://127.0.0.1:8000/', method='DELETE'))"; }
case "$1" in
  start)
    $C up -d --force-recreate -t 1 > /tmp/emu.log 2>&1 ||
      { tail -3 /tmp/emu.log; exit 1; }
    until docker exec emu-wms01 python3 -c "import urllib.request as u
assert b'RUN' in u.urlopen('http://127.0.0.1:8080').read()" 2> /dev/null &&
      quiet docker exec kali-red curl -sf http://127.0.0.1:8888 &&
      quiet docker exec emu-bkp01 test -e /etc/role.done
    do sleep 1; done
    quiet docker exec kali-red cp -r /opt/ch36/. /root/ch36/
    new
    echo "the exercise network is ready" ;;
  rules)
    docker exec -i emu-siem01 tee /etc/siem/rules < "../scripts/ch36/rules/$2" \
      | grep -c "^id:" | sed 's/$/ rules loaded/' ;;
  log)
    for h in $hosts; do
      if [ "$2" = on ]; then
        quiet docker exec "emu-$h" touch /etc/execlog.on
        quiet docker exec "emu-$h" systemctl start filewatch
      else
        quiet docker exec "emu-$h" rm -f /etc/execlog.on
        quiet docker exec "emu-$h" systemctl stop filewatch
      fi
    done
    echo "programs and files: $2" ;;
  logins)
    for h in $hosts; do
      if [ "$2" = on ]; then s='s/^authpriv/auth.*;authpriv/'
      else s='s/^auth\.\*;authpriv/authpriv/'; fi
      quiet docker exec "emu-$h" sed -i "$s" /etc/rsyslog.d/90-siem.conf
      quiet docker exec "emu-$h" systemctl restart rsyslog
    done
    echo "login lines: $2" ;;
  repair)
    # 1. The old copy job and its key go. file01 keeps a new key.
    quiet docker exec emu-jump01 rm -r /opt/copyjob
    quiet docker exec emu-file01 bash -c '
      ssh-keygen -q -t ed25519 -N "" -f /root/new </dev/null
      cat /root/new.pub > /home/svc-copy/.ssh/authorized_keys
      rm /home/svc-copy/.ssh/id_ed25519'
    # 2. The backup server fetches. Nobody can push to it, or delete.
    quiet docker exec emu-bkp01 bash -c '
      rm /home/svc-copy/.ssh/authorized_keys
      chown -R root: /srv/backups/file01'
    echo "repaired" ;;
  day)
    new
    ssh_="ssh -o StrictHostKeyChecking=accept-new -o LogLevel=ERROR"
    quiet docker exec kali-red $ssh_ -i /root/.ssh/marta mlindqvist@file01 \
      uptime
    quiet docker exec -u svc-copy emu-file01 nightly-copy
    # Tidewell's daily look at the disk, from its own computer.
    quiet docker exec emu-tidewell01 ssh -i /run/copy.key -o LogLevel=ERROR \
      -o StrictHostKeyChecking=accept-new tidewell@jump01 df -h /var
    # Dispatch tidies up: twelve old lists get another name.
    quiet docker exec -u svc-copy emu-file01 bash -c 'cd /srv/share/dispatch
      for i in $(seq 1 12); do echo x > old-$i.csv; done
      for i in $(seq 1 12); do mv old-$i.csv done-$i.csv; done
      rm done-*.csv'
    sleep 20
    echo "a normal day is over" ;;
  tidewell)
    if [ "$2" = off ]; then docker exec emu-tidewell01 touch /tmp/off
    else docker exec emu-tidewell01 rm -f /tmp/off; fi
    echo "Tidewell's computer: $2" ;;
  stop) quiet $C stop; echo "stopped" ;;
  *) sed -n '2,11s/^# *//p' "$0" ;;
esac
