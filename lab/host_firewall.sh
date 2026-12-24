#!/usr/bin/env bash
# host_firewall.sh: stop lab containers from opening connections to
# the computer they run on.
#
# Why: Docker "internal" networks block the internet, but the host
# still answers on each network's gateway address (10.10.20.1 and
# so on). A target you exploit could reach SSH or anything else
# listening on the host. This rule drops NEW connections from the
# lab range to the host. Replies to connections the host starts,
# such as your browser going through the gateway, still work.
#
# Linux: the rule goes into this computer's own firewall, so run
# it with sudo. macOS and Windows: Docker runs inside a small Linux
# VM, and that VM is the "host" the containers can reach. The
# script puts the rule there through a privileged container, so no
# sudo is needed.
#
# Usage: ./host_firewall.sh on | off | status   (sudo on Linux)
# The rule does not survive a reboot of the host or the VM.
# Run "on" again after each one.

set -eu
LAB=10.10.0.0/16
RULE=(INPUT -s "$LAB" -m conntrack --ctstate NEW
      -m comment --comment corvane-lab -j DROP)

if [ "$(uname -s)" = Linux ]; then
  ipt() { iptables "$@"; }
else
  # Enter the VM's network namespace and use its iptables.
  ipt() {
    docker run --rm --privileged --pid=host corvane-kali \
      nsenter -t 1 -m -n iptables "$@"
  }
fi

case "${1:-status}" in
  on)
    ipt -C "${RULE[@]}" 2>/dev/null \
      || ipt -I "${RULE[@]}"
    echo "on: lab containers cannot open connections to this host"
    ;;
  off)
    while ipt -D "${RULE[@]}" 2>/dev/null; do :; done
    echo "off: rule removed"
    ;;
  status)
    if ipt -C "${RULE[@]}" 2>/dev/null; then
      echo "on"
    else
      echo "off"
    fi
    ;;
  *)
    echo "usage: $0 on|off|status" >&2
    exit 2
    ;;
esac
