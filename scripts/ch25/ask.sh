#!/bin/bash
# ask.sh Dnn,Dnn: the details behind requirements of the standard.
# Needs ADPASS in the environment and SYSVOL's copy in ./sysvol.
python3 adcheck.py dc01 pt-audit@corp.corvane.example \
  --today 2027-04-14 --sysvol sysvol --detail "$1"
