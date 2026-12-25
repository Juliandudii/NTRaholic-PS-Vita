#!/bin/bash
# zoomset.sh pix|time [suffix]: zooms out as far as it goes, then in as far as it goes, in the four places; what the two chips have to do meanwhile
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; X=$2; Z='pad +l;%d pad -l;%d pad +r;%d pad -r'
cat <<'L' | while IFS='|' read -r n f t s c; do printf '%s\0' "$n|$f|$t|$s|$c"; done | xargs -0 -P4 -I{} bash -c 'IFS="|" read -r n f t s c <<< "{}"; cd '$S'; if [ '$1' = pix ]; then T=300 ./pix.sh z_$n'$X' $f $t '$S'/$s "$c"; else L=0 T=300 ./prof.sh z_$n'$X' $f $t '$S'/$s "$c"; fi' 2>&1 | cut -c1-280
home|480|900|sv_A|20 load 2;480 pad +l;640 pad -l;650 pad +r;890 pad -r
street|720|1140|sv_A|20 load 2;460 scene 1;720 pad +l;880 pad -l;890 pad +r;1130 pad -r
balcony|720|1140|sv_A|20 load 2;460 scene 3;720 pad +l;880 pad -l;890 pad +r;1130 pad -r
spring|720|1140|sv_A|20 load 2;460 scene 7;720 pad +l;880 pad -l;890 pad +r;1130 pad -r
L
