#!/bin/bash
# late.sh <scene> <story|replay|chat> <name>: one story with every picture gone through and the console's clock for unpacking pictures (LOADER MB/s, default 30); env STEP pictures per text, O out folder
S=/tmp/claude-0/s/686048721286/scratchpad; cd /home/user/ntraholic-vita-port/port; d=$S/${O:-v2/61/late}/s${STEP:-20}; mkdir -p $d; n=$1$2_$3; sv=$d/$n.save; rm -rf $sv; cp -r $S/sv_A $sv; f=$d/$n.txt
( echo "20 load 2"; [ $1 != 2 ] && echo "300 scene $1"; printf "450 bot speed ${STEP:-20}\n460 bot $2 $3\n" ) > $f
LOADER=${LOADER:-100,10} SPARE=${SPARE:-95} BOT_QUIT=1 GAME_FAST=1 DRAW_EVERY=1 CLOCK=1766430000 GAME_SEED=5 timeout ${T:-300} $S/build_nogl/ntraholic ${DATA:-$S/vdata} --shots $S/shots --save $sv --scene 0 --frames ${FR:-15000} --script $f > $d/$n.log 2>&1; r=$?; rm -rf $sv
echo "$n exit $r: $(grep -o "would not have been ready.*" $d/$n.log), $(grep -o "too small in.*" $d/$n.log), $(grep -o "[0-9]* frames in [0-9.]* s" $d/$n.log)"
