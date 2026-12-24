# Chapter 14: Corvane's customer portal, built as Priya's design note
# describes it. One image plays three parts; ROLE picks which:
#   app   portal-app: Flask, served by gunicorn on HTTP port 8080
#   s3    the lab's stand-in for the S3 invoice bucket (HTTPS)
#   mail  the lab's stand-in for Amazon SES (saves every message)
# Built on the lab's Debian 13 image, plus seven packages from Debian
# 13 (debs/): python3-bcrypt, python3-pymysql, gunicorn and their
# dependencies. LAB ONLY: deliberately imperfect.
FROM corvane-dmz
COPY debs /tmp/debs
RUN dpkg -i /tmp/debs/*.deb && rm -rf /tmp/debs \
 && useradd --system --uid 10001 --home /srv/portal portal
COPY app /srv/portal
RUN cd /srv/portal && python3 build_static.py \
 && mkdir -p /srv/objects /srv/mail && chown portal /srv/mail
COPY entrypoint.sh /srv/portal-entrypoint.sh
WORKDIR /srv/portal
ENTRYPOINT ["/srv/portal-entrypoint.sh"]
