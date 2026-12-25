#!/bin/bash
# profset.sh [suffix] [names...]: times the set of places, four at a time; one line each
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S; X=$1; shift; A=$S/sv_A
( cat <<'L'
title|150|210|sv_A|
settings|200|250|sv_A|100 pad down;110 pad down;120 pad down;130 pad ok
home|560|620|sv_A|20 load 2
walk|560|640|sv_A|20 load 2;480 stick l 0.6 0.6
phone|560|600|sv_A|20 load 2;480 pad triangle
night|560|620|sv_N2|20 load 2
midnight|560|620|sv_N3|20 load 2
street|760|820|sv_A|20 load 2;460 scene 1
balcony|760|820|sv_A|20 load 2;460 scene 3
switch|760|820|sv_A|20 load 2;460 scene 4
ride|760|860|sv_A|20 load 2;460 scene 5;700 pad ok
battle|760|860|sv_A|20 load 2;460 scene 6;700 pad ok
spring|760|820|sv_A|20 load 2;460 scene 7
story0|600|700|sv_A|20 load 2;480 story story0
chat|700|800|sv_A|20 load 2;480 chat 1
L
) | while IFS='|' read -r n f t s c; do [ $# = 0 ] || [[ " $* " == *" $n "* ]] || continue; printf '%s\0' "$n|$f|$t|$s|$c"; done | xargs -0 -P 4 -I{} bash -c 'IFS="|" read -r n f t s c <<< "{}"; L=${L:-0} T=${T:-110} '$S'/prof.sh "$n'$X'" $f $t '$S'/$s "$c" "$OPT"'
