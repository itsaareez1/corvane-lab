# Chapter 18: the portal's release candidate 2.15.0-rc2: Thursday's
# fixes, the Partner API's place in the lab, and the browser-side
# changes. Built on the 2.15.0-rc1 image (corvane-portal:2.15). The
# same image plays the map vendor's CDN (ROLE cdn) and your test site
# (ROLE tester). LAB ONLY: deliberately vulnerable.
FROM corvane-portal:2.15
COPY app/portal.py app/cdn.py app/tester.py /srv/portal/
COPY app/src /srv/portal/src
COPY app/templates /srv/portal/templates
RUN cd /srv/portal && rm -rf static && python3 build_static.py
COPY entrypoint.sh /srv/portal-entrypoint.sh
