#!/bin/bash
# covers.sh "<scene> <kind> <name> <tick>": writes down everything the main camera draws at that moment
S=/tmp/claude-0/s/686048721286/scratchpad; set -- $1; go=""; [ $1 != 2 ] && go="300 scene $1;"; mkdir -p $S/v2/62/cov; $S/scripts61/pcpix.sh C_$3_$4 0 $(($4 + 2)) $S/sv_A "20 load 2;${go}450 speed 20;460 $2 $3;$4 cover $S/v2/62/cov/$3_$4.txt" > /dev/null; ls -la $S/v2/62/cov/$3_$4.txt | cut -c24-200
