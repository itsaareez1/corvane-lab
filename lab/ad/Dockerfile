# Chapter 25: Active Directory, on Chapter 23's image. No downloads.
FROM corvane-net
COPY domain.json nordlast.json /srv/ad/
COPY seed-samba.py map-drive.py file01.conf file01-shares.sh \
     ad-entrypoint.sh /srv/ad/
RUN chmod +x /srv/ad/*.sh
CMD ["/srv/ad/ad-entrypoint.sh"]
