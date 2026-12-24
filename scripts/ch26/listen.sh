#!/bin/bash
# listen.sh CHANNEL SECONDS FILE: write down what one channel carries.
# It only listens. CHANNEL can be a list, 3,6,11,36,44: then each one
# gets SECONDS, and the files are joined.
iw dev wlan0 info | grep -q "type monitor" ||
  { pkill -x wpa_supplicant; sleep 1; ip link set wlan0 down
    iw dev wlan0 set type monitor && ip link set wlan0 up || exit 1; }
dir=$(mktemp -d)
for c in ${1//,/ }; do
  iw dev wlan0 set channel "$c"
  timeout "$2" tcpdump -Z root --immediate-mode -U -i wlan0 \
    -w "$dir/raw" 2>"$dir/log" ||
    grep -q "packets captured" "$dir/log" || { cat "$dir/log"; exit 1; }
  # the simulator lets some frames through from other channels
  f=$(iw dev wlan0 info | sed -n 's/.*channel.*(\([0-9]*\) MHz).*/\1/p')
  tshark -r "$dir/raw" -Y "radiotap.channel.freq == $f" -F pcap \
    -w "$dir/$c.pcap" 2>/dev/null
done
mergecap -F pcap -w "$3" "$dir"/*.pcap && rm -r "$dir"
echo "$3: $(capinfos -c -M -T -r "$3" | cut -f2) frames"
