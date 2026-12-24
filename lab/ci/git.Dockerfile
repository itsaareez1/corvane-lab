# Chapter 22: git.lab.test, the lab's stand-in for GitHub: Gitea 28.5.0
# with Gitea Actions, which reads GitHub Actions workflows. Built on the
# lab's Kali image for its Git; the Gitea binary comes from fetch.sh.
# LAB ONLY.
FROM corvane-kali:latest
ARG ARCH=arm64
COPY downloads/gitea-28.5.0-linux-${ARCH} /usr/local/bin/gitea
RUN chmod 755 /usr/local/bin/gitea \
 && useradd --uid 1990 --home-dir /var/lib/gitea --create-home git
COPY tls/lab-ca.crt /usr/local/share/ca-certificates/corvane-lab-ca.crt
RUN update-ca-certificates >/dev/null
COPY app.ini /etc/gitea/app.ini
COPY tls /etc/gitea/tls
COPY git-entrypoint.sh /usr/local/bin/git-entrypoint.sh
USER git
ENV GITEA_WORK_DIR=/var/lib/gitea HOME=/var/lib/gitea
EXPOSE 443
ENTRYPOINT ["sh", "/usr/local/bin/git-entrypoint.sh"]
