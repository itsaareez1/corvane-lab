#!/bin/bash
# jump-setup.sh: makes this container look like jump01 for one check.
# A test account in the group "warehouse", a script that sudo lets
# the group run as root, and (unless FIXED=1) the group's right to
# change that script.
set -e
groupadd -f warehouse
id svc-test >/dev/null 2>&1 ||
  useradd -m -s /bin/bash -G warehouse svc-test
mkdir -p /opt/wms/bin /drop
chmod 1777 /drop
cat > /opt/wms/bin/relabel.sh <<'END'
#!/bin/bash
# Reprints the labels of one pallet. Installed 2027-11-20 (returns).
exec /opt/wms/bin/labelctl reprint "$1"
END
touch -d "2027-11-20 16:42" /opt/wms/bin/relabel.sh
chown root:warehouse /opt/wms/bin/relabel.sh
if [ "$FIXED" = 1 ]; then
  chown root:root /opt/wms/bin/relabel.sh
  chmod 0755 /opt/wms/bin/relabel.sh
else
  chmod 0775 /opt/wms/bin/relabel.sh
fi
echo '%warehouse ALL=(root) NOPASSWD: /opt/wms/bin/relabel.sh' \
  > /etc/sudoers.d/returns
chmod 0440 /etc/sudoers.d/returns
exec sleep infinity
