#!/bin/bash
# lay.sh <name> <tick> <save folder> "<commands>": layers drawn and layers that are not hidden behind opaque ones, for each target of one picture
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; SIM_EARLY=1 SIM_PIX=1 SHOT="$2" PROG=$S/simgp/ntraholic T=${T:-500} ./sg.sh y_$1 $(($2+3)) $S/$3 "$4"; echo "== $1"; grep "layers of a target" simg/y_$1/log | sed 's/.*layers of a target with //' | cut -c1-100; grep -c "" simg/y_$1/log; rm -rf simg/y_$1
