#!/bin/bash
# kube-bench on the node. bench.sh [log] shows it the k3s log, too.
cd /opt/kube/kube-bench || exit
J=/usr/local/bin/journalctl
rm -f $J
if [ "$1" = log ]; then      # kube-bench asks for the system's journal
  printf '#!/bin/sh\nexec cat /var/log/k3s.log\n' > $J; chmod +x $J
fi
KUBECONFIG=/etc/rancher/k3s/k3s.yaml PATH=/opt/kube/bin:$PATH \
  ./kube-bench --config-dir cfg run --benchmark k3s-cis-1.11 2>&1
rm -f $J
