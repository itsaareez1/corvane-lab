#!/bin/bash
# dvwa-login.sh [low|medium|high]: signs in to DVWA, the practice
# application at 10.10.20.32, with its well-known default account, and
# sets its security level. Leaves the session in dvwa.jar. LAB ONLY.
D=http://10.10.20.32
rm -f dvwa.jar
t=$(curl -s -c dvwa.jar $D/login.php | grep -o "user_token' value='[0-9a-f]*" |
    grep -o '[0-9a-f]*$')
curl -s -b dvwa.jar -c dvwa.jar -o /dev/null \
  -d "username=admin&password=password&Login=Login&user_token=$t" \
  $D/login.php
sed -i "s/\tsecurity\t[a-z]*/\tsecurity\t${1:-low}/" dvwa.jar
echo "signed in, security ${1:-low}"
