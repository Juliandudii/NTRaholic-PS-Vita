#!/bin/bash
# land.sh <log> [places]: packs the painted surroundings
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port/art; log=$1; shift; LAND_CACHE=$S/v2/69/cache OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 timeout 1700 $S/venv/bin/python make_land.py "$@" > $log 2>&1; echo "end $?" >> $log
