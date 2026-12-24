# Chapter 17: the portal's release candidate 2.15.0-rc1. Built on the
# 2.14.2 image (corvane-portal), plus six packages from Debian 13
# (debs/): python3-pymongo, -bson, -gridfs and -dnspython for the
# tracking data, and python3-ldap3 and -pyasn1 for the LDAP practice
# app. The same image plays the dispatch desk practice app (ROLE
# ldaplab). LAB ONLY: deliberately vulnerable.
FROM corvane-portal
COPY debs /tmp/debs
RUN dpkg -i /tmp/debs/*.deb && rm -rf /tmp/debs
COPY app/portal.py /srv/portal/portal.py
COPY app/src /srv/portal/src
COPY app/templates /srv/portal/templates
RUN cd /srv/portal && rm -rf static && python3 build_static.py
COPY ldaplab /srv/ldaplab
RUN mkdir -p /var/lib/ldap-dispatch \
 && slapadd -f /srv/ldaplab/slapd.conf -l /srv/ldaplab/data.ldif \
 && chown -R openldap:openldap /var/lib/ldap-dispatch
COPY entrypoint.sh /srv/portal-entrypoint.sh
