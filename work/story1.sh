#!/bin/bash
# plays one story after loading a save through the menu: story1.sh <scene> <story>; PRE: a function to call first
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/${ST:-st}/$1; mkdir -p $d; sv=$d/$2.save; rm -rf $sv; cp -r $S/sv_${SV:-A} $sv; f=$d/$2.txt
( printf "60 click 960 865\n160 click 1090 573\n"; [ $1 != 2 ] && echo "420 scene $1"; [ -n "$PRE" ] && printf "480 $PRE\n"; printf "${AT:-500} bot speed 6\n${AT:-500} bot story $2\n" ) > $f
BOT_QUIT=1 GAME_FAST=1 timeout 150 ${B:-$S/build/ntraholic} $S/vdata --shots $S/shots --save $sv --scene 0 --frames ${FR:-9500} --script $f > $d/$2.log 2>&1; r=$?; [ $r != 0 ] && echo "exit code $r" >> $d/$2.log; rm -rf $sv; true
