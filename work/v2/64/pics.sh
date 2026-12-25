#!/bin/bash
# new pictures of the harmless screens with the finished build
S=/tmp/claude-0/s/686048721286/scratchpad; D=$(cat $S/v2/64/pvdir); cd /home/user/ntraholic-vita-port/port
one() { t=$1; n=$(($(grep -oE '^[0-9]+' $D/$t.txt | sort -n | tail -1)+10)); GAME_FAST=1 CLOCK=1766430000 GAME_SEED=5 LOADER=100000,100000 SPARE=95 LP_NUM_THREADS=1 timeout 200 $S/build/ntraholic $S/vnew --shots $D --save $D/sv_$t --scene 0 --frames $n --script $D/$t.txt > $D/$t.log 2>&1; echo "$t $?"; }
for t in "$@"; do one $t; done
