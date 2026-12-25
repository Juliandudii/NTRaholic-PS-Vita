#!/bin/bash
# reads one phone conversation with the port's own chat page: chat2.sh <story>
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/${ST:-own}/chat; mkdir -p $d; sv=$d/$1.save; rm -rf $sv; mkdir -p $sv; cp $S/sv_A/user_settings.dontdeletethisdata $sv/
m="@,,"; y=0; x="progress=3"; case $1 in chiho_msg*|chiho_sm*) m="@$1,,";; shota_msg*) m="@,$1,"; y=1;; lilith_msg*) m="@,,$1"; y=2;; shota_daily*) y=1;; lilith_general) y=2;; lilith_general_after*) y=2; x="days=33 progress=14";; chiho_daily) x="progress=0";; chiho_daily_after_harrassed) x="progress=3";; chiho_daily_after_sex) x="progress=8";; chiho_daily_after_sex_long) x="progress=14";; esac
python3 -I $S/scripts/mksave.py $S/sv_A/ntr2.dontdeletethisdata $sv/ntr2.dontdeletethisdata "current_msgs=$m" $x
printf "20 load 2\n460 bot speed 20\n460 bot chat $y\n$EXTRA" > $d/$1.txt
PLAIN=1 CLOCK=1766430000 GAME_FAST=1 timeout 150 ${B:-$S/build/ntraholic} $S/vdata --shots ${SHOTS:-$S/shots} --save $sv --scene 0 --frames ${FR:-20000} --script $d/$1.txt > $d/$1.log 2>&1; r=$?; [ $r != 0 ] && echo "exit code $r" >> $d/$1.log; rm -rf $sv; true
