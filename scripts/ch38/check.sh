#!/bin/bash
# check.sh: is the lab as the chapter expects it?
ok() { if "$@" > /dev/null 2>&1; then echo "PASS  $what"
       else echo "FAIL  $what"; fi; }
what="this machine has no network card"
ok bash -c '! ip -o link | grep -v -e " lo:" -e det0 -e tap0 | grep -q .'
what="the three items of evidence are there"
ok bash -c 'cd evidence && ls tw-ws07-memory.elf tw-ws07-disk.raw \
  fw-tw-ws07.pcap custody.txt'
what="their fingerprints are the ones on record"
ok bash -c 'cd evidence && sha256sum -c --quiet SHA256SUMS'
what="the evidence is read-only"
ok bash -c '[ -z "$(find evidence/ -perm /222)" ]'
what="the tools are in place: Sleuth Kit, Volatility, tshark, YARA"
ok bash -c 'fls -V && vol -h && tshark -v && yara -v'
what="the kernel's symbol table has been downloaded"
ok bash -c 'ls /dl/Debian_6.12.121*cloud-amd64*.json.xz'
what="the sandbox's template is there, and the sandbox is off"
ok bash -c '[ -s /vm/base.qcow2 ] && ! pgrep qemu-system'
