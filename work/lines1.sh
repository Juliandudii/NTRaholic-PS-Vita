#!/bin/bash
# lines1.sh <scene> <story|replay> <name>: which lines were shown, with the port's interface and with the game's own
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/v2/60/lines; mkdir -p $d; for own in 1 0; do n=$1$2_$3.$own; sv=$d/$n.save; rm -rf $sv; cp -r $S/sv_A $sv; f=$d/$n.txt
( echo "20 load 2"; [ $1 != 2 ] && echo "300 scene $1"; printf "460 bot speed ${STEP:-6}\n460 bot $2 $3\n" ) > $f
LINES=$d/$n.lines OWNUI=$own PLAIN=1 CLOCK=1766430000 BOT_QUIT=1 GAME_FAST=1 timeout 150 $S/build/ntraholic $S/vdata --shots $S/shots --save $sv --scene 0 --frames 15000 --script $f > $d/$n.log 2>&1; rm -rf $sv $f; done
a=$(cut -d' ' -f1 $d/$1$2_$3.1.lines | md5sum); b=$(cut -d' ' -f1 $d/$1$2_$3.0.lines | md5sum); [ "$a" != "$b" ] && echo "$1 $2 $3: $(wc -l < $d/$1$2_$3.1.lines) and $(wc -l < $d/$1$2_$3.0.lines) lines, first difference at line $(cmp <(cut -d' ' -f1 $d/$1$2_$3.1.lines) <(cut -d' ' -f1 $d/$1$2_$3.0.lines) | grep -o 'line [0-9]*')"; true
