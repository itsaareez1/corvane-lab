# Chapter 22: ci-runner01, the self-hosted runner that runs Corvane's
# workflows (in production, a virtual machine in Corvane's AWS
# account). Gitea Runner 6.2.1 on the lab's Kali image, so the
# workflows find Git, Bandit, Trivy, gitleaks and ZAP already there;
# Semgrep, cosign and Trivy's database come from fetch.sh. It trusts
# the lab CA, as Kali does after Chapter 14.
# LAB ONLY.
FROM corvane-kali:latest
ARG ARCH=arm64
COPY downloads/gitea-runner-6.2.1-linux-${ARCH} /usr/local/bin/gitea-runner
COPY downloads/cosign-linux-${ARCH} /usr/local/bin/cosign
COPY downloads/semgrep /tmp/semgrep
RUN chmod 755 /usr/local/bin/gitea-runner /usr/local/bin/cosign \
 && python3 -m venv /opt/semgrep \
 && /opt/semgrep/bin/pip install -q --no-index --find-links /tmp/semgrep \
      semgrep==1.190.0 \
 && ln -s /opt/semgrep/bin/semgrep /usr/local/bin/semgrep \
 && rm -rf /tmp/semgrep \
 && useradd --uid 1991 --create-home runner
COPY --chown=runner downloads/trivy-db/db.tar.gz /tmp/trivy-db.tar.gz
RUN mkdir -p /home/runner/.cache/trivy/db \
 && tar -xzf /tmp/trivy-db.tar.gz -C /home/runner/.cache/trivy/db \
 && chown -R runner /home/runner/.cache && rm /tmp/trivy-db.tar.gz
COPY tls/lab-ca.crt /usr/local/share/ca-certificates/corvane-lab-ca.crt
RUN update-ca-certificates >/dev/null
COPY runner-entrypoint.sh /usr/local/bin/runner-entrypoint.sh
USER runner
WORKDIR /home/runner
ENTRYPOINT ["sh", "/usr/local/bin/runner-entrypoint.sh"]
