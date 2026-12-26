#!/bin/bash
# Chapters 5, 24 and 25: the Windows parts on a local evaluation copy.
# Microsoft's Windows Server 2025 evaluation is installed from its disc
# image into a virtual machine on the runner (QEMU with KVM), without
# anybody at the screen: win/autounattend.xml answers Setup's questions,
# and accepts Microsoft's evaluation terms. Chapter 5's own enable-ssh.ps1
# turns SSH on. Then each chapter's Windows scripts run on a fresh copy
# of that machine. The chapters' listings aren't recorded again.
# The machine's administrator password is made up for one run and never
# shown; logging in is by a key that is made here and thrown away.
. "$(dirname "$0")/lib.sh"
X=$(cd ../.github/x86 && pwd)
W=${RUNNER_TEMP:-/tmp}/win; mkdir -p "$W"
SH=${GITHUB_WORKSPACE:-/tmp}/shots; mkdir -p "$SH"
ISO='https://go.microsoft.com/fwlink/?linkid=2345730&clcid=0x409&culture=en-us&country=us'
KEY=$W/id
O="-i $KEY -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null
  -o LogLevel=ERROR -o ConnectTimeout=10 -o BatchMode=yes"
port() { cat "$W/port" 2> /dev/null || echo 2222; }
adm()  { ssh $O -n -p "$(port)" Administrator@127.0.0.1 "$@"; }
# admi, pti: a script goes in on standard input, as in the chapters
admi() { ssh $O -p "$(port)" Administrator@127.0.0.1 \
  '$input | Out-String | iex'; }
pti()  { ssh $O -p "$(port)" pt-audit@127.0.0.1 '$input | Out-String | iex'; }
put()  { local to=$1; shift
  scp -q $O -P "$(port)" "$@" "Administrator@127.0.0.1:$to"; }
lab_ps() { adm "cd C:\\Lab; .\\$1"; }

