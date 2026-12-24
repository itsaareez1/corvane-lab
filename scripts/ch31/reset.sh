#!/bin/bash
# Put Chapter 31's work folder back to the beginning.
# Run it on your own computer, not in the bench.
cd "$(dirname "$0")" || exit
B=bench:/home/analyst/ch31
docker exec bench sh -c 'pkill beat; rm -rf ~/ch31/* /tmp/* 2>/dev/null; true'
docker exec bench sh -c '
cp -rp /opt/ch31/. ~/ch31/ && cd ~/ch31 && mkdir -p fuzz/seeds &&
rm -rf reset.sh check.sh __pycache__ && export PYTHONDONTWRITEBYTECODE=1 && python3 make_scans.py scans > /dev/null &&
python3 label.py make fuzz/seeds/good.scan ref=CVL-7Q2M4K lane=3 \
  "dest=NORTH DOCK 4" box=1/2 && cp fuzz/seeds/good.scan . &&
make -s -C beat' &&
COPYFILE_DISABLE=1 tar --no-xattrs -cf - -C ../../challenges challenge-31 |
  docker exec -i bench tar -xf - -C /home/analyst/ch31 &&
docker exec bench make -s -C challenge-31 && echo "bench ready"
