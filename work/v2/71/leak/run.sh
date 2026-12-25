#!/bin/bash
# run.sh <name>...: plays a memory test with the program without graphics; prints the C++ memory at each "mem"
S=/tmp/claude-0/s/686048721286/scratchpad; d=$S/v2/71/leak; export S d
one() { n=$1; sv=$(mktemp -d $d/sv.XXXXXX); cp -r $S/sv_A/. $sv/; e=$(($(grep -oE '^[0-9]+' $d/$n.txt | sort -n | tail -1)+10)); cd /home/user/ntraholic-vita-port/port; AREA=111 PLAIN=1 GAME_FAST=1 DRAW_EVERY=${DE:-10} OPTS=morning_report=0 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-110} ${B:-$S/build_nogl}/ntraholic $S/vdata --shots $d --save $sv --scene 0 --frames $e --script $d/$n.txt > $d/$n$X.log 2>&1; echo "$n$X exit $?: $(grep -o "native [0-9.-]* MB more" $d/$n$X.log | awk '{printf "%.1f ", $2}')"; }; export -f one
printf '%s\n' "$@" | xargs -P 3 -I{} bash -c 'one {}'
