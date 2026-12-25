#!/bin/bash
# clip1.sh <script>: how often a picture of this test changes the cut-off area at most
S=/tmp/claude-0/s/686048721286/scratchpad; f=$1; b=${f%.txt}; sv=$b.sv; rm -rf "$sv"; cp -r $S/sv_A "$sv"; n=$(($(grep -oE '^[0-9]+' $f | sort -n | tail -1)+40)); [ $n -gt 6000 ] && n=6000
cd $S; PLAIN=1 GAME_FAST=1 T=55 N=9000 CLOCK=1766430000 bash run.sh --save "$sv" --scene 0 --frames $n --script $S/$f > $b.log 2>&1; rm -rf "$sv"; l=$(grep -o "[0-9]* changes of the cut-off area ([0-9]*)" $b.log | tail -1); echo "${l:-none} $(basename $b)"
