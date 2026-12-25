#!/bin/bash
# pxlist.sh "<scene> <kind> <name>" <picture>: every draw of one picture of a story, numbers only
S=/tmp/claude-0/s/686048721286/scratchpad; set -- $1 $2; go=""; [ $1 != 2 ] && go="300 scene $1;"; export PIXLIST=$4; $S/scripts61/pcpix.sh L_$3 0 $(($4 + 1)) $S/sv_A "20 load 2;${go}450 speed 20;460 $2 $3" > /dev/null; grep "^\[px\]" ${OUTP:-$S/v2/62/pcpix}/L_$3.log > $S/v2/62/L_$3.txt; wc -l < $S/v2/62/L_$3.txt
