#!/bin/bash
# kiosk.sh: the label kiosk's web server. After the fix (FIXED=1) the
# kiosk answers only to the label service, so here it answers nobody.
if [ "$FIXED" = 1 ]; then exec sleep infinity; fi
cd /srv/range/kiosk && exec python3 -m http.server 8000 >/dev/null 2>&1
