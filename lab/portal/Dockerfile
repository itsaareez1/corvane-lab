# Chapter 14: Corvane's customer portal, built as Priya's design note
# describes it. One image plays three parts; ROLE picks which:
#   app   portal-app: Flask, served by gunicorn on HTTP port 8080
#   s3    the lab's stand-in for the S3 invoice bucket (HTTPS)
#   mail  the lab's stand-in for Amazon SES (saves every message)
# Built on the lab's Debian 13 image, plus seven packages from Debian
# 13 (debs/): python3-bcrypt, python3-pymysql, gunicorn and their
# dependencies. LAB ONLY: deliberately imperfect.
# Six of the seven fit every processor. The bcrypt package in debs/ is
# the ARM build; on an x86 computer the build takes Debian's own
# package of the same version instead (one small download).
FROM corvane-dmz
COPY debs /tmp/debs
RUN if [ "$(dpkg --print-architecture)" = arm64 ]; then \
      dpkg -i /tmp/debs/*.deb; \
    else \
      dpkg -i /tmp/debs/*_all.deb && apt-get update \
      && apt-get install -y --no-install-recommends \
           python3-bcrypt=4.2.0-2.1+b1 \
      && rm -rf /var/lib/apt/lists/*; \
    fi \
 && rm -rf /tmp/debs \
 && useradd --system --uid 10001 --home /srv/portal portal
COPY app /srv/portal
RUN cd /srv/portal && python3 build_static.py \
 && mkdir -p /srv/objects /srv/mail && chown portal /srv/mail
COPY entrypoint.sh /srv/portal-entrypoint.sh
WORKDIR /srv/portal
ENTRYPOINT ["/srv/portal-entrypoint.sh"]
