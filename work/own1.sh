#!/bin/bash
# plays one story only with the port's own interface: own1.sh <scene> <story|replay> <name>
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/${ST:-own}/$1$2; mkdir -p $d; sv=$d/$3.save; rm -rf $sv; cp -r $S/sv_${SV:-A} $sv; f=$d/$3.txt
( echo "20 load 2"; [ $1 != 2 ] && echo "300 scene $1"; printf "460 bot speed ${STEP:-6}\n460 bot $2 $3\n" ) > $f
PLAIN=1 CLOCK=1766430000 BOT_QUIT=1 GAME_FAST=1 timeout 150 ${B:-$S/build/ntraholic} $S/vdata --shots $S/shots --save $sv --scene 0 --frames ${FR:-15000} --script $f > $d/$3.log 2>&1; r=$?; [ $r != 0 ] && echo "exit code $r" >> $d/$3.log; rm -rf $sv; true
