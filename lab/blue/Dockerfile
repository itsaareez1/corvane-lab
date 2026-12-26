# Chapter 37: the workbench. Kali with Sigma, YARA and Suricata
# (downloads about 10 MB).
FROM corvane-kali:latest
RUN apt-get update -qq \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
    --no-install-recommends yara suricata sigma-cli \
 && rm -rf /var/lib/apt/lists/* \
 && ln -s /usr/bin/sigma-cli /usr/local/bin/sigma
# Sigma's translators for OpenSearch, which Wazuh's indexer is.
RUN pip3 install --no-deps --break-system-packages \
    pysigma-backend-elasticsearch==2.3.0 pysigma-backend-opensearch==2.2.0
# 600: ssh refuses a key that others can read, and a copy from GitHub
# arrives readable
COPY --chmod=600 emu/host/keys/marta /root/.ssh/marta
COPY emu/files/enterprise-attack-20.1.json /opt/intel/
COPY blue/wazuh/certs/root-ca.pem /opt/intel/lab-ca.pem
WORKDIR /root/ch37
CMD ["sleep", "infinity"]
