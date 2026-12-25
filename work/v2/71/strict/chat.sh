#!/bin/bash
# chat.sh <chat>: one phone conversation in the strict mode; like chat2.sh the save is prepared so that exactly this one comes
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; o=$S/v2/71/strict/ch; mkdir -p $o; grep -q "^$1:" $o/sum.txt 2>/dev/null && exit 0; d=$(mktemp -d $o/r.XXXXXX); mkdir $d/sv; cp $S/sv_A/user_settings.dontdeletethisdata $d/sv/
m="@,,"; y=0; x="progress=3"; case $1 in chiho_msg*|chiho_sm*) m="@$1,,";; shota_msg*) m="@,$1,"; y=1;; lilith_msg*) m="@,,$1"; y=2;; shota_daily*) y=1;; lilith_general) y=2;; lilith_general_after*) y=2; x="days=33 progress=14";; chiho_daily) x="progress=0";; chiho_daily_after_harrassed) x="progress=3";; chiho_daily_after_sex) x="progress=8";; chiho_daily_after_sex_long) x="progress=14";; esac
python3 -I $S/scripts/mksave.py $S/sv_A/ntr2.dontdeletethisdata $d/sv/ntr2.dontdeletethisdata "current_msgs=$m" $x
printf "20 load 2\n460 bot speed 20\n460 bot chat $y\n" > $d/s.txt
ASAN_OPTIONS=detect_leaks=0:detect_stack_use_after_return=0 PLAIN=1 CLOCK=1766430000 GAME_FAST=1 DRAW_EVERY=3 timeout 600 $S/buildasan/ntraholic $S/vdata --shots $d --save $d/sv --scene 0 --frames ${FR:-9000} --script $d/s.txt > $o/$1.log 2>&1; e=$?
echo "$1: end $e, $(grep -c "ERROR: AddressSanitizer" $o/$1.log) memory errors, $(grep -a "\[bot\] chat" $o/$1.log | sed 's/.*finished/finished/' | head -1)" >> $o/sum.txt
