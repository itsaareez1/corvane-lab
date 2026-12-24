#!/bin/bash
# Fetches what Chapter 36's test machine needs, about 60 MB, into
# emu/files/. Run it once, from the lab folder: emu/fetch36.sh
# Everything here is free to use: ATT&CK (MITRE's terms of use),
# Atomic Red Team and Invoke-AtomicRedTeam (MIT), powershell-yaml
# (Apache 2.0), the Adversary Emulation Library (Apache 2.0).
set -eu
cd "$(dirname "$0")/files"
G=https://raw.githubusercontent.com
get() { [ -s "$2" ] || curl -fsSL --create-dirs -o "$2" "$1"; }
get $G/mitre-attack/attack-stix-data/master/enterprise-attack/\
enterprise-attack-20.1.json enterprise-attack-20.1.json
for t in T1018 T1021.004 T1048 T1053.003 T1083 T1087.001 T1098.004 \
         T1486 T1489 T1490 T1552.001 T1560.001; do
  get $G/redcanaryco/atomic-red-team/master/atomics/$t/$t.yaml \
    atomics/$t/$t.yaml
done
get https://github.com/redcanaryco/invoke-atomicredteam/archive/\
refs/tags/v2.3.0.zip ps/invoke-atomicredteam-2.3.0.zip
get https://www.powershellgallery.com/api/v2/package/powershell-yaml/\
0.4.12 ps/powershell-yaml-0.4.12.nupkg
get $G/center-for-threat-informed-defense/adversary_emulation_library/\
master/wizard_spider/Emulation_Plan/yaml/wizard_spider.yaml \
  wizard_spider.yaml
echo "fetched"
