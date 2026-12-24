#!/bin/bash
# Is the chapter's lab ready?
export DOCKER_CONTEXT=${DOCKER_CONTEXT-}
[ -n "$DOCKER_CONTEXT" ] || unset DOCKER_CONTEXT
ok() { if eval "$2" > /dev/null 2>&1; then echo "PASS  $1"
  else echo "FAIL  $1"; fi; }
K="docker exec kaudit kubectl"
W="$K --kubeconfig /keys/pt-widget.yaml -n tracking"
ok "the cluster answers"              "$K get nodes | grep -q ' Ready'"
ok "every pod is running" \
  "! $K get pods -A --no-headers | grep -v Running | grep ."
ok "you can read settings"            "$K auth can-i list roles -A"
ok "you can't read secrets"           "! $K auth can-i list secrets -A"
ok "the widget's door works"          "$W auth can-i create pods --subresource exec"
ok "trivy works offline" \
  "docker exec kaudit trivy config /root/ch29/tf"
ok "no way out to the internet" \
  "! docker exec kaudit timeout 3 bash -c '</dev/tcp/1.1.1.1/443'"
