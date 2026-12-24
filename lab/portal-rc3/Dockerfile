# Chapter 19: the portal's release candidate 2.15.0-rc3: Friday's
# fixes, with 2.15's server-side features (proof of delivery, webhooks,
# notification emails) as they were. Built on the rc2 image. The same
# image plays ECS's metadata endpoint (ROLE meta), the internal rate
# card service (ROLE rates) and your test site (ROLE tester). The lab
# CA stands in for the public CAs a real server trusts. LAB ONLY:
# deliberately vulnerable.
FROM corvane-portal:2.15-rc2
COPY app/portal.py app/tester.py app/meta.py app/rates.py /srv/portal/
COPY app/src /srv/portal/src
COPY app/templates /srv/portal/templates
COPY pod /srv/pod
COPY lab-ca.crt /etc/ssl/certs/corvane-lab-ca.pem
RUN ln -sf corvane-lab-ca.pem /etc/ssl/certs/5e391baf.0 && \
    cd /srv/portal && rm -rf static && python3 build_static.py
COPY entrypoint.sh /srv/portal-entrypoint.sh
