#!/bin/bash
# reads one phone conversation: chat1.sh <story> [seed]
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/${ST:-st}/chat; mkdir -p $d; sv=$d/$1.save; rm -rf $sv; mkdir -p $sv; cp $S/sv_A/user_settings.dontdeletethisdata $sv/
m="@,,"; y=300; x="progress=3"; case $1 in chiho_msg*|chiho_sm*) m="@$1,,";; shota_msg*) m="@,$1,"; y=450;; lilith_msg*) m="@,,$1"; y=610;; shota_daily*) y=450;; lilith_general) y=610;; lilith_general_after*) y=610; x="days=33 progress=14";; chiho_daily) x="progress=0";; chiho_daily_after_harrassed) x="progress=3";; chiho_daily_after_sex) x="progress=8";; chiho_daily_after_sex_long) x="progress=14";; esac
python3 -I $S/scripts/mksave.py $S/sv_A/ntr2.dontdeletethisdata $sv/ntr2.dontdeletethisdata "current_msgs=$m" $x
printf "60 click 960 865\n160 click 1090 573\n520 click 1679 559\n620 click 940 $y\n640 bot speed 20\n640 bot chat\n" > $d/$1.txt
GAME_FAST=1 timeout 150 ${B:-$S/build/ntraholic} $S/vdata --shots $S/shots --save $sv --scene 0 --frames ${FR:-20000} --script $d/$1.txt > $d/$1.log 2>&1; r=$?; [ $r != 0 ] && echo "exit code $r" >> $d/$1.log; rm -rf $sv; true
