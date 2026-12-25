#!/bin/bash
# wrapper for the story runners: WHICH=o (previous version, previous pictures) or n; writes thumbnails beside the save folder
S=/tmp/claude-0/s/686048721286/scratchpad; shift; a=("$@"); for ((i=0;i<${#a[@]};i++)); do [ "${a[$i]}" = --save ] && sv="${a[$((i+1))]}"; done
export THUMBS="${sv%.save}.th" EVERY=${EVERY:-90} GAME_SEED=7 LP_NUM_THREADS=1
if [ "$WHICH" = o ]; then cd $S/oldport/ntraholic-vita-port/port; exec $S/build_o/ntraholic $S/vdata_o "$@"; else cd /home/user/ntraholic-vita-port/port; exec ${NEWB:-$S/build/ntraholic} $S/vdata "$@"; fi
