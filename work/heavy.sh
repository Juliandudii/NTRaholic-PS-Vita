#!/bin/bash
# heavy.sh <suffix> [names...]: the moments when most picture data turns up at once (numbers only); prints pictures over 8 ms
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; X=$1; shift
( cat <<'L'
h_story9|2930|3050|20 load 2;450 speed 20;460 story story9
h_story6|470|700|20 load 2;450 speed 20;460 story story6
h_night5|1150|1330|20 load 2;300 scene 1;450 speed 20;460 story night_market_story5
h_reward|2490|2590|20 load 2;450 speed 20;460 story lilith_reward
h_spring4|1470|1560|20 load 2;300 scene 7;450 speed 20;460 story hot_spring_story4
h_story4|2500|2600|20 load 2;450 speed 20;460 story story4
h_onsen1|880|960|20 load 2;450 speed 20;460 story shota_pov_onsen1
h_story8|3720|3820|20 load 2;450 speed 20;460 story story8
h_spring4b|1566|1640|20 load 2;300 scene 7;450 speed 20;460 story hot_spring_story4
h_lilith3|546|566|20 load 2;450 speed 20;460 story lilith_fun_3
h_reward2|4190|4206|20 load 2;450 speed 20;460 story lilith_reward
L
) | while IFS='|' read -r n f t c; do [ $# = 0 ] || [[ " $* " == *" $n "* ]] || continue; printf '%s\0' "$n|$f|$t|$c"; done | xargs -0 -P 4 -I{} bash -c 'IFS="|" read -r n f t c <<< "{}"; L=0 T=${T:-400} '$S'/prof.sh "$n'$X'" $f $t '$S'/sv_A "$c" "$OPT" | cut -c1-120; grep "^F" '$S'/a9/r/$n'$X'.tsv | awk -F"\t" -v n=$n "\$3/444000>8{printf \"%d:%.0f \", \$2, \$3/444000; k++} END {print \"   \" n \": \" k+0 \" slow\"}"'
