# Chapter 12: ftp01, Corvane's old carrier download server.
# It was listed in DNS but switched off during Chapter 11. The
# warehouse team switched it back on because carriers still use it.
#   Apache httpd 2.4.49 (Unix)   carrier documents over HTTP
#   OpenSSH (Debian 10)          for IT Operations and the scan account
# The base image is Apache's own 2.4.49 build on Debian 10 (buster)
# as it shipped in 2021, so most of its packages are years out of
# date, and Debian 10 itself is past the end of its support.
# LAB ONLY: vulnerable on purpose (CVE-2021-41773, CVE-2021-42013 and
# many old Debian packages). Never put it on a real network.
ARG HTTPD_IMAGE=httpd:2.4.49
FROM ${HTTPD_IMAGE}

# Debian 10 has moved to archive.debian.org. Install only from the
# release itself, with no security updates, so nothing else changes.
RUN printf 'deb http://archive.debian.org/debian buster main\n' \
      > /etc/apt/sources.list \
 && apt-get -o Acquire::Check-Valid-Until=false update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y \
      --no-install-recommends openssh-server \
 && rm -rf /var/lib/apt/lists/*

# The scan account IT Operations made for the authenticated scan.
# It can log in with the lab key only, and has no sudo.
COPY svc-scan.pub /tmp/svc-scan.pub
RUN useradd -m -s /bin/bash -c "Vulnerability scanning (ticket IT-2291)" \
      svc-scan \
 && install -d -m 700 -o svc-scan -g svc-scan /home/svc-scan/.ssh \
 && install -m 600 -o svc-scan -g svc-scan /tmp/svc-scan.pub \
      /home/svc-scan/.ssh/authorized_keys \
 && rm /tmp/svc-scan.pub \
 && printf '\n# Corvane: keys only, no root\nPasswordAuthentication no\nPermitRootLogin no\n' \
      >> /etc/ssh/sshd_config \
 && mkdir -p /run/sshd

# Fancy directory listings for the downloads (this also maps /icons/).
# The mistake: someone "fixed" a 403 error by allowing access to the
# whole filesystem, which is what makes CVE-2021-41773 readable.
RUN c=/usr/local/apache2/conf/httpd.conf \
 && sed -i 's|^#Include conf/extra/httpd-autoindex.conf|Include conf/extra/httpd-autoindex.conf|' $c \
 && sed -i '/^<Directory \/>/,/^<\/Directory>/ s/Require all denied/Require all granted/' $c \
 && grep -q '^Include conf/extra/httpd-autoindex.conf' $c \
 && grep -A3 '^<Directory />' $c | grep -q 'Require all granted'
COPY htdocs/ /usr/local/apache2/htdocs/
COPY entrypoint.sh /entrypoint.sh
CMD ["/entrypoint.sh"]
