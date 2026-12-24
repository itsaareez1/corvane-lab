#!/bin/bash
# mkbase.sh: make the workstation tw-ws07 from Debian's cloud image.
# One boot, without any network: users, files, strace. About 4 minutes.
set -e
. /opt/dfir/vmlib.sh
cd /vm
[ -e lab_key ] || ssh-keygen -q -t ed25519 -N "" -C ikos@home -f lab_key
qemu-img create -q -f qcow2 -F qcow2 \
  -b /dl/debian-13-genericcloud-amd64-20261209-2687.qcow2 /vm/base.qcow2
S=$(mktemp -d)
cp /dl/strace_*.deb /dl/libunwind8_*.deb $S/
tar -C /opt/dfir/seed -cf $S/home.tar connect.ini jobs private
cat > $S/meta-data <<M
instance-id: tw-ws07
local-hostname: tw-ws07
M
cat > $S/network-config <<M
version: 2
ethernets:
  nic0:
    match: {macaddress: "$MAC"}
    addresses: [$GUEST/24]
    routes: [{to: default, via: 10.38.7.1}]
    nameservers: {addresses: [10.38.7.1]}
M
cat > $S/user-data <<M
#cloud-config
hostname: tw-ws07
fqdn: tw-ws07.tidewell.example
timezone: Etc/UTC
ssh_pwauth: false
users:
  - name: ikos
    gecos: Irena Kos
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    lock_passwd: true
    ssh_authorized_keys: ["$(cat lab_key.pub)"]
runcmd:
  - mkdir /run/seed && mount -o ro /dev/disk/by-label/cidata /run/seed
  - dpkg -i /run/seed/libunwind8_*.deb /run/seed/strace_*.deb
  - install -d -o ikos -g ikos -m 700 /home/ikos/.config /home/ikos/.config/tidewell
  - tar -C /home/ikos -xf /run/seed/home.tar
  - mv /home/ikos/connect.ini /home/ikos/.config/tidewell/
  - chown -R ikos:ikos /home/ikos
  - chmod 600 /home/ikos/.config/tidewell/connect.ini
  - chmod 700 /home/ikos/private
  - echo "This machine belongs to the lab of the book." > /etc/corvane-lab
  - systemctl disable --now systemd-timesyncd || true
  - systemctl mask apt-daily.timer apt-daily-upgrade.timer
  - systemctl mask unattended-upgrades.service apt-listchanges.timer
  - touch /etc/cloud/cloud-init.disabled
power_state: {mode: poweroff, condition: true}
M
genisoimage -quiet -output seed.iso -volid cidata -joliet -rock $S
net_up
vm_start base.qcow2 2027-05-17T08:00:00 \
  -drive file=seed.iso,if=virtio,format=raw,readonly=on
vm_wait_off
echo "tw-ws07 is made"
