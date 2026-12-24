#!/bin/bash
# Chapter 26: give every container in the wireless lab its own virtual
# radio. Run on the host after "docker compose ... up -d".
#   radios.sh up      load the simulator, hand out the radios
#   radios.sh down    take the simulator away again
# Needs a Linux kernel with mac80211_hwsim (section "Update the Lab").
R=(kali-wifi wap07 wap02 ap-dispatch ap-cafe scan07 lt-kmoen ph-lheide
   visitor conv-panel test-ap test-sta)
root() { docker run --rm --privileged --net host --pid host \
           -v /lib/modules:/lib/modules:ro corvane-kali bash -c "$1"; }
root "modprobe -r mac80211_hwsim 2>/dev/null; modprobe hci_vhci"
[ "$1" = down ] && { echo "radios gone"; exit; }
load="modprobe mac80211_hwsim radios=${#R[@]} || exit 1; sleep 0.5"
for i in "${!R[@]}"; do
  pid=$(docker inspect -f '{{.State.Pid}}' "${R[$i]}") || exit 1
  load+="; p=\$(ls /sys/class/ieee80211 | sort -V | sed -n 1p)"
  load+="; w=\$(ls /sys/class/ieee80211/\$p/device/net)"
  load+="; ip link set \$w name wl$i; iw phy \$p set netns $pid"
done
root "$load" || { echo "no mac80211_hwsim in this kernel"; exit 1; }
for i in "${!R[@]}"; do
  docker exec "${R[$i]}" ip link set "wl$i" name wlan0
done
echo "${#R[@]} radios handed out"
