# Chapter 36: the exercise network.
#   tools  compiles two small helpers with Chapter 31's gcc
#   host   jump01, file01 and bkp01, from Chapter 4's sftp01 image
#   red    Kali with Caldera and Atomic Red Team (downloads about 120 MB)
# LAB ONLY: every key and password is published. Never copy them.
FROM corvane-bench:ch34 AS tools
USER root
COPY host/execlog.c host/filewatch.c /src/
RUN gcc -Wall -O2 -shared -fPIC -o /src/execlog.so /src/execlog.c \
 && gcc -Wall -O2 -o /src/filewatch /src/filewatch.c

FROM corvane-sftp01 AS host
COPY host/setup.sh host/role.sh /root/setup/
COPY host/keys /root/setup/keys
COPY --from=tools /src/execlog.so /src/filewatch /root/setup/
RUN bash /root/setup/setup.sh && rm -r /root/setup

FROM corvane-kali:latest AS red
RUN apt-get update -qq \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
    --no-install-recommends caldera \
 && rm -rf /var/lib/apt/lists/*
# Caldera's test agent, for this machine's processor.
RUN cd /usr/share/caldera/plugins/sandcat/gocat \
 && GOFLAGS=-mod=mod GOPROXY=https://proxy.golang.org CGO_ENABLED=0 \
    GOCACHE=/tmp/gocache GOMODCACHE=/tmp/gomod \
    go build -trimpath -ldflags="-s -w" -o /opt/exercise-agent sandcat.go \
 && rm -rf /tmp/gocache /tmp/gomod
# Kali's Caldera 5.3.0 looks for this under a name that the newer
# aiohttp-security has changed. Without the repair its API answers 500.
RUN sed -i "s/get('aiohttp_security_identity_policy')/get(\
aiohttp_security_api.IDENTITY_KEY)/" \
    /usr/share/caldera/app/service/auth_svc.py \
 && grep -q "api.IDENTITY_KEY" /usr/share/caldera/app/service/auth_svc.py
COPY red/local.yml red/agents.yml /usr/share/caldera/conf/
COPY red/start.sh red/collect.py /opt/red/
COPY --chmod=600 host/keys/marta /root/.ssh/marta
COPY files/atomics /opt/atomics
COPY files/ps /tmp/ps
RUN M=/usr/local/share/powershell/Modules && mkdir -p $M/powershell-yaml \
 && unzip -q /tmp/ps/invoke-atomicredteam-2.3.0.zip -d /tmp/ps \
 && mv /tmp/ps/invoke-atomicredteam-2.3.0 $M/Invoke-AtomicRedTeam \
 && unzip -q /tmp/ps/powershell-yaml-0.4.12.nupkg -d $M/powershell-yaml \
 && rm -r /tmp/ps
COPY files/wizard_spider.yaml files/enterprise-attack-20.1.json /opt/intel/
CMD ["bash", "/opt/red/start.sh"]
