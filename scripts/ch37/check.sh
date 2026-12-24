#!/bin/bash
# check.sh: is the lab as the chapter expects it?
ok() { if "$@" > /dev/null 2>&1; then echo "PASS  $what"
       else echo "FAIL  $what"; fi; }
what="the network has no way out"
ok bash -c '! curl -s -m 3 -o /dev/null https://example.com'
what="the three servers answer Marta's login"
ok bash -c 'for s in jump01 file01 bkp01; do ./marta $s true || exit 1; done'
what="the warehouse system runs"
ok bash -c 'curl -s -m 3 http://wms01:8080 | grep -q RUNNING'
what="Wazuh's manager answers"
ok ./wz test "jump01 test: hello"
what="Wazuh's indexer answers, and its certificate is checked"
ok ./wz count "*"
what="the dashboard answers"
ok bash -c 'curl -s -m 5 --cacert /opt/intel/lab-ca.pem -o /dev/null \
  -w "%{http_code}" https://wazuh.dashboard:5601/status | grep -q 401'
