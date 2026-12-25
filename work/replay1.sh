#!/bin/bash
# plays one replay: replay1.sh <scene> <story>
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/${ST:-st}/replay$1; mkdir -p $d; sv=$d/$2.save; rm -rf $sv; cp -r $S/sv_B $sv
( printf "60 click 960 865\n160 click 1090 573\n"; [ $1 != 2 ] && echo "420 scene $1"; printf "480 bot speed 6\n500 bot replay $2\n" ) > $d/$2.txt
BOT_QUIT=1 GAME_FAST=1 timeout 150 ${B:-$S/build/ntraholic} $S/vdata --shots $S/shots --save $sv --scene 0 --frames ${FR:-15000} --script $d/$2.txt > $d/$2.log 2>&1; r=$?; [ $r != 0 ] && echo "exit code $r" >> $d/$2.log; rm -rf $sv; true
