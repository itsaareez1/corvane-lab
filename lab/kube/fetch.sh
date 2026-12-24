#!/bin/bash
# Download k3s, Helm and kube-bench (about 107 MB) and two small images
# (about 22 MB) into Docker volumes, and check the published checksums.
set -e
A=$(docker version --format '{{.Server.Arch}}')
S=$([ "$A" = amd64 ] && echo k3s || echo "k3s-$A")
for v in tools images trivy; do
  docker volume create corvane_kube_$v > /dev/null; done
docker run --rm -v corvane_kube_tools:/t --entrypoint bash \
  corvane-kali:latest -c '
set -e; cd "$(mktemp -d)"; A=$1; S=$2
K=https://github.com/k3s-io/k3s/releases/download/v1.37.4%2Bk3s1
B=https://github.com/aquasecurity/kube-bench/releases/download/v0.17.0
H=helm-v4.3.3-linux-$A.tar.gz; P=kube-bench_0.17.0_linux_$A.tar.gz
curl -fsSLO "$K/$S"; curl -fsSL "$K/sha256sum-$A.txt" >> sums
curl -fsSLO "https://get.helm.sh/$H"
curl -fsSL "https://get.helm.sh/$H.sha256sum" >> sums
curl -fsSLO "$B/$P"; curl -fsSL "$B/kube-bench_0.17.0_checksums.txt" >> sums
grep -E " ($S|$H|$P)\$" sums | sha256sum -c
mkdir -p /t/bin /t/kube-bench
install -m 755 "$S" /t/bin/k3s; ln -sf k3s /t/bin/kubectl
tar xzf "$H"; install -m 755 "linux-$A/helm" /t/bin/
tar xzf "$P" -C /t/kube-bench; ln -sf ../kube-bench/kube-bench /t/bin/
' _ "$A" "$S"
P=rancher/mirrored-pause:3.10.2; C=rancher/mirrored-coredns-coredns:1.15.0
docker pull -q $P; docker pull -q $C
# CoreDNS may share layers with an image you already have, and then Docker
# can't save it as it is. A flat copy always works.
docker create --name corvane-flat $C > /dev/null
docker export corvane-flat | docker import -c 'ENTRYPOINT ["/coredns"]' \
  - docker.io/$C-flat > /dev/null
docker rm corvane-flat > /dev/null
docker save --platform "linux/$A" $P $C-flat | docker run --rm -i \
  -v corvane_kube_images:/i debian:13 sh -c 'cat > /i/system.tar'
# Trivy's vulnerability database comes from Chapter 22's runner
docker run --rm -v corvane_ci-runner-data:/r:ro \
  -v corvane_kube_trivy:/y debian:13 cp -r /r/.cache/trivy/db /y/
