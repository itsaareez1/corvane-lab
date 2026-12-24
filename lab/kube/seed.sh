#!/bin/bash
# Fill the empty cluster. seed.sh corvane | staging. Runs in kube01.
export PATH=/opt/kube/bin:$PATH KUBECONFIG=/etc/rancher/k3s/k3s.yaml
until kubectl get node kube01 2> /dev/null | grep -q " Ready"; do
  sleep .5; done
until k3s ctr images ls -q 2> /dev/null | grep -q corvane.example; do
  sleep .5; done
C=docker.io/rancher/mirrored-coredns-coredns:1.15.0
k3s ctr images tag --force $C-flat $C > /dev/null
until kubectl get sa default > /dev/null 2>&1; do sleep .3; done
kubectl apply -f /kube/audit.yaml > /dev/null
if [ "$1" = staging ]; then
  kubectl apply -f /kube/staging/ > /dev/null
else
  for f in /kube/corvane/[0-9]*.yaml; do
    kubectl apply -f "$f" > /dev/null; done
  helm install tracking /kube/charts/tracking -n tracking \
    --create-namespace -f /kube/corvane/tracking-values.yaml > /dev/null
  kubectl apply -f /kube/pt-widget.yaml > /dev/null
fi
for who in pt-audit pt-widget; do          # the testers' two keys
  t=$(kubectl create token $who -n audit --duration 48h)
  k=/keys/$who.yaml
  export KUBECONFIG=$k; rm -f $k
  kubectl config set-cluster kube01 --embed-certs \
    --server https://kube01.corvane.example:6443 \
    --certificate-authority /var/lib/rancher/k3s/server/tls/server-ca.crt
  kubectl config set-credentials $who --token "$t"
  kubectl config set-context c --cluster kube01 --user $who
  kubectl config use-context c
  chmod 644 $k
  export KUBECONFIG=/etc/rancher/k3s/k3s.yaml
done > /dev/null
P=$([ "$1" = staging ] && echo 30090 || echo 30080)
until timeout 1 bash -c "</dev/tcp/10.10.92.10/$P" 2> /dev/null; do
  sleep .3; done                            # the outside door is open
kubectl wait pods --all -A --for condition=Ready --timeout 60s \
  > /dev/null && echo "cluster ready"
