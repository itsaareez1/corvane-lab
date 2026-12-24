#!/bin/bash
# CHG-0463, on kube01. First part: what's in the cluster.
export PATH=/opt/kube/bin:$PATH KUBECONFIG=/etc/rancher/k3s/k3s.yaml
cd /kube/corvane-v2 || exit
{
kubectl delete pod debug-tools -n ops --grace-period 0 --force
kubectl delete clusterrolebinding ci-deployer
kubectl delete secret deployer-token -n ci
kubectl delete cronjob rate-import -n batch
kubectl apply -f 40-partner.yaml
helm upgrade tracking tracking -n tracking -f tracking-values.yaml
kubectl rollout status deploy -n partner partner-api --timeout 40s
kubectl rollout status deploy -n tracking tracking --timeout 40s
for f in [1-3]0-*.yaml 50-ci.yaml 60-batch.yaml; do kubectl apply -f "$f"; done
echo -n -v2 > /var/lib/rancher/version
} > /var/log/change.log 2>&1 || cat /var/log/change.log
