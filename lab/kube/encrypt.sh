#!/bin/bash
# After the restart: write every secret again, encrypted this time.
export PATH=/opt/kube/bin:$PATH KUBECONFIG=/etc/rancher/k3s/k3s.yaml
until kubectl get node kube01 2> /dev/null | grep -q " Ready"; do
  sleep .5; done
until k3s secrets-encrypt status 2> /dev/null | grep -q Enabled; do
  sleep .5; done
{
kubectl get secrets -A -o json | kubectl replace -f -
while kubectl get pods -A --no-headers | grep -v Running | grep .; do
  sleep .5; done                      # the old pods have to go first
} > /var/log/encrypt.log 2>&1
