#!/bin/bash
# pixset.sh [names...]: what the graphics chip has to do in the set of places
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S
( sed -n '/^( cat/,/^L$/p' profset.sh; sed -n '/^( cat/,/^L$/p' heavy.sh | sed 's#|20 load#|sv_A|20 load#' ) | grep '|' | grep -v "^(" | while IFS='|' read -r n f t s c; do [ $# = 0 ] || [[ " $* " == *" $n "* ]] || continue; case $s in */*) ;; *) s=$S/$s;; esac; printf '%s\0' "$n|$f|$t|$s|$c"; done | xargs -0 -P ${PAR:-4} -I{} bash -c 'IFS="|" read -r n f t s c <<< "{}"; T=${T:-160} '$S'/pix.sh "$n" $f $t $s "$c"'
