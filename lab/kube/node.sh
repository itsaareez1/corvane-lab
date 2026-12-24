#!/bin/bash
# Start k3s in a container that plays a machine called kube01.
mkdir -p /etc/rancher/k3s /var/lib/rancher/k3s/agent/images
cd /var/lib/rancher || exit
[ -f wipe ] && rm -rf k3s/server/db wipe \
  k3s/server/cred/encryption-* /var/log/kube-audit.log   # by reset.sh
cp /kube/config$(cat version 2> /dev/null).yaml \
  /etc/rancher/k3s/config.yaml                # "" or "-v2"
cp /kube/audit-policy.yaml /etc/rancher/k3s/
echo "Corvane test file for CHG-0463 on kube01. Not real data." \
  > /root/canary.txt
ln -sf /images/*.tar /var/lib/rancher/k3s/agent/images/
# cgroup v2: processes may not sit in the root group
mkdir -p /sys/fs/cgroup/init
xargs -rn1 < /sys/fs/cgroup/cgroup.procs \
  > /sys/fs/cgroup/init/cgroup.procs 2> /dev/null
sed -e 's/ / +/g' -e 's/^/+/' < /sys/fs/cgroup/cgroup.controllers \
  > /sys/fs/cgroup/cgroup.subtree_control
mount --make-rshared /
export PATH=/opt/kube/bin:$PATH
exec k3s server > /var/log/k3s.log 2>&1
