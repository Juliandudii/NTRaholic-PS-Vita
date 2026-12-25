#!/bin/bash
# pxchat.sh <chat>: counts the graphics chip's work in one phone conversation, read with the port's own chat page
S=/tmp/claude-0/s/686048721286/scratchpad; d=$OUTP; mkdir -p $d; sv=$d/chat_$1.save; rm -rf $sv; mkdir -p $sv; cp $S/sv_A/user_settings.dontdeletethisdata $sv/
m="@,,"; y=0; x="progress=3"; case $1 in chiho_msg*|chiho_sm*) m="@$1,,";; shota_msg*) m="@,$1,"; y=1;; lilith_msg*) m="@,,$1"; y=2;; shota_daily*) y=1;; lilith_general) y=2;; lilith_general_after*) y=2; x="days=33 progress=14";; chiho_daily) x="progress=0";; chiho_daily_after_harrassed) x="progress=3";; chiho_daily_after_sex) x="progress=8";; chiho_daily_after_sex_long) x="progress=14";; esac
python3 -I $S/scripts/mksave.py $S/sv_A/ntr2.dontdeletethisdata $sv/ntr2.dontdeletethisdata "current_msgs=$m" $x
printf "20 load 2\n460 bot speed 20\n460 bot chat $y\n" > $d/chat_$1.txt; cd /home/user/ntraholic-vita-port/port
PIXELS=$d/chat_$1.px PLAIN=1 AREA=111 CLOCK=1766430000 GAME_SEED=5 GAME_FAST=1 DRAW_EVERY=1 timeout 200 $S/${BP:-buildcut}/ntraholic ${DATA:-$S/vnew} --shots $S/shots --save $sv --scene 0 --frames ${FR:-4000} --script $d/chat_$1.txt > $d/chat_$1.log 2>&1; echo "chat_$1 exit $? lines $(wc -l < $d/chat_$1.px)"; rm -rf $sv
