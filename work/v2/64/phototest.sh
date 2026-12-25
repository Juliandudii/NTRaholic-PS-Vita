#!/bin/bash
# phototest.sh: photos in quick succession, leaving at once, and in a story's harmless opening; old program against new
S=/tmp/claude-0/s/686048721286/scratchpad; cd $S
R="20 load 2\n460 pad start\n490 pad right\n500 pad ok\n"
one() { S=/tmp/claude-0/s/686048721286/scratchpad; for b in build_still build; do $S/v2/64/st1.sh $b $1 $2 "$3"; done; a=$(cat $S/v2/64/st_$1.build); o=$(cat $S/v2/64/st_$1.build_still); echo "== $1"; for d in $o $a; do find $d -name "*.png" -path "*" | grep -v "/sheet\|/s[0-9]" | sed "s#$d/##" | sort | tr '\n' ' '; grep -ac "Saved in" $d/log; done; }; export -f one
one two 1000 "${R}560 pad ok\n680 pad ok\n682 pad back\n" & one quick 900 "${R}560 pad ok\n563 pad ok\n570 pad ok\n" & one leave 800 "${R}560 pad ok\n561 pad back\n620 pad start\n650 pad right\n660 pad ok\n" & wait
