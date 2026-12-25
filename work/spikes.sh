#!/bin/bash
# spikes.sh <suffix> [names...]: moments when something new appears; prints the slow pictures (over 8 ms) of each
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; X=$1; shift; A=$S/sv_A
( cat <<'L'
s_title|30|330|sv_A|150 pad down;170 pad down;190 pad down;210 pad ok;240 pad r;260 pad r;280 pad r;300 pad back
s_home|440|760|sv_A|20 load 2;480 pad triangle;520 pad down;540 pad ok;580 pad back;600 pad back;640 pad start;680 pad back
s_walk|440|900|sv_A|20 load 2;480 stick l 0.8 0;560 stick l 0 0.9;640 stick l -0.9 0;720 stick l 0 -0.9;800 stick l 0 0
s_street|690|900|sv_A|20 load 2;460 scene 1;760 stick l 0.9 0;850 stick l 0 0
s_ride|690|1100|sv_A|20 load 2;460 scene 5;700 pad ok
s_battle|690|1000|sv_A|20 load 2;460 scene 6;700 pad ok
s_story|470|800|sv_A|20 load 2;480 story story0
s_chat|470|900|sv_A|20 load 2;480 chat 1
s_spring|690|900|sv_A|20 load 2;460 scene 7;760 stick l 0.9 0;850 stick l 0 0
s_balcony|690|900|sv_A|20 load 2;460 scene 3;760 pad ok;800 pad ok
L
) | while IFS='|' read -r n f t s c; do [ $# = 0 ] || [[ " $* " == *" $n "* ]] || continue; printf '%s\0' "$n|$f|$t|$s|$c"; done | xargs -0 -P 4 -I{} bash -c 'IFS="|" read -r n f t s c <<< "{}"; L=0 T=${T:-170} '$S'/prof.sh "$n'$X'" $f $t '$S'/$s "$c" "$OPT" | cut -c1-120; grep "^F" '$S'/a9/r/$n'$X'.tsv | awk -F"\t" -v n=$n "\$3/444000>8{printf \"%d:%.0f \", \$2, \$3/444000; k++} END {print \"   \" n \": \" k+0 \" slow\"}"'
