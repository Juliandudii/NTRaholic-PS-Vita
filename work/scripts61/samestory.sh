#!/bin/bash
# samestory.sh "<scene> <kind> <name>": how much of a story's pictures stays the same
S=/tmp/claude-0/s/686048721286/scratchpad; set -- $1; go=""; [ $1 != 2 ] && go="300 scene $1;"; $S/scripts61/same.sh "20 load 2;${go}450 bot speed 20;460 bot $2 $3" ${FR:-4000} | awk -v n=$3 '$2>480 {t++; split($5,a,","); if ($3>=$5-0) all++; s[$9" "$10" "$11" "$12]++} END{printf "%s: %d pictures, everything the same up to the end in %d;", n, t, all; for(k in s) printf " %s x%d;", k, s[k]; print ""}'
