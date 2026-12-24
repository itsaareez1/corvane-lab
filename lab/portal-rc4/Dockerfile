# Chapter 20: the portal's release candidate 2.15.0-rc4 (Monday's
# fixes) and, from the same image, the Partner API 2.3.1 (ROLE
# partnerapi) and its migration job (ROLE partnermigrate). Built on the
# rc3 image, plus two packages from Debian 13 (debs/): python3-graphql-
# core and python3-typing-extensions, for the API's GraphQL endpoint.
# LAB ONLY: deliberately vulnerable.
FROM corvane-portal:2.15-rc3
COPY debs /tmp/debs
RUN dpkg -i /tmp/debs/*.deb && rm -rf /tmp/debs
COPY app/portal.py app/partnerapi.py app/partner_migrate.py \
     app/openapi-v2.json /srv/portal/
COPY entrypoint.sh /srv/portal-entrypoint.sh