shot() {
  echo "screendump $W/s.ppm" | socat - "UNIX-CONNECT:$W/mon" > /dev/null 2>&1
  sleep 1; pnmtopng "$W/s.ppm" > "$SH/$1.png" 2> /dev/null || true
}
alive() { [ -s "$W/pid" ] && kill -0 "$(cat "$W/pid")" 2> /dev/null; }
# The virtual machine gets no hardware virtualization of its own (vmx,
# svm off). GitHub's machine is a virtual machine already, and with it
# passed on, Windows didn't start again after Chapter 24's fix had
# switched on virtualization-based security (run 52003468318).
vm() {    # vm DISK [more QEMU arguments]
  local d=$1 nics; shift
  # The first start offers two kinds of network card; later starts use
  # the one that Windows had a driver for.
  case "$(cat "$W/port" 2> /dev/null)" in
    2222) nics="-nic user,model=e1000e,hostfwd=tcp:127.0.0.1:2222-:22";;
    2223) nics="-nic user,net=10.0.3.0/24,model=e1000,hostfwd=tcp:127.0.0.1:2223-:22";;
    *) nics="-nic user,model=e1000e,hostfwd=tcp:127.0.0.1:2222-:22
       -nic user,net=10.0.3.0/24,model=e1000,hostfwd=tcp:127.0.0.1:2223-:22";;
  esac
  qemu-system-x86_64 -name win -machine q35,accel=kvm \
    -cpu host,vmx=off,svm=off,hv_relaxed,hv_vapic,hv_spinlocks=0x1fff,hv_time \
    -smp 4 -m 8192 \
    -drive "file=$d,format=qcow2,media=disk,cache=unsafe" $nics \
    -display none -monitor "unix:$W/mon,server,nowait" \
    -daemonize -pidfile "$W/pid" "$@"
}
copy() {  # copy NAME: a fresh copy of the installed machine, started
  qemu-img create -q -f qcow2 -b "$W/base.qcow2" -F qcow2 "$W/$1.qcow2"
  vm "$W/$1.qcow2"; up 1200
}
up() {    # up SECONDS: wait until SSH answers
  local end=$((SECONDS + $1)) n=0 p
  while [ $SECONDS -lt $end ]; do
    for p in 2222 2223; do
      if ssh $O -n -p $p Administrator@127.0.0.1 hostname > /dev/null 2>&1
      then echo $p > "$W/port"; return 0; fi
    done
    alive || { echo "the machine has stopped"; return 1; }
    n=$((n + 1)); [ $((n % 16)) -ne 0 ] || shot "$(date +%H%M%S)"
    sleep 15
  done
  shot "no-ssh-$(date +%H%M%S)"; echo "no SSH after $1 seconds"; return 1
}
down() {  # wait until SSH is gone: the restart has begun
  local i
  for i in $(seq 60); do adm hostname > /dev/null 2>&1 || return 0; sleep 5
  done
}
restart() { adm 'Restart-Computer -Force' || true; down; sleep 20; up 2400; }
off() {
  local i
  adm 'Stop-Computer -Force' || true
  for i in $(seq 60); do alive || return 0; sleep 5; done
  stop
}
stop() {  # switch the machine off, whatever it is doing
  alive || return 0
  echo quit | socat - "UNIX-CONNECT:$W/mon" > /dev/null 2>&1; sleep 3
}
show() {
  [ -s "$W/ev-$1.txt" ] || return 0
  echo "::group::$1: what it printed"; mask2 < "$W/ev-$1.txt"
  echo "::endgroup::"
}
ran() {   # ran FILE: "9 of 9", from a transcript of run.ps1
  echo "$(grep -c '^(ok=True' "$1") of $(grep -c '^### PS' "$1")"
}
notwell() {   # notwell FILE: the commands that didn't end well. Shows
  # the first word of each and two lines of what it printed, masked.
  tr -d '\r' < "$1" | awk '
    function out() { if (n && !ok) { print "  command " n " (" w ") printed:"
        for (i = 1; i <= k && i <= 2; i++) print "    " substr(l[i], 1, 150) } }
    /^### PS/ { out(); n++; ok = 0; k = 0; w = $4; next }
    /^\(ok=True/ { ok = 1; next }
    /^\(ok=/ { next }
    NF { l[++k] = $0 }
    END { out() }' | mask
}

base() {
  echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' |
    sudo tee /etc/udev/rules.d/99-kvm4all.rules > /dev/null
  sudo udevadm control --reload-rules
  sudo udevadm trigger --name-match=kvm
  sudo apt-get update -qq
  sudo apt-get install -y -qq qemu-system-x86 qemu-utils genisoimage \
    netpbm socat > /dev/null
  ssh-keygen -q -t ed25519 -N '' -C corvane-win-lab -f "$KEY"
  local name pw t
  name=$(curl -fL -sS --retry 3 -o "$W/win.iso" -w '%{url_effective}' "$ISO")
  [ "$(stat -c %s "$W/win.iso")" -gt 3000000000 ]
  echo "disc image: ${name##*/}, $(stat -c %s "$W/win.iso") bytes," \
    "SHA-256 $(sha256sum "$W/win.iso" | cut -c1-16)..." | tee "$W/ev-base.txt"
  mkdir "$W/cd"
  pw="$(openssl rand -hex 12)Aa1-"
  sed "s/@PW@/$pw/g" "$X/win/autounattend.xml" > "$W/cd/autounattend.xml"
  # Chapter 5's script, with this run's key in the place of "your key".
  { sed "s|^\$k = .*|\$k = \"$(cat "$KEY.pub")\"|" \
      ../scripts/ch05/enable-ssh.ps1
    cat "$X/win/first-state.ps1"; } > "$W/cd/first.ps1"
  grep -qF "$(cut -d' ' -f2 "$KEY.pub")" "$W/cd/first.ps1"
  genisoimage -quiet -J -r -V UNATTEND -o "$W/cd.iso" "$W/cd"
  rm -r "$W/cd"
  qemu-img create -q -f qcow2 "$W/base.qcow2" 64G
  vm "$W/base.qcow2" -drive "file=$W/win.iso,media=cdrom,readonly=on" \
    -drive "file=$W/cd.iso,media=cdrom,readonly=on"
  t=$SECONDS
  up 3000 || {
    ssh $O -v -n -p 2222 Administrator@127.0.0.1 hostname 2>&1 |
      grep -v -i -e identity -e 'key:' | tail -n 6
    return 1; }
  echo "installed, and SSH answers with the key, after" \
    "$(( (SECONDS - t) / 60 )) minutes" >> "$W/ev-base.txt"
  shot installed
  { echo "--- after enable-ssh.ps1"; adm 'Get-Content C:\first-state.txt'
    admi < "$X/win/facts.ps1"; } >> "$W/ev-base.txt"
  off
  rm "$W/win.iso" "$W/cd.iso"
  echo "hypervisor: QEMU $(qemu-system-x86_64 --version |
    sed -n 's/.*version \([0-9.]*\).*/\1/p') with KVM" >> "$W/ev-base.txt"
}

# Chapter 5: the practical lab's staged intrusion and its clean-up, on
# the evaluation machine. Sysmon isn't installed here.
ch05() {
  copy c5
  adm 'mkdir C:\lab | Out-Null'
  put C:/lab/ ../scripts/ch05/run.ps1 ../scripts/ch05/stage-incident.txt \
    ../scripts/ch05/reset-incident.txt
  # The chapter's own folder and file, made as its section on
  # permissions makes them, before the incident is staged.
  adm 'New-Item -ItemType Directory C:\Corvane\Finance -Force | Out-Null; Set-Content C:\Corvane\Finance\q4-forecast.txt "Q4 forecast (lab data)"; icacls C:\Corvane\Finance' \
    > "$W/finance.out"
  local f
  for f in stage-incident reset-incident; do
    adm "powershell -ExecutionPolicy Bypass -File C:\\lab\\run.ps1 -File C:\\lab\\$f.txt" \
      > "$W/$f.out" || true
  done
  { echo "--- icacls C:\\Corvane\\Finance, as made"; cat "$W/finance.out"
    echo "stage-incident.txt: $(ran "$W/stage-incident.out") commands ended well"
    notwell "$W/stage-incident.out"
    echo "reset-incident.txt: $(ran "$W/reset-incident.out") commands ended well"
    notwell "$W/reset-incident.out"
    admi < "$X/win/ch05-check.ps1"; } > "$W/ev-ch05.txt"
  off; rm "$W/c5.qcow2"
  note "$(sed -n 3p "$W/ev-base.txt")"
  note "stage-incident.txt $(ran "$W/stage-incident.out")"
  [ "$(grep -c '^### PS' "$W/stage-incident.out")" -ge 9 ]
  [ "$(grep -c '^(ok=True' "$W/stage-incident.out")" -ge 8 ]
  grep -q '^event 4720 in Security: [1-9]' "$W/ev-ch05.txt"
  grep -q '^event 7045 in System: [1-9]' "$W/ev-ch05.txt"
}

# Chapter 24: app01 from win-setup.ps1, the retest before and after
# Marta's fixes, and the build standard.
ch24() {
  local d=../scripts/ch24 e="$W/ev-ch24.txt"
  copy c24
  adm 'Rename-Computer app01 -Force | Out-Null'
  restart
  adm 'mkdir C:\Lab | Out-Null'
  put C:/Lab/ $d/windows/*
  adm "cd C:\\Lab; powershell -ExecutionPolicy Bypass -File win-setup.ps1 -Key '$(cat "$KEY.pub")'" \
    > "$W/setup.out" 2>&1 || true
  tail -n 1 "$W/setup.out" > "$e"
  grep -q 'app01 is ready' "$W/setup.out"
  restart
  { echo "--- as pt-audit: icacls C:\\ | Select-String Authenticated"
    ssh $O -n -p "$(port)" pt-audit@127.0.0.1 \
      'icacls C:\ | Select-String Authenticated'
    echo "--- an ordinary user in a new folder in C:\\"
    adm 'mkdir C:\x86new | Out-Null; Set-Content C:\x86new\prog.txt admin; icacls C:\x86new'
    pti <<'PS'
try { Set-Content C:\x86new\new.txt pt -EA Stop; 'creates a new file: yes' }
catch { 'creates a new file: no' }
try { Set-Content C:\x86new\prog.txt pt -EA Stop
      'replaces a file that is there: yes' }
catch { 'replaces a file that is there: no' }
PS
    echo "--- retest.ps1, before"; pti < $d/windows/retest.ps1; } >> "$e"
  admi < $d/windows/marta-facts.ps1 > "$W/app01.facts"
  echo "before: $(python3 $d/stdcheck.py $d/windows/build-standard-win.csv \
    "$W/app01.facts" | tail -n 1)" >> "$e"
  adm 'powershell -ExecutionPolicy Bypass -File C:\Lab\marta-fix.ps1' \
    | tail -n 1 >> "$e"
  restart
  { echo "--- retest.ps1, after"; pti < $d/windows/retest.ps1; } >> "$e"
  admi < $d/windows/marta-facts.ps1 > "$W/app01-after.facts"
  python3 $d/stdcheck.py $d/windows/build-standard-win.csv \
    "$W/app01-after.facts" > "$W/std-after.txt" || true
  echo "after: $(tail -n 1 "$W/std-after.txt")" >> "$e"
  grep FAIL -A1 "$W/std-after.txt" >> "$e" || true
  off; rm "$W/c24.qcow2"
  note "$(grep '^before: ' "$e")"; note "$(grep '^after: ' "$e")"
  [ "$(grep -c '^F9[2-5]  OPEN ' "$e")" -eq 4 ]
  [ "$(grep -c '^F9[2-5]  FIXED' "$e")" -eq 4 ]
  note "still failing: $(grep -o '^W[0-9]*  FAIL' "$e" | cut -c1-3 | paste -sd' ')"
  grep -q "^after: [01] of the standard's checks failed" "$e"
}

# Chapter 25: dc01 as the first domain controller of Corvane's domain,
# the company loaded, certificate services, and Marta's change.
ch25() {
  local e="$W/ev-ch25.txt" i users
  copy c25
  adm 'Rename-Computer dc01 -Force | Out-Null'
  restart
  adm 'mkdir C:\Lab | Out-Null'
  put C:/Lab/ ../scripts/ch25/win/*.ps1 ad/domain.json
  lab_ps new-forest.ps1 > "$W/forest.out" 2>&1 || true
  tail -n 4 "$W/forest.out" > "$e"
  down; sleep 30; up 3000
  for i in $(seq 80); do
    adm 'Get-ADDomain | Out-Null; echo directory-is-up' 2> /dev/null |
      grep -q directory-is-up && break
    sleep 15
  done
  lab_ps seed-win.ps1 > "$W/seed.out" 2>&1 || true
  echo "seed-win.ps1 printed $(wc -l < "$W/seed.out") lines" >> "$e"
  users=$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["users"]))' ad/domain.json)
  echo "accounts in the domain file: $users; in the directory: $(adm \
    '(Get-ADUser -Filter *).Count' | tr -d '\r')" >> "$e"
  { lab_ps ca-setup.ps1 2>&1 | tail -n 1
    echo "--- dc-facts.ps1"; lab_ps dc-facts.ps1
    echo "--- ca-audit.ps1, before"; lab_ps ca-audit.ps1
    lab_ps laps-setup.ps1 2>&1 | tail -n 1
    lab_ps audit-setup.ps1 2>&1 | tail -n 1
    lab_ps marta-fix.ps1 2>&1 | tail -n 1
    echo "--- ca-audit.ps1, after"
    lab_ps ca-audit.ps1 | grep -E 'CA:|RemoteAccess|FAIL'
    lab_ps helpdesk-fix.ps1 2>&1 | tail -n 1
    echo "--- dc-events.ps1"; lab_ps dc-events.ps1; } >> "$e" 2>&1 || true
  off; rm "$W/c25.qcow2"
  note "$(grep '^accounts in' "$e")"
  grep -q 'is ready' "$e"
  grep -q '^FAIL RemoteAccess' "$e"
  grep -q '^CHG-0455 done' "$e"
  grep -q '^ok   RemoteAccess' "$e"
  [ "$(sed -n '/ca-audit.ps1, after/,$p' "$e" | grep -c '^FAIL')" -eq 0 ]
  grep -q '^LAPS is ready' "$e"
  grep -q '^logging is on' "$e"
}

first base; show base
for c in ch05 ch24 ch25; do
  stage $c $c || { shot "stopped-in-$c"
    # the scripts' last lines, without the lines that repeat a command
    tail -n 12 "$W"/forest.out "$W"/seed.out "$W"/setup.out 2> /dev/null |
      grep -v -e '^ *+' -e '^###' | mask2 | tail -n 40; }
  show $c; stop
  rm -f "$W"/c*.qcow2
done
finish
